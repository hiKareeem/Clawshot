"use strict";

const $ = (id) => document.getElementById(id);
const base = location.pathname;
const token = base.split("/")[2];
const screens = ["settings", "seeds", "tracker", "checks", "app"];
let metadata = [],
  values = {},
  inputs = {},
  initialStages = [];
let inactive = {};
let settingsString = "CS1",
  valid = false,
  syncing = false,
  revision = 0,
  timer,
  pollTimer;
let pollMisses = 0, pollRevision = 0, choosing = false;
let shareString = "";
let busy = false,
  resultScreen = null,
  activeScreen = "app";
let outputRoot = "",
  outputCustom = false,
  dialogsAvailable = false;
let playAvailable = false,
  playUnavailableReason = "",
  gameCanPlay = false,
  gameLabel = "",
  gameProfile = false,
  launchTarget = "",
  launchRevision = 0,
  playState = { running: false },
  resultOutput = "";
let openAvailable = false,
  libraryActions = [],
  lastLibraryOutput = "";
let activeCheck = null;
let emulatorFolder = "",
  edenFolder = "",
  copyAvailable = false;
let words = {},
  appVersion = "",
  savedButtons = [],
  presetPending = false,
  reportConflict = false,
  saveValues = null,
  confirmAction = null;

function element(tag, className = "", text) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (text !== undefined) el.textContent = text;
  return el;
}
function error(message, field = null) {
  const alert = $("alert"),
    anchor = field || $("job-connection-warning");
  if (anchor.nextElementSibling !== alert) anchor.after(alert);
  alert.textContent = message;
  alert.hidden = !message;
  if (field === $("carry-row")) $("settings-string").setAttribute("aria-invalid", "true");
  else $("settings-string").removeAttribute("aria-invalid");
}
async function api(route, body, signal) {
  const response = await fetch(base + "api/" + route, {
    signal,
    method: body === undefined ? "GET" : "POST",
    credentials: "omit",
    cache: "no-store",
    headers: {
      "X-Clawshot-Token": token,
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  const data = await response.json();
  if (!response.ok)
    throw new Error(data.error || "Local server request failed");
  return data;
}

// All contextual setting labels and descriptions come from the application schema.
function bindHelp(el, info) {
  if (!info) return;
  el.dataset.helpTitle = info.label;
  el.dataset.help = info.help;
  el.dataset.helpNote = info.note || "";
}
const workspace = document.querySelector(".workspace");
const description = $("description"), readMore = $("read-more");
let helpOrigin = null, describedRow = null;
function setReading(open) {
  workspace.classList.toggle("expanded", open);
  readMore.setAttribute("aria-expanded", String(open));
  readMore.querySelector("span").textContent = activeScreen === "checks"
    ? (open ? "Close details" : "Check details") : (open ? "Close help" : "Read more");
  if (activeScreen === "settings" && describedRow) helpTitle(describedRow);
  description.tabIndex = open ? 0 : -1;
  description.scrollTop = 0;
}
// Capture the opener before the side panel moves the columns. A later save can replace
// its button, so restore a check by its original id, never by the latest hover.
let readingOrigin = null;
function toggleReading(keyboardOrigin) {
  const opening = !workspace.classList.contains("expanded");
  if (opening) {
    const pointed = activeScreen === "checks" ? document.querySelector(".tracker-check-selected") : null;
    readingOrigin = keyboardOrigin || pointed || helpOrigin;
  }
  setReading(opening);
  let origin = readingOrigin;
  if (origin?.dataset.check && !origin.isConnected)
    origin = document.querySelector(`[data-check="${CSS.escape(origin.dataset.check)}"]`);
  if (!origin?.getClientRects().length) origin = document.querySelector(`[data-screen=${activeScreen}]`);
  if (opening) {
    if (origin.closest(".main-panel")) origin.scrollIntoView({ block: "nearest" });
    description.focus({ preventScroll: !matchMedia("(max-width: 700px)").matches });
  } else {
    readingOrigin = null;
    origin.focus();
  }
}
readMore.addEventListener("click", () => toggleReading());
// Read the displayed choice, not the generator key or the last accepted draft.
function settingValue(row) {
  if (row.matches(".shuffle-card")) return row.querySelector(".choice-status").textContent;
  if (row.matches(".check-label")) {
    const checked = row.querySelector("input").checked;
    if (row.matches(".location-option")) return checked ? "Excluded" : "Included";
    return checked ? "Selected" : "Not selected";
  }
  const label = row.querySelector(".fold-count, .location-count, .switch-control .chosen, option:checked");
  if (label) return label.textContent;
  if (row.querySelector(".options")) return `${row.querySelectorAll("input:checked").length} selected`;
  const input = row.querySelector("input, textarea");
  return input?.value.trim() || "Empty";
}
function helpTitle(row) {
  const title = $("description-title");
  title.textContent = row.dataset.helpTitle;
  if (workspace.classList.contains("expanded") && row.closest("#settings-groups"))
    title.append(element("span", "help-value", ` · ${settingValue(row)}`));
}
function describe(el) {
  if (!el?.dataset.help) return;
  describedRow = el;
  helpTitle(el);
  $("description-text").textContent = el.dataset.help;
  const select = el.matches(".field") && el.querySelector("select");
  const choices = $("choice-help");
  choices.hidden = !select;
  if (select) {
    const info = metadata.find((row) => row.key === el.dataset.setting);
    const selected = info.options[select.selectedIndex];
    $("description-text").textContent = `${selected.label}: ${selected.help} ${info.help}`;
    choices.replaceChildren();
    for (const option of info.options) {
      choices.append(element("dt", "", option.label), element("dd", "", option.help));
      if (option.reason) choices.append(element("dd", "description-note", option.reason));
    }
  }
  let note = el.dataset.helpNote;
  if (el.dataset.interface === "dump")
    note = $("dump-status").textContent + ". " + note;
  if (el.dataset.interface === "runtime")
    note = $("game-status").textContent + ". " + note;
  $("description-note").textContent = note;
  $("description-note").hidden = !note;
  if (!readMore.hidden) description.scrollTop = 0;
}
function show(name, focusTab = false) {
  activeScreen = name;
  const reading = ["settings", "tracker", "checks"].includes(name);
  if (name === "checks") $("choice-help").hidden = true;
  workspace.classList.toggle("reading", reading);
  $("generation-bar").hidden = name !== "settings";
  readMore.hidden = !reading;
  readingOrigin = helpOrigin = describedRow = null;
  setReading(false);
  filesNotice();
  if (name === "tracker" || name === "seeds") $("reopen-notice").hidden = true;
  document
    .querySelectorAll(".screen")
    .forEach((el) => (el.hidden = el.id !== name));
  document.querySelectorAll("[data-screen]").forEach((el) => {
    const selected = el.dataset.screen === name;
    el.classList.toggle("selected", selected);
    if (selected) el.setAttribute("aria-current", "page");
    else el.removeAttribute("aria-current");
  });
  $("result").hidden = name !== resultScreen;
  document.querySelector(".description-panel").scrollTop = 0;
  const option = document.querySelector("[data-options]:not([hidden])");
  bindHelp($(name), inputs[name === "app" ? option.id : name]);
  describe($(name));
  history.replaceState(null, "", "#" + name);
  document.querySelector(".main-panel").scrollTop = 0;
  if (focusTab) document.querySelector(`[data-screen=${name}]`).focus();
  updateHints();
  if (name === resultScreen) refreshLaunchTarget();
}
function updateHints() {
  const hints = $("key-hints");
  hints.replaceChildren();
  const add = (keys, label) => {
    const span = element("span");
    for (const key of keys) span.append(element("kbd", "", key));
    span.append(document.createTextNode(label));
    hints.append(span);
  };
  if ($("release-consent-dialog").open) {
    add(["Tab"], "Move");
    add(["Enter"], "Choose");
    return;
  }
  if (document.querySelector("dialog[open]")) {
    add(["Esc"], "Back");
    return;
  }
  const focused = document.activeElement;
  const editing = focused?.matches("input:not([type=checkbox]), textarea");
  const usable =
    focused?.getClientRects().length &&
    !focused.disabled &&
    focused.getAttribute("aria-disabled") !== "true";
  if (focused === description && workspace.classList.contains("expanded")) {
    add(["↑", "↓"], "Scroll");
    add(["Esc"], "Back to row");
    return;
  }
  if (focused?.matches("textarea")) add(["Tab"], "Next field");
  else add(["↑", "↓"], "Move");
  if (editing) {
    add(["Esc"], "Back");
    return;
  }
  if (
    usable &&
    focused.matches("select, .shuffle-card, .switch-control, .location-check")
  )
    add(["←", "→"], "Change");
  add(["Q", "E"], "Tabs");
  if (
    usable &&
    focused.matches(".shuffle-card, .switch-control, .location-check")
  )
    add(["Enter"], "Toggle");
  else if (usable && focused.matches("input[type=checkbox]")) add(["Space"], "Toggle");
  else if (usable && focused.matches("summary"))
    add(["Enter"], focused.parentElement.open ? "Close" : "Open");
  else if (usable && focused.matches("button"))
    add(["Enter"], focused.dataset.keyAction || "Open");
}
function navigable() {
  const areas = [$(activeScreen), $("no-seed")];
  if (activeScreen === "settings") areas.unshift($("generation-bar"));
  if (activeScreen === "seeds" && activeScreen === resultScreen) areas.push($("result"));
  return areas
    .flatMap((area) => [
      ...area.querySelectorAll(
        "input, select, textarea, button, summary, [data-nav]",
      ),
    ])
    .filter(
      (el) =>
        !el.hidden &&
        !el.disabled &&
        el.tabIndex >= 0 &&
        el.getClientRects().length,
    );
}
function changeValue(target, direction) {
  if (target.matches("select")) {
    const options = [...target.options].filter((option) => !option.disabled);
    const index = options.findIndex((option) => option.value === target.value);
    target.value =
      options[(index + direction + options.length) % options.length].value;
    target.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }
  const id = target.dataset.control;
  if (id) {
    const input = $(id);
    if (input.disabled) return true;
    input.checked = direction === 0 ? !input.checked : direction > 0;
    input.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }
  return false;
}
document.addEventListener("keydown", (event) => {
  if (
    event.ctrlKey ||
    event.altKey ||
    event.metaKey ||
    document.querySelector("dialog[open]")
  )
    return;
  const target = event.target;
  if (!readMore.hidden) {
    if (event.key === "F1" || (event.key === "Escape" && workspace.classList.contains("expanded"))) {
      event.preventDefault();
      if (!event.repeat) toggleReading(target === document.body ? null : target);
      return;
    }
    if (target === description && !["q", "e"].includes(event.key.toLowerCase())) return;
  }
  const editing = target.matches("input:not([type=checkbox]), textarea");
  if (event.key === "Escape" && editing) {
    event.preventDefault();
    target.blur();
    document.querySelector(`[data-screen=${activeScreen}]`).focus();
    return;
  }
  if (!editing && ["q", "e"].includes(event.key.toLowerCase())) {
    event.preventDefault();
    const delta = event.key.toLowerCase() === "q" ? -1 : 1;
    show(
      screens[
        (screens.indexOf(activeScreen) + delta + screens.length) %
          screens.length
      ],
      true,
    );
    return;
  }
  if (
    ["ArrowUp", "ArrowDown"].includes(event.key) &&
    !target.matches("textarea")
  ) {
    const items = navigable();
    if (!items.length) return;
    event.preventDefault();
    const current = items.indexOf(target),
      delta = event.key === "ArrowDown" ? 1 : -1;
    const next =
      current < 0
        ? delta > 0
          ? 0
          : items.length - 1
        : (current + delta + items.length) % items.length;
    items[next].focus();
    items[next].scrollIntoView({ block: "nearest" });
    return;
  }
  if (!editing && ["ArrowLeft", "ArrowRight"].includes(event.key)) {
    if (changeValue(target, event.key === "ArrowRight" ? 1 : -1))
      event.preventDefault();
  }
  if (
    event.key === "Enter" &&
    target.matches(".shuffle-card, .switch-control, .location-check")
  ) {
    event.preventDefault();
    changeValue(target, 0);
  }
});
// Scrolling a focused row into view can fire pointerover under a parked mouse.
let pointedHelp = null;
function updateHelpValue(event) {
  if (workspace.classList.contains("expanded") && describedRow?.contains(event.target))
    helpTitle(describedRow);
}
$("settings-groups").addEventListener("input", updateHelpValue);
$("settings-groups").addEventListener("change", updateHelpValue);
document.addEventListener("focusin", (event) => {
  pointedHelp = null;
  const row = event.target.closest("[data-help]");
  if (!readMore.hidden && (row || event.target.closest("#checks"))) helpOrigin = event.target;
  if (event.target.dataset.check && workspace.classList.contains("expanded")) {
    readingOrigin = event.target;
    description.scrollTop = 0;
  }
  describe(row);
  updateHints();
});
document.addEventListener("pointermove", (event) => {
  if (!event.movementX && !event.movementY) return;
  const target = event.target.closest("[data-help]");
  if (!readMore.hidden && (workspace.classList.contains("expanded") ||
      (helpOrigin && helpOrigin === document.activeElement))) return;
  if (target !== pointedHelp) describe(target);
  pointedHelp = target;
});

function syncSwitch(input) {
  const toggle = input.closest(".switch-control");
  const [off, on] = toggle.querySelectorAll("button");
  off.classList.toggle("chosen", !input.checked);
  on.classList.toggle("chosen", input.checked);
  toggle.setAttribute("aria-checked", String(input.checked));
}
// World checks number in the hundreds: area groups, a search filter and a
// selected count. Filtering only hides rows; hidden checks stay selected.
function locationPicker(info, label) {
  const picker = element("div", "location-picker");
  picker.setAttribute("role", "group");
  picker.setAttribute("aria-label", info.label);
  const search = element("input", "location-search");
  search.type = "search";
  search.id = "search-" + info.key;
  search.placeholder = "Search by check, world name or area";
  search.autocomplete = "off";
  search.spellcheck = false;
  search.setAttribute("aria-label", "Search " + info.label);
  label.htmlFor = search.id;
  const count = element("span", "location-count");
  count.setAttribute("aria-live", "polite");
  const list = element("div", "location-list");
  list.id = "locations-" + info.key;
  search.setAttribute("aria-controls", list.id);
  const tools = element("div", "location-tools");
  tools.append(search, count);
  picker.append(tools, list);
  const selected = new Set(values[info.key]);
  const known = new Set(info.options.map((choice) => choice.value));
  // Keep names outside the bundled list (a custom world's, or a check only some
  // settings add) so that editing another setting does not drop them.
  const others = [...selected]
    .filter((name) => !known.has(name))
    .map((name) => ({
      value: name,
      label: name,
      help: "Not in this version's location list; validation decides whether it applies.",
      area: "Other",
      type: "",
      disabled: false,
      reason: "",
    }));
  const areas = new Map();
  [...info.options, ...others].forEach((choice, index) => {
    let area = areas.get(choice.area);
    if (!area) {
      const group = element("details", "location-area");
      const summary = element("summary", "", choice.area + " ");
      const tally = element("span", "area-count");
      const items = element("div", "location-items");
      summary.append(tally);
      group.append(summary, items);
      list.append(group);
      area = { group, tally, items, rows: [] };
      areas.set(choice.area, area);
    }
    const wrap = element("label", "check-label location-option");
    const check = document.createElement("input");
    check.type = "checkbox";
    check.className = "location-check";
    check.id = `option-${info.key}-${index}`;
    check.dataset.control = check.id;
    check.value = choice.value;
    check.checked = selected.has(choice.value);
    check.disabled = choice.disabled;
    check.dataset.unavailable = String(choice.disabled);
    const renamed = choice.label !== choice.value;
    const text = element("span", "location-text");
    text.append(element("span", "location-name", choice.label));
    if (renamed) text.append(element("small", "location-key", choice.value));
    wrap.append(check, text);
    bindHelp(wrap, {
      label: choice.label,
      help: choice.help,
      note: [renamed ? "World name: " + choice.value : "", choice.reason]
        .filter(Boolean)
        .join(" "),
    });
    area.items.append(wrap);
    area.rows.push({
      wrap,
      check,
      text: [choice.label, choice.value, choice.area, choice.type]
        .join(" ")
        .toLowerCase(),
    });
  });
  const update = (searching) => {
    const query = search.value.trim().toLowerCase();
    let chosen = 0,
      shown = 0,
      total = 0,
      hidden = 0;
    for (const area of areas.values()) {
      let picked = 0,
        matches = 0;
      for (const row of area.rows) {
        const match = !query || row.text.includes(query);
        row.wrap.hidden = !match;
        if (match) matches++;
        if (row.check.checked) picked++;
        if (row.check.checked && !match) hidden++;
      }
      area.group.hidden = !matches;
      if (searching && query && matches) area.group.open = true;
      area.tally.textContent = picked
        ? `${picked} of ${area.rows.length} excluded`
        : `${area.rows.length} checks`;
      chosen += picked;
      shown += matches;
      total += area.rows.length;
    }
    count.textContent = [
      `${chosen} excluded`,
      query ? `${shown} of ${total} shown` : "",
      hidden ? `${hidden} excluded hidden by search` : "",
    ]
      .filter(Boolean)
      .join(" · ");
  };
  search.addEventListener("input", () => update(true));
  // Searching is not a settings edit: keep its change event from revalidating.
  search.addEventListener("change", (event) => event.stopPropagation());
  list.addEventListener("change", () => update(false));
  update(false);
  for (const area of areas.values())
    area.group.open = area.rows.some((row) => row.check.checked);
  return picker;
}
function control(info) {
  const cards = info.display === "cards";
  const locations = info.display === "locations";
  const full = cards || info.kind === "multi" || info.kind === "json";
  const field = element(
    "div",
    "field" +
      (full ? " full" : "") +
      (cards ? " cards-field" : locations ? " locations-field" : " menu-row"),
  );
  bindHelp(field, info);
  field.dataset.setting = info.key;
  const label = element("label", "", info.label);
  label.htmlFor = "setting-" + info.key;
  field.append(label);
  const valueCell = cards || locations ? null : element("div", "value-cell");
  let input;
  if (locations) input = locationPicker(info, label);
  else if (info.kind === "multi") {
    input = element("div", "options" + (cards ? " cards-grid" : ""));
    input.setAttribute("role", "group");
    input.setAttribute("aria-label", info.label);
    info.options.forEach((choice, index) => {
      const wrap = element("label", cards ? "shuffle-card" : "check-label");
      const check = document.createElement("input");
      check.type = "checkbox";
      check.id = `option-${info.key}-${index}`;
      check.value = choice.value;
      check.checked = values[info.key].includes(choice.value);
      check.disabled = choice.disabled;
      check.dataset.unavailable = String(choice.disabled);
      if (cards) {
        check.hidden = true;
        wrap.tabIndex = 0;
        wrap.dataset.nav = "";
        wrap.dataset.control = check.id;
        wrap.setAttribute("role", "checkbox");
        wrap.setAttribute("aria-disabled", String(choice.disabled));
        const name = element("strong", "", choice.label),
          status = element("span", "choice-status");
        wrap.append(check, name, status);
        const update = () => {
          wrap.classList.toggle("checked", check.checked);
          wrap.classList.toggle("unavailable", choice.disabled);
          wrap.setAttribute("aria-checked", String(check.checked));
          status.textContent = choice.disabled
            ? "Not available yet"
            : check.checked
              ? info.status_labels?.on || "On"
              : info.status_labels?.off || "Off";
        };
        check.addEventListener("change", update);
        update();
      } else {
        wrap.append(check, document.createTextNode(choice.label));
        if (choice.disabled) wrap.tabIndex = 0;
      }
      const advice = [choice.note, choice.reason].filter(Boolean).join(" ");
      if (advice) wrap.append(element("span", "field-notice", advice));
      bindHelp(wrap, {
        label: choice.label,
        help: choice.help,
        note: advice,
      });
      input.append(wrap);
    });
  } else if (info.kind === "choice") {
    input = document.createElement("select");
    valueCell.classList.add("choice");
    for (const choice of info.options) {
      const option = element("option", "", choice.label);
      option.value = choice.value;
      option.disabled = choice.disabled;
      option.title = choice.reason;
      input.append(option);
    }
    input.value = values[info.key];
    field.dataset.helpNote = [info.note, ...info.options
      .filter((option) => option.reason)
      .map((option) => option.label + ": " + option.reason)]
      .filter(Boolean).join(" ");
    input.addEventListener("change", () => describe(field));
  } else if (info.kind === "boolean") {
    input = document.createElement("input");
    input.type = "checkbox";
    input.checked = values[info.key];
    input.hidden = true;
    const toggle = element("div", "switch-control");
    toggle.tabIndex = 0;
    toggle.dataset.nav = "";
    toggle.dataset.control = "setting-" + info.key;
    toggle.setAttribute("role", "switch");
    toggle.setAttribute("aria-label", info.label);
    const off = element("button", "", "Off"),
      on = element("button", "", "On");
    off.tabIndex = on.tabIndex = -1;
    const update = () => syncSwitch(input);
    off.addEventListener("click", () => {
      input.checked = false;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      toggle.focus();
    });
    on.addEventListener("click", () => {
      input.checked = true;
      input.dispatchEvent(new Event("change", { bubbles: true }));
      toggle.focus();
    });
    input.addEventListener("change", update);
    toggle.append(input, off, on);
    update();
    valueCell.append(toggle);
  } else if (info.kind === "json") {
    input = document.createElement("textarea");
    input.value = JSON.stringify(values[info.key], null, 2);
    input.spellcheck = false;
  } else {
    input = document.createElement("input");
    input.type = info.kind === "integer" ? "number" : "text";
    input.value = values[info.key] ?? "";
    if (info.kind === "integer") {
      input.min = info.min;
      input.max = info.max;
      input.step = 1;
    }
  }
  input.id = "setting-" + info.key;
  input.addEventListener("change", () => syncControls(info));
  if (["json", "nullable-text", "integer"].includes(info.kind))
    input.addEventListener("input", () => {
      valid = false;
      renderReady();
      clearTimeout(timer);
      timer = setTimeout(() => syncControls(info), 350);
    });
  if (cards || locations) field.append(input);
  else {
    if (info.kind === "integer") {
      const decrease = element("button", "", "−"),
        increase = element("button", "", "+");
      decrease.dataset.keyAction = "Decrease";
      increase.dataset.keyAction = "Increase";
      decrease.setAttribute("aria-label", "Decrease " + info.label);
      increase.setAttribute("aria-label", "Increase " + info.label);
      const step = (direction) => {
        input.value = Math.max(
          info.min,
          Math.min(info.max, Number(input.value) + direction),
        );
        input.dispatchEvent(new Event("change", { bubbles: true }));
      };
      decrease.addEventListener("click", () => step(-1));
      increase.addEventListener("click", () => step(1));
      valueCell.classList.add("number");
      valueCell.append(decrease, input, increase);
    } else if (info.kind !== "boolean") valueCell.append(input);
    field.append(valueCell);
  }
  field.dataset.baseNote = field.dataset.helpNote || "";
  return field;
}
function applyDependencies() {
  for (const info of metadata) {
    const field = document.querySelector(`[data-setting="${info.key}"]`),
      reason = inactive[info.key];
    field.classList.toggle("inactive", Boolean(reason));
    field.setAttribute("aria-disabled", String(Boolean(reason)));
    field.tabIndex = reason ? 0 : -1;
    if (reason) field.dataset.nav = "";
    else delete field.dataset.nav;
    field.dataset.helpNote = [reason, field.dataset.baseNote]
      .filter(Boolean)
      .join(" ");
    let notice = field.querySelector(":scope > .field-notice");
    if (field.dataset.helpNote) {
      if (!notice) {
        notice = element("p", "field-notice");
        notice.id = "advice-" + info.key;
        field.append(notice);
        field.setAttribute("aria-describedby", notice.id);
      }
      notice.textContent = field.dataset.helpNote;
    } else if (notice) {
      notice.remove();
      field.removeAttribute("aria-describedby");
    }
    field.querySelectorAll("input,select,textarea,button").forEach((el) => {
      el.disabled = Boolean(reason) || el.dataset.unavailable === "true";
    });
    field
      .querySelectorAll(".switch-control")
      .forEach((el) => (el.tabIndex = reason ? -1 : 0));
  }
  updateHints();
}
function foldedSection(key, label) {
  const section = element("details", "settings-section"),
    summary = element("summary", "", label + " ");
  section.dataset.fold = key;
  summary.append(element("span", "fold-count"));
  section.append(summary);
  section.addEventListener("toggle", () => {
    // A change event on blur can finish before the click that closes this group.
    if (!section.open && section.contains($("alert"))) section.open = true;
    updateHints();
  });
  return section;
}
function updateFoldCounts() {
  for (const section of document.querySelectorAll("[data-fold]")) {
    const key = section.dataset.fold;
    let count;
    if (key === "locations") count = `${values.excluded_locations.length} excluded`;
    else if (key === "Starting inventory") {
      const items = values.starting_items.length,
        hearts = values.starting_hearts;
      count = [
        items && `${items} item${items === 1 ? "" : "s"}`,
        hearts && `${hearts} extra heart${hearts === 1 ? "" : "s"}`,
        values.starting_full_wallet && "Full wallet",
      ].filter(Boolean).join(" · ") || "No extras";
    } else {
      const changes = metadata.filter((info) => info.group === key &&
        JSON.stringify(values[info.key]) !== JSON.stringify(info.default)).length;
      count = changes ? `${changes} changed` : "No overrides";
    }
    section.querySelector(".fold-count").textContent = count;
  }
}
function renderSettings() {
  error("");
  $("settings-groups").replaceChildren();
  const groups = [...new Set(metadata.map((info) => info.group))];
  groups.sort((a, b) => Number(a === "Advanced") - Number(b === "Advanced"));
  for (const group of groups) {
    const folded = group === "Advanced" || group === "Starting inventory";
    const section = folded ? foldedSection(group, group) : element("div", "settings-section");
    if (!folded) section.append(element("h2", "section-title", group));
    const grid = element("div", "field-grid");
    section.append(grid);
    for (const info of metadata.filter((row) => row.group === group)) {
      if (info.display === "locations") {
        const locations = foldedSection("locations", info.label);
        bindHelp(locations, info);
        locations.append(control(info));
        section.append(locations);
      } else grid.append(control(info));
    }
    $("settings-groups").append(section);
  }
  updateFoldCounts();
  applyDependencies();
  showShareString();
  markPreset();
}
function markPreset() {
  for (const button of document.querySelectorAll("[data-preset]")) {
    const selected = button.dataset.settings === settingsString;
    button.classList.toggle("primary", selected);
    button.setAttribute("aria-pressed", String(selected));
  }
}
function readValues(changed) {
  const result = {};
  for (const info of metadata) {
    // Projected switches are edits, not a second copy of the explicit logic object.
    if (info.logic_override && info.key !== changed?.key) continue;
    const input = $("setting-" + info.key);
    if (info.kind === "multi")
      result[info.key] = [...input.querySelectorAll("input:checked")].map(
        (el) => el.value,
      );
    else if (info.kind === "boolean") result[info.key] = input.checked;
    else if (info.kind === "integer") {
      result[info.key] = Number(input.value);
      if (!input.value || !Number.isSafeInteger(result[info.key]))
        throw new Error(info.label + " needs a whole number");
    } else if (info.kind === "json") {
      try {
        result[info.key] = JSON.parse(input.value);
      } catch {
        throw new Error(info.label + " is not valid JSON");
      }
    } else result[info.key] = input.value || null;
  }
  return result;
}
async function syncControls(changed) {
  clearTimeout(timer);
  const current = ++revision;
  valid = false;
  syncing = true;
  renderReady();
  try {
    const next = readValues(changed);
    for (const [target, keys] of Object.entries(changed?.clears || {}))
      for (const key of keys) delete next[target][key];
    if (changed?.logic_override) {
      // Publish the edit locally before awaiting HTTP, so a second control cannot lose it.
      if (next[changed.key] !== changed.default)
        next.logic[changed.logic_override] = next[changed.key];
      $("setting-logic").value = JSON.stringify(next.logic, null, 2);
    }
    const data = await api("settings", { values: next });
    if (current !== revision) return;
    values = data.values;
    inactive = data.inactive;
    updateFoldCounts();
    applyDependencies();
    if (!values.skip_zelda_courtyard || !inactive.skip_zelda_courtyard)
      $("carry-courtyard")?.remove();
    settingsString = data.settings_string;
    shareString = data.share_string;
    showShareString();
    markPreset();
    for (const target of Object.keys(changed?.clears || {}))
      $("setting-" + target).value = JSON.stringify(values[target], null, 2);
    for (const info of metadata.filter((row) => row.logic_override)) {
      const input = $("setting-" + info.key);
      input.checked = values[info.key];
      syncSwitch(input);
    }
    valid = true;
    $("settings-state").textContent =
      "Settings validated · string is up to date";
    error("");
  } catch (e) {
    if (current === revision) {
      $("settings-state").textContent =
        "Not applied — fix the setting before generating";
      const info = metadata.find((row) => e.message.includes(row.label)) || changed;
      const field = $("setting-" + info.key).closest(".field");
      const fold = field.closest("[data-fold]");
      if (fold) fold.open = true;
      error(e.message, field);
      revealSettingsError();
    }
  } finally {
    if (current === revision) {
      syncing = false;
      renderReady();
    }
  }
}
function revealSettingsError() {
  const alert = $("alert");
  if (activeScreen === "settings" && !alert.hidden)
    alert.scrollIntoView({ block: "nearest" });
}
async function applyString() {
  clearTimeout(timer);
  const current = ++revision;
  valid = false;
  syncing = true;
  renderReady();
  try {
    const data = await api("import-settings", {
      settings_string: $("settings-string").value,
    });
    if (current !== revision) return;
    values = data.values;
    inactive = data.inactive;
    settingsString = data.settings_string;
    shareString = data.share_string;
    showShareString();
    renderSettings();
    valid = true;
    clearReport(data);
    $("settings-state").textContent = "Settings string applied to all controls";
    error("");
  } catch (e) {
    if (current === revision) {
      const version = olderVersion($("settings-string").value);
      const wrongVersion = version && e.message.startsWith("This string needs Clawshot-");
      error(wrongVersion ? fill(words.older_guidance, { version }) : e.message, $("carry-row"));
      revealSettingsError();
    }
  } finally {
    if (current === revision) {
      syncing = false;
      renderReady();
    }
  }
}
// Saved presets and older-string carry-over. Every word comes from the schema's
// preset_words; player names and report rows are only ever set as text.
function fill(template, parts) {
  return template.replace(/\{(\w+)\}/g, (_, key) => parts[key]);
}
function renderReady() {
  $("start-job").disabled = busy || choosing || (resultScreen !== "settings" && (!valid || syncing));
  renderPresetActions();
}
function renderPresetActions() {
  const locked = busy || presetPending,
    ready = valid && !syncing && !locked;
  $("save-preset").disabled = !ready;
  $("preset-save-confirm").disabled = !ready;
  $("preset-save-cancel").disabled = presetPending;
  $("preset-name").readOnly = presetPending;
  for (const { load, overwrite, remove } of savedButtons) {
    load.disabled = locked;
    overwrite.disabled = !ready;
    remove.disabled = locked;
  }
  $("preset-confirm-yes").disabled =
    confirmAction?.kind === "delete" ? locked : !ready;
  $("preset-confirm-no").disabled = presetPending;
  $("carry-string").disabled = locked;
  // The combination notice describes the loaded form; the rest of the report stays until dismissed.
  if (valid) reportConflict = false;
  $("carry-conflict").hidden = !reportConflict;
  $("carry-report").hidden =
    !reportConflict && !$("carry-report-body").childElementCount;
}
const versionPhases = {
  a: 0, alpha: 0, b: 1, beta: 1, c: 2, rc: 2, pre: 2, preview: 2,
};
function releaseParts(version) {
  if (version.length > 64) return null;
  // Match the app's parse_version subset, including pre-releases and shortened releases.
  const match = /^[vV]?(\d{1,6}(?:\.\d{1,6}){0,5})(?:[-_.]?(alpha|beta|preview|pre|rc|a|b|c)[-_.]?(\d{1,6})?)?(?:[-_.]?(dev)[-_.]?(\d{1,6})?)?$/i.exec(version);
  if (!match) return null;
  const release = match[1].split(".").map(Number);
  while (release.length < 6) release.push(0);
  return release.concat(
    match[2] ? versionPhases[match[2].toLowerCase()] : match[4] ? -1 : 3,
    Number(match[3] || 0),
    match[4] ? 0 : 1,
    Number(match[5] || 0),
  );
}
function olderVersion(text) {
  // Only decide whether to offer carry-over here. The server checks the complete wrapper and recipe.
  const match = /^(?:```(?:\s*[a-zA-Z][\w+-]*\s+)?|[`'"])?\s*Clawshot-([^:\s]+):/.exec(text.trim()),
    source = match && releaseParts(match[1]),
    current = releaseParts(appVersion);
  if (!source || !current) return "";
  const index = source.findIndex((part, i) => part !== current[i]);
  return index >= 0 && source[index] < current[index] ? match[1] : "";
}
function renderCarry() {
  $("carry-row").hidden = !olderVersion($("settings-string").value);
}
function showShareString() {
  $("settings-string").value = shareString;
  renderCarry();
}
function renderSaved(entries, warning) {
  const list = $("saved-presets");
  list.replaceChildren();
  savedButtons = [];
  for (const entry of entries) {
    const name = entry.name,
      item = element("li", "saved-preset"),
      load = element("button", "saved-preset-load", name),
      overwrite = element("button", "", words.overwrite),
      remove = element("button", "", words.delete);
    load.setAttribute("aria-label", fill(words.load, { name }));
    overwrite.setAttribute("aria-label", fill(words.overwrite_label, { name }));
    remove.setAttribute("aria-label", fill(words.delete_label, { name }));
    load.dataset.keyAction = "Apply";
    overwrite.dataset.keyAction = words.overwrite;
    remove.dataset.keyAction = words.delete;
    bindHelp(item, { label: name, help: fill(words.load, { name }) });
    load.addEventListener("click", () =>
      loadCarry("load-preset", { name }, load),
    );
    overwrite.addEventListener("click", () =>
      openConfirm("overwrite", name, overwrite),
    );
    remove.addEventListener("click", () => openConfirm("delete", name, remove));
    item.append(load, overwrite, remove);
    list.append(item);
    savedButtons.push({ name, load, overwrite, remove });
  }
  list.hidden = !entries.length;
  $("preset-warning").textContent = warning;
  $("preset-warning").hidden = !warning;
  renderPresetActions();
}
async function refreshSaved() {
  const data = await api("schema");
  renderSaved(data.saved_presets, data.preset_warning);
}
// An entry removed elsewhere: show the list as it is now, without moving focus out of a dialog.
function refreshMissing(message) {
  if (message !== words.missing) return;
  refreshSaved()
    .then(() => {
      if (document.activeElement === document.body) focusAfter(null);
    })
    .catch((failure) => error(failure.message));
}
function focusAfter(target) {
  if (target?.isConnected && !target.disabled && target.getClientRects().length)
    target.focus();
  else
    (
      [...savedButtons.map((entry) => entry.load), $("save-preset")].find(
        (button) => !button.disabled,
      ) || $("preset-heading")
    ).focus();
}
// Exact imports have no migration report, but can still request an inactive skip.
function resetReportBody(data) {
  const body = $("carry-report-body"),
    heading = $("carry-report-heading");
  body.replaceChildren();
  heading.textContent = words.report_heading;
  if (data?.values.skip_zelda_courtyard && data.inactive.skip_zelda_courtyard) {
    if (
      !data.report ||
      (data.valid && data.source_version === appVersion &&
        !Object.values(data.report).some((part) => part.length))
    )
      heading.textContent = words.note_heading;
    const notice = element("p", "", data.inactive.skip_zelda_courtyard);
    notice.id = "carry-courtyard";
    body.append(notice);
  }
  return body;
}
function renderReport(data) {
  const body = resetReportBody(data),
    report = data.report;
  if (report.notice) body.append(element("p", "", report.notice));
  const section = (heading, rows) => {
    if (!rows.length) return;
    const list = element("ul");
    for (const row of rows) list.append(element("li", "", row));
    if (heading) body.append(element("h4", "", heading));
    body.append(list);
  };
  section(null, report.details || []);
  section(words.lost_heading, report.lost);
  section(words.renamed_heading, report.renamed);
  section(
    fill(words.added_heading, { version: data.source_version }),
    report.added,
  );
  section(words.missing_heading, report.missing);
  reportConflict = !data.valid;
  if (
    data.valid &&
    !body.childElementCount &&
    data.message === fill(words.carried, { version: data.source_version })
  )
    body.append(element("p", "", words.clean));
}
function clearReport(data) {
  resetReportBody(data);
  reportConflict = false;
  $("preset-status").textContent = "";
  renderPresetActions();
}
// A saved entry or an older string replaces the form through the revision guard, so a
// later edit wins. An unresolved combination keeps its supported values for correction
// but publishes no settings or share string.
async function loadCarry(route, body, origin) {
  clearTimeout(timer);
  const current = ++revision,
    before = valid;
  valid = false;
  syncing = true;
  presetPending = true;
  renderReady();
  try {
    const data = await api(route, body);
    if (current !== revision) return;
    values = data.values;
    inactive = data.inactive;
    settingsString = data.settings_string;
    shareString = data.share_string;
    renderSettings();
    valid = data.valid;
    renderReport(data);
    $("preset-status").textContent = data.message;
    $("settings-state").textContent = valid
      ? "Settings validated · string is up to date"
      : "Not applied — fix the setting before generating";
    error(data.error, data.error ? $("preset-status") : null);
  } catch (e) {
    if (current === revision) {
      valid = before;
      error(e.message, route === "carry-settings" ? $("carry-row") : null);
    }
    refreshMissing(e.message);
  } finally {
    presetPending = false;
    if (current === revision) syncing = false;
    renderReady();
  }
  if (current !== revision) return;
  if (!$("carry-report").hidden) $("carry-report").focus();
  else if ([document.body, origin].includes(document.activeElement))
    focusAfter(origin.getClientRects().length ? origin : $("settings-string"));
  // Restoring focus to the report or button can scroll the alert back out of view.
  revealSettingsError();
}
function openSave() {
  $("preset-name").value = "";
  $("preset-save-error").textContent = "";
  openDialog("preset-save-dialog");
  $("preset-name").focus();
}
function openConfirm(kind, name, opener) {
  const prefix = kind === "delete" ? "delete" : "overwrite";
  confirmAction = { kind, name, opener };
  $("preset-confirm-title").textContent = words[prefix + "_title"];
  $("preset-confirm-text").textContent = fill(words[prefix + "_help"], { name });
  $("preset-confirm-yes").textContent = words[prefix + "_confirm"];
  $("preset-confirm-error").textContent = "";
  renderPresetActions();
  openDialog("preset-confirm-dialog");
  $("preset-confirm-no").focus();
}
// One preset change at a time; its error stays in the open dialog. A failed write shows
// no success, and the list is only replaced from the server's answer.
async function presetRequest(errorTarget, run) {
  let target = document.activeElement;
  errorTarget.textContent = "";
  presetPending = true;
  renderPresetActions();
  try {
    target = await run();
  } catch (e) {
    errorTarget.textContent = e.message;
    refreshMissing(e.message);
  } finally {
    presetPending = false;
    renderPresetActions();
  }
  focusAfter(target);
}
function finishPresetChange(data) {
  confirmAction = null;
  for (const id of ["preset-confirm-dialog", "preset-save-dialog"])
    if ($(id).open) closeDialog(id);
  renderSaved(data.saved_presets, data.preset_warning);
  $("preset-status").textContent = data.message;
}
function submitSave() {
  return presetRequest($("preset-save-error"), async () => {
    saveValues = readValues();
    const data = await api("save-preset", {
      name: $("preset-name").value,
      values: saveValues,
      overwrite: false,
    });
    if ("exists" in data) {
      openConfirm("collision", data.exists, $("preset-name"));
      return $("preset-confirm-no");
    }
    finishPresetChange(data);
    return $("save-preset");
  });
}
function confirmPreset() {
  const { kind, name } = confirmAction;
  return presetRequest($("preset-confirm-error"), async () => {
    if (kind === "delete") {
      const index = savedButtons.findIndex((entry) => entry.name === name);
      finishPresetChange(await api("delete-preset", { name }));
      return savedButtons[Math.min(index, savedButtons.length - 1)]?.load || null;
    }
    // Overwrite takes the settings shown now; a collision keeps those read when Save was pressed.
    if (kind === "overwrite") saveValues = readValues();
    finishPresetChange(
      await api("save-preset", {
        name: kind === "collision" ? $("preset-name").value : name,
        values: saveValues,
        overwrite: true,
      }),
    );
    if (kind === "collision") return $("save-preset");
    const key = name.toLowerCase();
    return (
      savedButtons.find((entry) => entry.name.toLowerCase() === key)
        ?.overwrite || null
    );
  });
}
function suggestOutput() {
  if (!outputCustom && outputRoot)
    $("output").value =
      outputRoot +
      (outputRoot.includes("\\") ? "\\" : "/") +
      "seed-" +
      $("seed").value;
}
function preferenceWarning(message) {
  $("preferences-warning").textContent = message || "";
  $("preferences-warning").hidden = !message;
}
function updateLibraryActions() {
  for (const { button, kind, entry } of libraryActions) {
    if (kind === "select") {
      const selected = resultScreen === "seeds" && resultOutput === entry.output;
      button.closest(".seed-entry").classList.toggle("selected", selected);
      button.setAttribute("aria-current", String(selected));
    }
    button.disabled = choosing || (
      kind === "play"
        ? busy ||
          playState.running ||
          !entry.playable ||
          !playAvailable ||
          !gameCanPlay
        : kind === "open"
          ? !openAvailable
          : kind === "note"
            ? !entry.note_available
            : busy || !entry.playable);
  }
}
async function chooseSeed(output, play = false) {
  const origin = document.activeElement;
  choosing = true;
  renderReady();
  renderPlay();
  updateLibraryActions();
  try {
    const reply = play
      ? await api("play", { game: $("game-folder").value, output, expected: output || resultOutput })
      : await api("select-seed", { output });
    window.dispatchEvent(new CustomEvent("clawshot-follow", { detail: reply.tracking }));
    if (play) await refreshJob();
    else {
      ++pollRevision;
      renderJob(reply);
      if (playState.running) refreshJob();
    }
  } finally {
    choosing = false;
    renderReady();
    renderPlay();
    updateLibraryActions();
    if (document.activeElement === document.body && origin?.getClientRects().length) origin.focus();
  }
}
async function refreshSeeds() {
  try {
    const data = await api("seeds");
    preferenceWarning(data.warning);
    if ($("seed-list").contains($("alert"))) error("");
    $("seed-list").replaceChildren();
    libraryActions = [];
    for (const entry of data.seeds) {
      const card = element("article", "seed-entry"),
        title = entry.seed === undefined ? entry.name : "Seed " + entry.seed;
      card.append(
        element(
          "h3",
          "",
          title + (entry.short_hash ? " · " + entry.short_hash : ""),
        ),
      );
      card.append(element("code", "seed-folder", entry.output));
      card.append(
        element(
          "p",
          "help",
          entry.playable
            ? "Clawshot " +
                entry.clawshot_version +
                " · checked when you select or play"
            : entry.reason,
        ),
      );
      if (!entry.playable) {
        $("seed-list").append(card);
        continue;
      }
      const actions = element("div", "result-actions");
      const add = (label, kind, action) => {
        const button = element("button", "", label);
        button.dataset.keyAction = label;
        button.addEventListener("click", async () => {
          error("");
          try {
            await action();
          } catch (e) {
            error(e.message, actions);
            $("alert").scrollIntoView({ block: "nearest" });
          }
        });
        libraryActions.push({ button, kind, entry });
        actions.append(button);
      };
      add("Select and track", "select", () => chooseSeed(entry.output));
      add("Play", "play", () => chooseSeed(entry.output, true));
      add("Open folder", "open", () =>
        api("open", { target: "folder", output: entry.output }),
      );
      add("Play note (spoilers)", "note", () =>
        documentView("note", entry.output),
      );
      card.append(actions);
      bindHelp(card, {
        ...inputs["saved-seed"],
        label: title,
        note: inputs["saved-seed"].note + " Hash: " + entry.short_hash,
      });
      $("seed-list").append(card);
    }
    $("seed-library-status").textContent = data.seeds.length
      ? "Select and track or Play switches Tracker, Checks and OBS. Your seed settings stay the same."
      : "No saved seeds found. Generate one, or choose Find seeds.";
    updateLibraryActions();
  } catch (e) {
    error(e.message);
  }
}
async function browse(kind) {
  $("dump-dialog").close();
  $("update-dialog").close();
  document
    .querySelectorAll("[data-browse], #browse-dump, #browse-update")
    .forEach((el) => (el.disabled = true));
  try {
    const data = await api("browse", {
      kind,
      seed: Number($("seed").value),
      window: {
        x: Math.round(window.screenX),
        y: Math.round(window.screenY),
        width: Math.round(window.outerWidth),
        height: Math.round(window.outerHeight),
      },
    });
    if (!data.path) return;
    preferenceWarning(data.warning);
    if (kind === "seeds") {
      await refreshSeeds();
      return;
    }
    if (kind === "emulator_mods") {
      emulatorFolder = data.path;
      renderEmulator();
      return;
    }
    const field = kind.startsWith("dump-")
      ? "dump"
      : kind.startsWith("update-")
        ? "update"
        : kind;
    $(field === "game" ? "game-folder" : field).value = data.path;
    if (field === "output") outputCustom = true;
    else if (field === "update") {
      if ($("dump").value) await detect("dump");
    } else await detect(field);
  } catch (e) {
    error(e.message);
  } finally {
    document
      .querySelectorAll("[data-browse], #browse-dump, #browse-update")
      .forEach((el) => (el.disabled = !dialogsAvailable));
  }
}
function filesNotice() {
  const making = activeScreen === "settings" && !busy && resultScreen !== "settings";
  const library = activeScreen === "seeds" || (activeScreen === "settings" && resultScreen === "settings");
  const dumpFailed = $("dump-status").classList.contains("bad");
  let message = "";
  if (making && dumpFailed) message = $("dump-status").textContent;
  if (library) {
    if (dumpFailed) message = "Your game files didn't pass the check. Only making a new seed needs them. ";
    if (playAvailable && !gameCanPlay)
      message += "To play, choose your Hookshot or Longshot folder and press Detect.";
    else if (dumpFailed && playAvailable) message += "You can still play your seeds.";
  }
  $("files-reason").textContent = message;
  $("files-notice").hidden = !message;
}
function gameStatus(state) {
  const ready = state === "verified";
  const light = $("game-light");
  light.dataset.state = state;
  light.textContent = ready ? "Game verified" : state === "checking" ? "Checking game files" :
    $("dump").value.trim() ? "Check game files" : "Set up game";
  $("go-settings").textContent = ready ? "Go to seed settings" : "Explore seed settings";
  $("go-settings").classList.toggle("primary", ready);
  if (!busy && resultScreen !== "settings") {
    $("start-job").textContent = ready ? "Generate seed" : light.textContent;
    $("start-job").dataset.keyAction = ready ? "Generate" : "Set up";
  }
}
function invalidateDump() {
  $("dump-status").className = "value-cell detection";
  $("dump-status").textContent = "Not checked · press Check";
  gameStatus("unchecked");
}
function renderUpdate() {
  $("update-row").hidden = !$("update-separate").checked;
}
function separateUpdate() {
  return $("update-separate").checked ? $("update").value : "";
}
// A check blocks the page behind a modal until it answers or is cancelled; a
// cancelled check's late answer is ignored here and dropped by the server.
// Ids are random, not a counter: a counter restarts on reload, so a cancel the
// server got after its check answered could match a later check's id.
function newCheckId() {
  const [high, low] = crypto.getRandomValues(new Uint32Array(2));
  return (high >>> 11) * 2 ** 32 + low; // 53 bits, the server's limit
}
function cancelCheck() {
  if (!activeCheck) return;
  const { check, controller } = activeCheck;
  controller.abort();
  api("cancel-check", { check }).catch(() => {});
}
async function detect(kind, fillDump = true) {
  if (kind === "game") {
    gameCanPlay = false;
    launchTarget = "";
    ++launchRevision;
  }
  const field = $(kind === "game" ? "game-folder" : kind),
    checkedPath = field.value,
    button = $(kind === "dump" ? "check-dump" : "check-game"),
    status = $(kind + "-status");
  const check = newCheckId(),
    controller = new AbortController();
  activeCheck = { check, controller };
  if (!$("check-dialog").open) openDialog("check-dialog");
  button.disabled = true;
  if (kind === "dump") gameStatus("checking");
  status.textContent = "Checking…";
  status.className = "value-cell detection";
  try {
    if (kind === "dump" && $("update-separate").checked && !separateUpdate().trim())
      throw new Error("Choose your separate update, or untick Update if it is already included.");
    const body = { [kind]: checkedPath, check };
    if (kind === "dump" && separateUpdate()) body.update = separateUpdate();
    const data = await api("detect", body, controller.signal),
      info = data[kind];
    // Game blur normalization may finish in flight. Dump detection can also redirect a picked layer to its root.
    if (kind === "game" && field.value !== checkedPath && field.value !== info.selected_folder) return;
    preferenceWarning(data.warning);
    status.className = "value-cell detection good";
    if (kind === "dump") {
      $("dump").value = info.path;
      if (info.update) $("update").value = info.update;
      status.textContent =
        "Verified Version " +
        info.version +
        " · " +
        info.kind +
        (info.update ? " + separate update" : "") +
        " · build " +
        info.build;
    } else {
      setGameInfo(info);
      field.value = info.selected_folder;
      // Longshot 4 uses the current profile's version, or the library default if none; HOS_MODS is not read there.
      status.textContent =
        gameLabel + " " +
        (info.version || "unknown version") +
        (info.reason
          ? " · " + info.reason
          : gameProfile
            ? " · Longshot 4 profile saves · your Longshot profile: " +
              info.player_profile
            : " · mods supported");
      if (info.reason) status.className = "value-cell detection bad";
      if (fillDump && !$("dump").value.trim()) {
        $("dump").value = info.romfs || info.nups[0] || "";
        if ($("dump").value) await detect("dump");
      }
    }
    error("");
  } catch (e) {
    status.className = "value-cell detection bad";
    status.textContent = controller.signal.aborted
      ? "Check cancelled. Press " +
        (kind === "dump" ? "Check" : "Detect") +
        " to try again."
      : e.message;
  } finally {
    if (activeCheck?.check === check) {
      activeCheck = null;
      closeDialog("check-dialog");
    }
    button.disabled = false;
    if (kind === "dump") gameStatus(status.classList.contains("good") ? "verified" : "unchecked");
    if (activeScreen === "app" && !$("game").hidden)
      describe(document.querySelector(`[data-interface=${kind === "game" ? "runtime" : kind}]`));
    renderPlay();
    updateLibraryActions();
  }
}
function renderEmulator() {
  $("emulator-folder").textContent =
    emulatorFolder || "Choose your emulator's mod folder for this game.";
  $("confirm-emulator").disabled = !emulatorFolder || !copyAvailable || busy;
  $("use-eden").hidden = !edenFolder;
  $("use-eden").textContent = "Use Eden folder: " + edenFolder;
}
function setGameInfo(info) {
  gameCanPlay = info.supports_mods && !info.reason;
  gameLabel = info.game;
  gameProfile = info.start_form === "profile";
  launchTarget = info.launch_target;
}
async function refreshLaunchTarget() {
  const path = $("game-folder").value;
  if (!path.trim() || activeCheck || playState.running) return;
  const revision = ++launchRevision;
  try {
    const info = await api("launch-target", { game: path });
    if (revision !== launchRevision || path !== $("game-folder").value) return;
    setGameInfo(info);
  } catch {
    if (revision !== launchRevision || path !== $("game-folder").value) return;
    launchTarget = "";
    gameCanPlay = false;
  }
  renderPlay();
  updateLibraryActions();
}
function renderPlay() {
  filesNotice();
  const selected = Boolean($("game-folder").value.trim());
  const target = playState.running ? playState.launch_target : launchTarget;
  $("launch-target").textContent = target
    ? target.replace("Detect on Game", "Detect in Game files")
    : "Launches: unknown — Detect in Game files.";
  $("track-result").disabled = choosing;
  $("play-seed").disabled =
    choosing || !playAvailable || !gameCanPlay || busy || playState.running;
  $("save-isolation").hidden = !selected;
  $("emulator-steps").hidden = playAvailable && gameCanPlay;
  $("copy-emulator").disabled = !copyAvailable || busy;
  $("play-status").textContent = playState.running
    ? "A seed is running. Quit that game before starting another."
    : !selected
      ? "Play needs a Hookshot or Longshot folder. Choose and Detect it in App settings → Game files."
      : !playAvailable
        ? playUnavailableReason
        : !gameCanPlay
          ? "Choose Detect beside your Hookshot or Longshot folder in Game files to enable Play."
          : playState.output === resultOutput && playState.error
            ? playState.error
            : "Ready to play in " +
              gameLabel +
              (gameProfile
                ? " 4 with this seed's own profile and saves."
                : " with separate saves for this seed.");
  $("play-paths").textContent =
    playState.output === resultOutput && playState.user
      ? "Seed saves: " + playState.user + " · Log: " + playState.log +
        (playState.options?.message ? " · " + playState.options.message : "")
      : "";
}
function renderJob(state) {
  const previousOutput = resultOutput;
  const wasRunning = playState.running;
  busy = ["running", "cancelling"].includes(state.status);
  const loaded = state.status === "loaded",
    created = state.status === "succeeded";
  resultScreen = loaded ? "seeds" : created ? "settings" : null;
  const resultHome = created ? $("created") : description;
  if ($("result").parentElement !== resultHome) resultHome.prepend($("result"));
  playState = state.play || { running: false };
  resultOutput = state.result?.output || "";
  $("track-result").hidden = !created;
  $("result-title").textContent = loaded ? "Seed files verified" : "Seed created";
  if (created) {
    $("start-job").textContent = "Make another seed";
    $("start-job").dataset.keyAction = "Edit";
  } else gameStatus($("game-light").dataset.state || "unchecked");
  const stages = state.stages.length ? state.stages : initialStages;
  $("job-progress").hidden = !busy && !["failed", "cancelled"].includes(state.status);
  $("job-error").hidden = !state.error;
  $("job-error").textContent = state.error?.message || "";
  $("start-job").hidden = busy;
  $("enter-shared").disabled = busy;
  const names = {
    pending: "Waiting",
    active: "Working",
    done: "✓ Done",
    failed: "Failed",
    cancelled: "Cancelled",
  };
  for (const [index, stage] of stages.entries()) {
    let row = $("stages").children[index];
    if (!row) {
      row = element("div");
      row.tabIndex = 0;
      row.dataset.nav = "";
      bindHelp(row, inputs["stage-" + stage.key]);
      const value = element("div", "stage-value");
      value.append(element("span"), element("time"));
      row.append(element("span", "stage-label", stage.label), value);
      $("stages").append(row);
    }
    row.className = "progress-step " + stage.status;
    row.lastElementChild.firstElementChild.textContent = names[stage.status];
    row.lastElementChild.lastElementChild.textContent = stage.status === "pending" ? "—" :
      Math.floor(stage.seconds / 60) + ":" + String(Math.floor(stage.seconds % 60)).padStart(2, "0");
  }
  const done = stages.filter((stage) => stage.status === "done").length;
  $("progress-fill").style.width = (100 * done) / stages.length + "%";
  document.querySelector(".progress-track").setAttribute("aria-valuenow", done);
  renderReady();
  $("cancel-job").hidden = !busy;
  $("cancel-job").disabled = state.status === "cancelling";
  $("generation-inputs")
    .querySelectorAll("input, button")
    .forEach(
      (el) =>
        (el.disabled =
          busy || (el.matches("[data-browse]") && !dialogsAvailable)),
    );
  $("job-state").hidden = !busy && state.status !== "cancelled";
  $("job-state").textContent = busy
    ? "Working locally · " + Math.floor(state.seconds) + "s"
    : state.status === "cancelled"
      ? "Cancelled. Existing seeds were left alone."
      : state.status === "succeeded"
        ? "Complete. Previous seeds are unchanged."
        : "Your current game stays as it is.";
  $("result").hidden = activeScreen !== resultScreen;
  if (created && resultOutput !== previousOutput && activeScreen === "settings")
    document.querySelector(".main-panel").scrollTop = 0;
  if (resultOutput !== previousOutput) {
    $("share-status").textContent = "";
    if (!$("result").hidden) document.querySelector(".description-panel").scrollTop = 0;
  }

  if (state.result) {
    const count = (number, noun) =>
      number + " " + noun + (number === 1 ? "" : "s");
    $("result-summary").textContent =
      "Seed " +
      state.result.seed +
      " · " +
      count(state.result.shuffled, "shuffled check") +
      " · " +
      count(state.result.resources, "mod file");
    $("result-number").value = state.result.seed;
    $("result-settings").value = state.result.share_string;
    $("result-hash").value = state.result.short_hash;
    $("result-path").textContent = state.result.output;
  }
  renderPlay();
  if (resultScreen && (resultOutput !== previousOutput || (wasRunning && !playState.running)))
    refreshLaunchTarget();
  updateLibraryActions();
  if (state.status === "succeeded" && resultOutput !== lastLibraryOutput) {
    lastLibraryOutput = resultOutput;
    refreshSeeds();
  }
  updateHints();
}
async function refreshJob() {
  const request = ++pollRevision;
  clearTimeout(pollTimer);
  try {
    const state = await api("job");
    if (request !== pollRevision) return;
    pollMisses = 0;
    $("job-connection-warning").hidden = true;
    renderJob(state);
    if (busy || playState.running)
      pollTimer = setTimeout(refreshJob, busy ? 500 : 1000);
  } catch {
    if (request !== pollRevision) return;
    pollMisses = Math.min(pollMisses + 1, 5);
    $("job-connection-warning").hidden = pollMisses < 3;
    pollTimer = setTimeout(refreshJob, Math.min(1000 * 2 ** (pollMisses - 1), 15000));
  }
}
async function normalizePath(input) {
  const original = input.value;
  if (!original) return;
  const data = await api("normalize-path", {
    path: original, kind: input.id === "game-folder" ? "game" : input.id,
  });
  if (input.value === original) input.value = data.path;
}
async function startJob() {
  if (resultScreen === "settings") {
    try {
      renderJob(await api("select-seed", { output: null }));
    } catch (e) {
      error(e.message);
    }
    return;
  }
  if ($("game-light").dataset.state !== "verified") {
    $("game-light").click();
    $("dump").focus();
    return;
  }
  if (!valid || syncing) {
    error("Apply or correct your settings before generating");
    return;
  }
  const seed = Number($("seed").value);
  if (!$("seed").value || !Number.isSafeInteger(seed)) {
    $("job-error").hidden = false;
    $("job-error").textContent = "Enter a whole seed number between −9007199254740991 and 9007199254740991, or choose Random.";
    $("seed").focus();
    $("job-error").scrollIntoView({ block: "nearest" });
    return;
  }
  $("start-job").disabled = true;
  document.querySelector(".main-panel").scrollTop = 0;
  error("");
  try {
    for (const input of document.querySelectorAll("[data-path]"))
      await normalizePath(input);
    renderJob(
      await api("generate", {
        dump: $("dump").value,
        game: $("game-folder").value,
        update: separateUpdate(),
        output: $("output").value,
        seed,
        settings: settingsString,
      }),
    );
    refreshJob();
  } catch (e) {
    $("job-error").textContent = e.message;
    $("job-error").hidden = false;
    renderReady();
  }
}
function openDialog(id) {
  $(id).showModal();
  updateHints();
}
function closeDialog(id) {
  $(id).close();
  updateHints();
}
function renderNote(text, target) {
  target.replaceChildren();
  let paragraph = [],
    table = null;
  const flush = () => {
    if (paragraph.length) target.append(element("p", "", paragraph.join(" ")));
    paragraph = [];
  };
  for (const line of text.split(/\r?\n/)) {
    const heading = line.match(/^(#{1,6}) (.*)$/);
    if (heading) {
      flush();
      table = null;
      target.append(
        element(heading[1].length === 1 ? "h3" : "h4", "", heading[2]),
      );
    } else if (line.startsWith("|")) {
      flush();
      const cells = line
        .trim()
        .slice(1, -1)
        .split(/(?<!\\)\|/)
        .map((cell) => cell.trim().replace(/\\\|/g, "|"));
      if (cells.every((cell) => /^:?-+:?$/.test(cell))) continue;
      const header = table === null;
      if (header) {
        table = element("table");
        target.append(table);
      }
      const row = element("tr");
      for (const cell of cells)
        row.append(element(header ? "th" : "td", "", cell));
      table.append(row);
    } else {
      table = null;
      if (!line.trim()) flush();
      else paragraph.push(line);
    }
  }
  flush();
}
async function documentView(file, output) {
  const confirmed =
    file !== "spoiler" ||
    confirm(
      "Reveal the spoiler? This shows all shuffled item locations and hints.",
    );
  if (!confirmed) return;
  try {
    const data = await api("result", {
      file,
      confirmed,
      ...(output ? { output } : {}),
    });
    $("document-title").textContent =
      file === "note" ? "Play note (spoilers)" : data.name;
    $("document-text").textContent = data.text;
    $("document-text").hidden = file === "note";
    $("document-note").hidden = file !== "note";
    if (file === "note") renderNote(data.text, $("document-note"));
    openDialog("document-dialog");
  } catch (e) {
    error(e.message);
  }
}

document
  .querySelectorAll("[data-screen]")
  .forEach((el) => el.addEventListener("click", () => show(el.dataset.screen)));
document
  .querySelectorAll("[data-next]")
  .forEach((el) => el.addEventListener("click", () => show(el.dataset.next, true)));
document.querySelectorAll("[data-pref]").forEach((button) => {
  button.addEventListener("click", () => {
    const name = button.dataset.pref;
    for (const section of document.querySelectorAll("[data-options]"))
      section.hidden = section.id !== name;
    for (const choice of document.querySelectorAll(".preferences button"))
      choice.setAttribute("aria-pressed", String(choice.dataset.pref === name));
    show("app");
    document.querySelector(`.preferences [data-pref="${name}"]`).focus();
  });
});
$("check-dump").addEventListener("click", () => detect("dump"));
$("check-game").addEventListener("click", () => detect("game"));
$("browse-dump").addEventListener("click", () => openDialog("dump-dialog"));
$("close-dump").addEventListener("click", () => closeDialog("dump-dialog"));
$("browse-update").addEventListener("click", () => openDialog("update-dialog"));
$("close-update").addEventListener("click", () =>
  closeDialog("update-dialog"),
);
for (const id of ["dump", "update"]) $(id).addEventListener("input", invalidateDump);
$("update-separate").addEventListener("change", () => {
  renderUpdate();
  invalidateDump();
  if ($("dump").value && (!$("update-separate").checked || $("update").value))
    detect("dump");
});
$("cancel-check").addEventListener("click", cancelCheck);
$("check-dialog").addEventListener("cancel", (event) => {
  event.preventDefault(); // Esc cancels the check; the dialog closes when it ends
  cancelCheck();
});
document
  .querySelectorAll("[data-browse]")
  .forEach((el) =>
    el.addEventListener("click", () => browse(el.dataset.browse)),
  );
document.querySelectorAll("[data-path]").forEach((input) =>
  input.addEventListener("change", async () => {
    try {
      await normalizePath(input);
    } catch (e) {
      error(e.message);
    }
  }),
);
for (const [id, action] of Object.entries({
  "carry-string": "Apply",
  "check-game": "Detect",
  "check-dump": "Check",
  "random-seed": "Randomize",
  "copy-string": "Copy",
  "apply-string": "Apply",
  "cancel-job": "Cancel",
  "reveal-spoiler": "Reveal",
}))
  $(id).dataset.keyAction = action;
$("output").addEventListener("input", () => (outputCustom = true));
$("seed").addEventListener("input", suggestOutput);
function randomizeSeed() {
  const number = new Uint32Array(1);
  crypto.getRandomValues(number);
  $("seed").value = String(number[0]);
  suggestOutput();
}
$("random-seed").addEventListener("click", randomizeSeed);
$("apply-string").addEventListener("click", applyString);
async function copyField(id, status, discord = false) {
  const input = $(id);
  try {
    await navigator.clipboard.writeText(discord ? "`" + input.value + "`" : input.value);
    $(status).textContent = discord ? "Copied for Discord (in backticks)" : "Copied";
  } catch {
    input.focus();
    input.select();
    $(status).textContent = "Selected — press Ctrl+C or Command+C to copy" +
      (discord ? ", then wrap it in single backticks on Discord." : "");
  }
}
document
  .querySelectorAll("[data-copy]")
  .forEach((button) =>
    button.addEventListener("click", () =>
      copyField(button.dataset.copy, "share-status", button.hasAttribute("data-discord")),
    ),
  );
$("enter-shared").addEventListener("click", () => openDialog("shared-dialog"));
$("close-shared").addEventListener("click", () => closeDialog("shared-dialog"));
$("apply-shared").addEventListener("click", async () => {
  let requested = false;
  try {
    if (
      !$("shared-number").value ||
      !Number.isSafeInteger(Number($("shared-number").value))
    )
      throw new Error("Enter a whole seed number.");
    requested = true;
    const data = await api("shared-seed", {
      seed: Number($("shared-number").value),
      settings_string: $("shared-settings").value,
    });
    clearTimeout(timer);
    ++revision;
    values = data.values;
    inactive = data.inactive;
    settingsString = data.settings_string;
    shareString = data.share_string;
    $("seed").value = String(data.seed);
    renderSettings();
    valid = true;
    clearReport(data);
    syncing = false;
    suggestOutput();
    renderJob(await api("select-seed", { output: null }));
    closeDialog("shared-dialog");
    error("");
  } catch (e) {
    // Strict replay still refuses an older string; only point to the separate carry-over.
    $("shared-error").textContent =
      requested && olderVersion($("shared-settings").value)
        ? e.message + " " + words.shared_guidance
        : e.message;
  }
});
$("copy-string").addEventListener("click", () =>
  copyField("settings-string", "settings-state"),
);
$("copy-discord").addEventListener("click", () =>
  copyField("settings-string", "settings-state", true),
);
$("settings-string").addEventListener("input", () => {
  clearTimeout(timer);
  ++revision;
  valid = false;
  renderReady();
  renderCarry();
  if ($("settings-string").hasAttribute("aria-invalid")) error("");
  $("settings-state").textContent = "String edited — Apply to update controls";
});
$("save-preset").addEventListener("click", openSave);
$("preset-save-confirm").addEventListener("click", submitSave);
$("preset-save-cancel").addEventListener("click", () =>
  closeDialog("preset-save-dialog"),
);
$("preset-name").addEventListener("keydown", (event) => {
  if (event.key !== "Enter" || event.isComposing) return;
  event.preventDefault();
  $("preset-save-confirm").click();
});
$("preset-confirm-yes").addEventListener("click", confirmPreset);
$("preset-confirm-no").addEventListener("click", () =>
  closeDialog("preset-confirm-dialog"),
);
for (const id of ["preset-save-dialog", "preset-confirm-dialog"])
  $(id).addEventListener("cancel", (event) => {
    if (presetPending) event.preventDefault(); // a request in flight decides what follows
  });
// Esc and Cancel close through here; a completed change has already cleared confirmAction.
$("preset-save-dialog").addEventListener("close", () =>
  focusAfter($("save-preset")),
);
$("preset-confirm-dialog").addEventListener("close", () => {
  if (!confirmAction) return;
  const { opener } = confirmAction;
  confirmAction = null;
  renderPresetActions();
  focusAfter(opener);
});
$("dismiss-report").addEventListener("click", () => {
  clearReport();
  focusAfter(null);
});
$("carry-string").addEventListener("click", () =>
  loadCarry(
    "carry-settings",
    { settings_string: $("settings-string").value },
    $("carry-string"),
  ),
);
$("start-job").addEventListener("click", startJob);
$("refresh-seeds").addEventListener("click", refreshSeeds);
$("play-seed").dataset.keyAction = "Play";
$("track-result").addEventListener("click", async () => {
  error("");
  try {
    await chooseSeed(resultOutput);
    if (activeScreen === "settings") show("tracker", true);
  } catch (e) {
    error(e.message, $("result-summary"));
  }
});
$("play-seed").addEventListener("click", async () => {
  error("");
  try {
    await chooseSeed(null, true);
  } catch (e) {
    error(e.message, $("result-summary"));
  }
});
$("game-folder").addEventListener("input", () => {
  gameCanPlay = false;
  launchTarget = "";
  ++launchRevision;
  $("game-status").textContent = "Not checked · choose Detect";
  $("game-status").className = "value-cell detection";
  renderPlay();
  updateLibraryActions();
});
$("cancel-job").addEventListener("click", async () => {
  try {
    renderJob(await api("cancel", {}));
    refreshJob();
  } catch (e) {
    error(e.message);
  }
});
$("open-folder").addEventListener("click", async () => {
  try {
    await api("open", { target: "folder" });
  } catch (e) {
    error(e.message);
  }
});
$("copy-emulator").addEventListener("click", () => {
  renderEmulator();
  $("emulator-copy-status").textContent = "";
  openDialog("emulator-dialog");
});
$("close-emulator").addEventListener("click", () =>
  closeDialog("emulator-dialog"),
);
$("use-eden").addEventListener("click", async () => {
  try {
    const data = await api("choose-eden", {});
    emulatorFolder = data.path;
    preferenceWarning(data.warning);
    renderEmulator();
  } catch (e) {
    $("emulator-copy-status").textContent = e.message;
  }
});
$("confirm-emulator").addEventListener("click", async () => {
  $("confirm-emulator").disabled = true;
  try {
    const data = await api("copy-emulator", {
      output: resultOutput,
      confirmed: true,
    });
    $("emulator-copy-status").textContent =
      "Copied to " + data.path + ". " + data.warning;
  } catch (e) {
    $("emulator-copy-status").textContent = e.message;
  } finally {
    renderEmulator();
  }
});
$("read-note").addEventListener("click", () => documentView("note"));
$("reveal-spoiler").addEventListener("click", () => documentView("spoiler"));
$("close-document").addEventListener("click", () =>
  closeDialog("document-dialog"),
);
document
  .querySelectorAll("dialog")
  .forEach((dialog) => dialog.addEventListener("close", updateHints));
window.addEventListener("focus", () => {
  if (document.documentElement.dataset.ready === "true" && resultScreen && !busy)
    refreshLaunchTarget();
});
window.addEventListener("beforeunload", (event) => {
  if (busy) {
    event.preventDefault();
    event.returnValue = "";
  }
});

(async () => {
  try {
    const data = await api("schema");
    metadata = data.schema;
    values = data.values;
    settingsString = data.settings_string;
    shareString = data.share_string;
    inputs = data.inputs;
    inactive = data.inactive;
    initialStages = data.stages;
    outputRoot = data.output_root;
    dialogsAvailable = data.dialogs_available;
    document.querySelectorAll("[data-browse], #browse-dump, #browse-update").forEach((el) => {
      el.disabled = !dialogsAvailable;
      if (!dialogsAvailable)
        el.title = "Disabled in --no-open; paste a path instead";
    });
    openAvailable = data.open_available;
    $("open-folder").disabled = !openAvailable;
    preferenceWarning(data.preferences_warning);
    $("dump").value = data.paths.dump || "";
    $("game-folder").value = data.paths.game || "";
    $("update").value = data.paths.update || "";
    $("update-separate").checked = Boolean(data.paths.update);
    renderUpdate();
    emulatorFolder = data.paths.emulator_mods || "";
    edenFolder = data.eden_folder || "";
    copyAvailable = data.copy_available;
    playAvailable = data.play_available;
    playUnavailableReason = data.play_unavailable_reason;
    randomizeSeed();
    document
      .querySelectorAll("[data-interface]")
      .forEach((el) => bindHelp(el, inputs[el.dataset.interface]));
    for (const preset of data.presets) {
      const button = element("button", "", preset.label);
      button.dataset.preset = preset.id;
      button.dataset.settings = preset.settings_string;
      bindHelp(button, preset);
      button.dataset.keyAction = "Apply";
      button.addEventListener("click", async () => {
        $("settings-string").value = preset.share_string;
        await applyString();
        if (valid)
          $("settings-state").textContent = preset.label + " preset applied";
      });
      $("presets").append(button);
    }
    words = data.preset_words;
    appVersion = data.version;
    for (const el of document.querySelectorAll("[data-word]"))
      el.textContent = words[el.dataset.word];
    bindHelp($("save-preset"), { label: words.save, help: words.save_help });
    renderSaved(data.saved_presets, data.preset_warning);
    $("version").textContent = "v" + data.version;
    renderSettings();
    valid = true;
    const prefs = data.tracker_preferences;
    const start = prefs.reopen && prefs.selection ? "tracker" : data.paths.dump ? "settings" : "app";
    const route = location.hash.slice(1);
    show(screens.includes(route) ? route : start);
    if (prefs.reopen_warning && activeScreen !== "tracker") {
      $("reopen-notice").hidden = false;
      $("reopen-reason").textContent = prefs.reopen_warning;
    }
    await refreshJob();
    await refreshSeeds();
    const hadDump = Boolean($("dump").value);
    if ($("game-folder").value) await detect("game", !hadDump);
    if (hadDump) await detect("dump");
    document.documentElement.dataset.ready = "true";
    ClawshotUpdates.start(data.updates, api);
  } catch (e) {
    error(e.message);
  }
})();
