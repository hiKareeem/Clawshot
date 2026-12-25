"use strict";

// OBS sections, in drawing order. `quest` (older URLs) means collection, songs and rewards. Missing, empty or
// unknown selections use the defaults, which keep the compact view within about 300x1000 px: dungeon keys, the
// collection line, items, stones and medallions (songs and Checks by area are opt-in).
const TRACKER_SECTIONS = ["dungeons", "collection", "items", "songs", "rewards", "areas"];
const DEFAULT_SECTIONS = ["dungeons", "collection", "items", "rewards"];
const SECTION_ALIASES = {quest: ["collection", "songs", "rewards"]};

function parseTrackerSections(fragment) {
  const value = new URLSearchParams(fragment.replace(/^#/, "")).get("sections");
  if (!value) return DEFAULT_SECTIONS.slice();
  const selected = value.split(",").map((part) => part.trim()).flatMap((part) => SECTION_ALIASES[part] || [part]);
  if (selected.some((part) => !TRACKER_SECTIONS.includes(part))) return DEFAULT_SECTIONS.slice();
  return TRACKER_SECTIONS.filter((part) => selected.includes(part));
}

// OBS dungeon names: full, short (the default) or none; anything else is short.
const DUNGEON_NAME_MODES = ["full", "short", "none"];

function parseDungeonNames(fragment) {
  const value = new URLSearchParams(fragment.replace(/^#/, "")).get("names");
  return DUNGEON_NAME_MODES.includes(value) ? value : "short";
}

// Player words for supply locations, not world-region identifiers. Kept separate from access rules; the
// coverage test renders every resource event and shop so newly printable sources cannot leak internal names.
const SUPPLY_PLACES = {
  "Bottom of the Well Main Area": "the Bottom of the Well's main room",
  "Child Spirit Before Locked Door": "the Spirit Temple's child route, before the locked door",
  "Child Spirit Temple Beyond Metal Bridges": "the Spirit Temple's child route, beyond the metal bridges",
  "DMC Central Local": "Death Mountain Crater's central area",
  "DMC Upper Grotto": "Death Mountain Crater's upper grotto",
  "DMC Upper Local": "Death Mountain Crater's upper area",
  "DMT Storms Grotto": "the Song of Storms grotto on Death Mountain Trail",
  "Death Mountain": "Death Mountain Trail",
  "Death Mountain Summit": "Death Mountain's summit",
  "Deku Tree Lobby": "the Deku Tree's entrance room",
  "Deliver Rutos Letter Region": "Zora's Domain, by King Zora",
  "Desert Colossus": "the Desert Colossus",
  "Dodongos Cavern Before Boss": "Dodongo's Cavern, before the boss",
  "Dodongos Cavern Lobby": "Dodongo's Cavern's entrance room",
  "Fire Temple Near Boss": "the Fire Temple, near the boss door",
  "Forest Temple Central Area": "the Forest Temple's central room",
  "Forest Temple NE Outdoors": "the Forest Temple's east garden",
  "Forest Temple NW Outdoors": "the Forest Temple's west garden",
  "GF Storms Grotto": "the Song of Storms grotto at Gerudo's Fortress",
  "GV Upper Stream": "Gerudo Valley's upper stream",
  "Ganons Castle Deku Scrubs": "Ganon's Castle's Deku Scrub room",
  "Ganons Castle Spirit Trial Ending": "the end of Ganon's Castle's Spirit trial",
  "Ganons Castle Water Trial": "Ganon's Castle's Water trial",
  "Gerudo Training Ground Lobby": "the Gerudo Training Ground's entrance room",
  "Gerudo Valley": "Gerudo Valley",
  "Goron City": "Goron City",
  "Graveyard": "the Graveyard",
  "Graveyard Dampes Grave": "Dampé's grave",
  "Graveyard Fairy Grave": "the Graveyard's fairy grave",
  "Graveyard Shield Grave": "the Graveyard's shield grave",
  "Graveyard Warp Pad Region": "the Graveyard's warp pad",
  "HC Storms Grotto": "the Song of Storms grotto at Hyrule Castle",
  "HF Cow Grotto": "Hyrule Field's cow grotto",
  "HF Fairy Grotto": "Hyrule Field's fairy grotto",
  "HF Near Market Grotto": "Hyrule Field's grotto near the Market",
  "HF Open Grotto": "Hyrule Field's open grotto",
  "HF Southeast Grotto": "Hyrule Field's southeast grotto",
  "Haunted Wasteland": "the Haunted Wasteland",
  "Hyrule Castle Grounds": "Hyrule Castle's grounds",
  "Hyrule Field": "Hyrule Field",
  "Ice Cavern Map Room": "the Ice Cavern's map room",
  "Jabu Jabus Belly Main": "Jabu-Jabu's Belly's main room",
  "Jabu Jabus Belly Past Big Octo": "Jabu-Jabu's Belly, past Big Octo",
  "KF Kokiri Shop": "the Kokiri Shop",
  "KF Outside Deku Tree": "Kokiri Forest, outside the Deku Tree",
  "KF Storms Grotto": "the Song of Storms grotto in Kokiri Forest",
  "Kak Open Grotto": "Kakariko Village's open grotto",
  "Kakariko Village": "Kakariko Village",
  "Kokiri Forest": "Kokiri Forest",
  "LW Beyond Mido": "the Lost Woods, beyond Mido",
  "LW Near Shortcuts Grotto": "the Lost Woods' grotto near the shortcuts",
  "Lake Hylia": "Lake Hylia",
  "Lost Woods": "the Lost Woods",
  "Market Guard House": "the Market Guard House",
  "SFM Fairy Grotto": "the Sacred Forest Meadow's fairy grotto",
  "Sacred Forest Meadow": "the Sacred Forest Meadow",
  "Shadow Temple Beginning": "the Shadow Temple's first rooms",
  "ToT Entrance": "the Temple of Time's entrance",
  "Water Temple Before Boss": "the Water Temple, before the boss",
  "Water Temple Boss Key Chest Room": "the Water Temple's Boss Key chest room",
  "Water Temple River": "the Water Temple's river",
  "ZD Storms Grotto": "the Song of Storms grotto in Zora's Domain",
  "ZR Fairy Grotto": "Zora's River's fairy grotto",
  "ZR Open Grotto": "Zora's River's open grotto",
  "Zora River": "Zora's River",
  "Zoras Domain": "Zora's Domain",
  "Zoras Fountain": "Zora's Fountain",
  "GC Shop": "the Goron Shop",
  "KF Shop": "the Kokiri Shop",
  "Kak Bazaar": "the Kakariko Bazaar",
  "Kak Potion Shop": "the Kakariko Potion Shop",
  "Market Bazaar": "the Market Bazaar",
  "Market Bombchu Shop": "the Market Bombchu Shop",
  "Market Mask Shop": "the Happy Mask Shop",
  "Market Potion Shop": "the Market Potion Shop",
  "ZD Shop": "the Zora Shop",
  "Magic Bean seller": "the Magic Bean seller at Zora's River",
};

function supplySourcePlace(name) {
  return SUPPLY_PLACES[name] ?? null;
}

// One renderer for the app's Tracker and Checks tabs and the control-free OBS surface. All labels are text nodes.
(() => {
  const root = document.getElementById("tracker-root");
  if (!root) return;
  const standalone = document.body.dataset.tracker === "obs";
  const checksRoot = standalone ? null : document.getElementById("checks-root");
  const prefix = location.pathname.slice(0, location.pathname.lastIndexOf("/") + 1);
  const token = prefix.split("/")[2];
  const options = new URLSearchParams(location.hash.slice(1));
  // Compact (no item labels) is the default; labels=1 asks for labelled cells.
  const compact = standalone && options.get("labels") !== "1";
  const sections = new Set(standalone ? parseTrackerSections(location.hash) : TRACKER_SECTIONS);
  const dungeonNames = parseDungeonNames(location.hash);
  if (standalone && options.get("transparent") === "1") document.body.classList.add("tracker-transparent");
  let icons = options.get("icons") !== "0";
  // Labelled cells default to 4 columns (about 340 px); compact cells to 6 (about 285 px).
  const defaultColumns = compact ? 6 : 4;
  const requestedColumns = Number(options.get("columns") ?? defaultColumns);
  const columns = Number.isInteger(requestedColumns) && requestedColumns >= 1 && requestedColumns <= 8 ? requestedColumns : defaultColumns;
  if (standalone) {
    root.style.setProperty("--tracker-columns", columns);
    document.body.classList.toggle("tracker-no-labels", compact);
    document.body.dataset.dungeonNames = dungeonNames;
  }
  let lastRevision = "", pending = false;
  const node = (tag, cls = "", text) => {
    const el = document.createElement(tag);
    el.className = cls;
    if (text !== undefined) el.textContent = text;
    return el;
  };
  // The app's controls for its OBS link service (null on the OBS page itself).
  let obsLink = null;
  async function request(route, body) {
    const response = await fetch(prefix + "api/" + route, {
      method: body === undefined ? "GET" : "POST", credentials: "omit", cache: "no-store",
      keepalive: route === "tracker-preferences",
      // The OBS page holds only its read-only OBS token; the app sends its own per-run token.
      headers: {[standalone ? "X-Clawshot-OBS-Token" : "X-Clawshot-Token"]: token, ...(body === undefined ? {} : {"Content-Type": "application/json"})},
      ...(body === undefined ? {} : {body: JSON.stringify(body)}),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Tracker request failed");
    return data;
  }
  const heading = node("div", "heading");
  heading.append(node("h1", "", "Tracker"), node("p", "", "Saved inventory · keys by dungeon · no location spoilers"));
  const status = node("p", "tracker-status");
  status.setAttribute("role", "status");
  const warnings = node("div", "tracker-warnings");
  const content = node("div", "tracker-content");
  root.append(heading);
  let seedInput, saveInput, slotSelect, reveal, obsUrl, iconToggle, transparent, labelToggle, columnSelect, namesSelect;
  let ageSelect, showSelect, hideFinished, vanillaToggle, clearMarks, lastData = null;
  const sectionToggles = {};
  // Vanilla pick-ups remains browser-local; the four Checks choices belong to the app profile.
  function stored(key, allowed, fallback) {
    try {
      const value = window.localStorage.getItem(key);
      return allowed.includes(value) ? value : fallback;
    } catch { return fallback; }
  }
  function store(key, value, fallback) {
    try {
      if (value === fallback) window.localStorage.removeItem(key);
      else window.localStorage.setItem(key, value);
    } catch { /* storage unavailable: the choice lasts until the page closes */ }
  }
  const VANILLA_KEY = "clawshot.tracker.vanilla";
  const collapsed = new Set();
  const reopen = document.getElementById("tracker-reopen");
  const tracking = document.getElementById("tracking");
  const broadcast = document.getElementById("broadcast");
  const feedback = node("p", "tracker-status");
  let idleMessage = "";
  let restoredSlot = null, saving = Promise.resolve();
  function preferenceWarning(message) {
    for (const id of ["tracker-preference-warning", "checks-preference-warning"]) {
      const warning = document.getElementById(id);
      if (!warning) continue;
      warning.hidden = !message;
      warning.textContent = message || "";
    }
  }
  function savePreferences(body) {
    // Serialize rapid changes so a slower response can't put an earlier choice back.
    saving = saving.then(() => request("tracker-preferences", body))
      .then((data) => preferenceWarning(data.warning))
      .catch((error) => preferenceWarning(error.message));
  }
  function saveChecks() {
    savePreferences({checks: {
      age: ageSelect.value, show: showSelect.value, hide_finished: hideFinished.checked,
      collapsed: [...collapsed].sort(),
    }});
    redraw();
  }
  // Review is temporary. It opens matching areas without overwriting the player's folds or Show choice.
  let reviewing = false;
  const reviewFolds = new Set();
  const folds = () => reviewing ? reviewFolds : collapsed;
  function foldsChanged() {
    if (reviewing) redraw();
    else saveChecks();
  }
  function redraw() {
    lastRevision = "";
    if (lastData) render(lastData);
  }
  function checkbox(parent, text, checked, id) {
    const label = node("label");
    const input = node("input");
    input.type = "checkbox";
    input.checked = checked;
    if (id) input.id = id;
    label.append(input, document.createTextNode(" " + text));
    parent.append(label);
    return input;
  }
  function select(parent, text, id, choices, value) {
    const label = node("label", "", text + " ");
    const input = node("select");
    input.id = id;
    for (const [choice, caption] of choices) input.append(new Option(caption, choice));
    input.value = value;
    label.append(input);
    parent.append(label);
    return input;
  }
  if (!standalone) {
    const controls = node("form", "tracker-controls");
    function pathRow(label, placeholder, kind) {
      const row = node("div", "tracker-path");
      const input = node("input");
      input.placeholder = placeholder;
      input.autocomplete = "off";
      input.spellcheck = false;
      input.id = "tracker-" + kind;
      const caption = node("label", "", label);
      caption.htmlFor = input.id;
      const browse = node("button", "", "Browse…");
      browse.type = "button";
      browse.disabled = true;
      browse.dataset.trackerBrowse = kind;
      browse.addEventListener("click", async () => {
        try {
          const data = await request("tracker-browse", {kind});
          if (data.path) input.value = data.path;
        } catch (error) { feedback.textContent = error.message; }
      });
      row.append(caption, input, browse);
      controls.append(row);
      return input;
    }
    seedInput = pathRow("Seed output", "Paste the seed’s output folder or choose Browse", "seed");
    saveInput = pathRow("Save folder", "Empty = this seed’s own Play saves", "save");
    const actions = node("div", "tracker-actions");
    const apply = node("button", "primary", "Track seed");
    apply.type = "submit";
    seedInput.required = true;
    slotSelect = node("select");
    slotSelect.id = "tracker-slot";
    slotSelect.append(new Option("Newest saved slot", ""));
    slotSelect.addEventListener("change", () => configure(activeSource));
    const slotLabel = node("label", "", "Slot ");
    slotLabel.append(slotSelect);
    actions.append(apply);
    heading.append(slotLabel);
    controls.append(actions);
    const flags = node("div", "tracker-options");
    reveal = checkbox(flags, "Show locations and entrances (spoilers)", false);
    reveal.addEventListener("change", async () => {
      if (reveal.checked && !window.confirm("Reveal every seed location, its item and entrance connections? This spoils unvisited checks and routes. OBS remains spoiler-free.")) {
        reveal.checked = false;
        return;
      }
      await configure();
    });
    iconToggle = checkbox(flags, "Local item icons", true);
    iconToggle.addEventListener("change", () => { icons = iconToggle.checked; lastRevision = ""; updateObs(); refresh(); });
    feedback.setAttribute("role", "status");
    controls.append(feedback, flags);
    const obsFlags = node("div", "tracker-options tracker-obs-options");
    transparent = checkbox(obsFlags, "Transparent OBS background", false);
    transparent.addEventListener("change", updateObs);
    labelToggle = checkbox(obsFlags, "OBS item labels", false, "tracker-obs-labels");
    labelToggle.addEventListener("change", updateObs);
    columnSelect = select(obsFlags, "OBS columns", "tracker-obs-columns",
      [["", "Auto"], ...Array.from({length: 8}, (_, index) => [String(index + 1), String(index + 1)])], "");
    columnSelect.parentElement.title = "Auto: 4 with item labels, 6 without";
    columnSelect.addEventListener("change", updateObs);
    namesSelect = select(obsFlags, "OBS dungeon names", "tracker-obs-names",
      [["short", "Short"], ["full", "Full"], ["none", "Hidden"]], "short");
    namesSelect.addEventListener("change", updateObs);
    const sectionRow = node("div", "tracker-options tracker-obs-sections");
    sectionRow.append(document.createTextNode("OBS shows"));
    for (const [name, caption] of [["dungeons", "Dungeon keys"], ["collection", "Collection"], ["items", "Items"],
      ["songs", "Songs"], ["rewards", "Stones & medallions"], ["areas", "Checks by area"]]) {
      const input = checkbox(sectionRow, caption, DEFAULT_SECTIONS.includes(name), "tracker-obs-sections-" + name);
      sectionToggles[name] = input;
      input.addEventListener("change", () => {
        // No selection means the defaults, matching the empty/unknown fragment fallback.
        if (!Object.values(sectionToggles).some((toggle) => toggle.checked))
          for (const [other, toggle] of Object.entries(sectionToggles)) toggle.checked = DEFAULT_SECTIONS.includes(other);
        updateObs();
      });
    }
    const copyStatus = node("p", "tracker-status");
    copyStatus.setAttribute("role", "status");
    broadcast.append(obsFlags, sectionRow);
    const obs = node("div", "tracker-obs-link");
    const obsLabel = node("label");
    obsUrl = node("input");
    obsUrl.id = "tracker-obs-url";
    obsUrl.readOnly = true;
    obsLabel.htmlFor = obsUrl.id;
    const copy = node("button", "", "Copy URL");
    copy.type = "button";
    copy.id = "tracker-obs-copy";
    copy.addEventListener("click", async () => {
      try { await navigator.clipboard.writeText(obsUrl.value); copyStatus.textContent = "OBS URL copied"; }
      catch { obsUrl.focus(); obsUrl.select(); copyStatus.textContent = "Press Ctrl+C or Command+C to copy"; }
    });
    obs.append(obsLabel, obsUrl, copy);
    broadcast.append(obs, copyStatus);
    obsLink = obsControls(broadcast, [obsFlags, sectionRow, obs], obsLabel, copy, copyStatus);
    controls.addEventListener("submit", (event) => { event.preventDefault(); configure(); });
    tracking.append(controls);
    obsLink.load();
  }
  root.append(status, warnings, content);
  // The Checks tab: its own heading, the in-logic and list controls beside the list, a legend, then the areas.
  const checksHeading = node("div", "heading");
  const checksStatus = node("p", "tracker-checks-status");
  const checksNotes = node("div", "tracker-checks-notes");
  const markNotice = node("div", "tracker-mark-notice");
  const markCount = node("span", "tracker-mark-count");
  const skipCount = node("span", "tracker-skip-count");
  const reviewMarks = node("button");
  markNotice.hidden = true;
  const checksList = node("div", "tracker-areas");
  const entranceList = node("section", "tracker-entrances");
  entranceList.hidden = true;
  let legend = null, lastAreas = [];
  if (checksRoot) {
    checksHeading.append(node("h1", "", "Checks"), node("p"));
    const bar = node("div", "tracker-options tracker-logic-controls");
    ageSelect = select(bar, "In logic for", "tracker-age",
      [["either", "Either age"], ["save", "Follow save"], ["child", "Child"], ["adult", "Adult"]], "either");
    ageSelect.addEventListener("change", saveChecks);
    showSelect = select(bar, "Show", "tracker-show",
      [["all", "All checks"], ["open", "Open checks"], ["logic", "Open and in logic"]], "all");
    showSelect.addEventListener("change", saveChecks);
    hideFinished = checkbox(bar, "Hide finished areas", false, "tracker-hide-finished");
    hideFinished.parentElement.title = "Areas whose every check is collected, marked done or skipped";
    hideFinished.addEventListener("change", saveChecks);
    vanillaToggle = checkbox(bar, "Vanilla pick-ups", stored(VANILLA_KEY, ["shown", "hidden"], "shown") === "shown", "tracker-vanilla");
    vanillaToggle.parentElement.title = "Checks this seed does not shuffle that still hold an item the logic needs, such as Ruto's Letter";
    vanillaToggle.addEventListener("change", () => { store(VANILLA_KEY, vanillaToggle.checked ? "shown" : "hidden", "shown"); redraw(); });
    const tools = node("div", "tracker-options tracker-check-tools");
    for (const [text, fold] of [["Collapse all", true], ["Expand all", false]]) {
      const button = node("button", "tracker-fold", text);
      button.type = "button";
      button.id = fold ? "tracker-collapse-all" : "tracker-expand-all";
      button.addEventListener("click", () => {
        for (const area of lastAreas) fold ? folds().add(area) : folds().delete(area);
        foldsChanged();
      });
      tools.append(button);
    }
    clearMarks = node("button", "", "Clear my marks");
    clearMarks.type = "button";
    clearMarks.id = "tracker-clear-marks";
    clearMarks.title = "Remove every check you marked done or skipped for this seed and save folder";
    clearMarks.addEventListener("click", async () => {
      if (!window.confirm("Remove every check you marked done or skipped for this seed and save folder? Your save is not changed.")) return;
      try { render(await request("tracker-clear-marks", {confirmed: true})); }
      catch (error) { checksStatus.textContent = error.message; }
    });
    tools.append(clearMarks);
    legend = node("div", "tracker-legend");
    legend.setAttribute("aria-label", "What the marks mean");
    reviewMarks.type = "button";
    reviewMarks.id = "tracker-review-marks";
    reviewMarks.addEventListener("click", () => {
      reviewing = !reviewing;
      reviewFolds.clear();
      selected = null;
      redraw();
    });
    markCount.setAttribute("role", "status");
    markNotice.append(markCount, skipCount, reviewMarks);
    const warning = node("p", "help");
    warning.id = "checks-preference-warning";
    warning.hidden = true;
    warning.setAttribute("role", "status");
    checksRoot.append(checksHeading, bar, warning, tools, legend, checksStatus, markNotice, checksNotes, entranceList, checksList);
  }
  // The OBS appearance, in the fragment's field order. The OBS link service remembers it for the next start.
  function obsLayout() {
    return {
      transparent: transparent.checked, icons, labels: labelToggle.checked, columns: columnSelect.value,
      names: namesSelect.value, sections: TRACKER_SECTIONS.filter((name) => sectionToggles[name].checked),
    };
  }
  // The OBS URL: the address the OBS link service serves (never this app's own) plus this appearance.
  function updateObs() {
    const layout = obsLayout();
    const fragment = new URLSearchParams({
      transparent: layout.transparent ? "1" : "0", icons: layout.icons ? "1" : "0",
      labels: layout.labels ? "1" : "0", columns: layout.columns, names: layout.names, sections: layout.sections.join(","),
    });
    if (!layout.columns) fragment.delete("columns");  // Auto: 4 labelled, 6 compact
    obsUrl.value = obsLink.url ? obsLink.url + "#" + fragment : "";
    obsLink.changed(layout);
  }
  // The app's controls for the OBS link service (GET obs, POST obs-*); every new word is the service's own.
  // ``appearance`` (the OBS option rows and the URL row) shows only while this app runs that service.
  function obsControls(controls, appearance, label, copy, copyStatus) {
    let service = null, saved = "", layoutWanted = null, busy = false, queue = Promise.resolve();
    const control = (tag, id, cls = "") => {
      const el = node(tag, cls);
      el.id = id;
      if (tag === "button") el.type = "button";  // none of these submits Track seed
      return el;
    };
    const box = node("div", "tracker-obs-service");
    const message = control("p", "tracker-obs-message", "help");
    message.setAttribute("role", "status");
    const stable = node("div");
    const stability = control("p", "tracker-obs-stability", "help"), restart = control("p", "tracker-obs-restart", "help");
    stable.append(stability, restart);
    const privacy = control("p", "tracker-obs-privacy", "help");
    const portRow = node("div", "tracker-options tracker-obs-port-row");
    const portLabel = node("label");
    const port = control("input", "tracker-obs-port");
    port.inputMode = "numeric";
    port.autocomplete = "off";
    port.spellcheck = false;
    port.size = 6;
    portLabel.htmlFor = port.id;
    const apply = control("button", "tracker-obs-apply");
    portRow.append(portLabel, port, apply);
    const portHelp = control("p", "tracker-obs-port-help", "help");
    port.setAttribute("aria-describedby", portHelp.id);
    const actions = node("div", "tracker-options tracker-obs-actions");
    const retry = control("button", "tracker-obs-retry"), temporary = control("button", "tracker-obs-temporary");
    const reset = control("button", "tracker-obs-reset");
    reset.setAttribute("aria-haspopup", "dialog");
    actions.append(retry, temporary, reset);
    box.append(message, stable, privacy, portRow, portHelp, actions);
    controls.append(box);
    // Reset asks in its own modal dialog, outside the Track seed form, never in the browser's OK/Cancel box.
    const dialog = control("dialog", "tracker-obs-reset-dialog");
    const title = control("h2", "tracker-obs-reset-title"), question = control("p", "tracker-obs-reset-text");
    dialog.setAttribute("aria-labelledby", title.id);
    dialog.setAttribute("aria-describedby", question.id);
    const dialogHeading = node("div", "dialog-heading");
    dialogHeading.append(title);
    const choices = node("div", "result-actions");
    const confirmReset = control("button", "tracker-obs-reset-confirm", "primary");
    const cancelReset = control("button", "tracker-obs-reset-cancel");
    choices.append(confirmReset, cancelReset);
    dialog.append(dialogHeading, question, choices);
    document.body.append(dialog);
    const wording = [
      [label, "url_label"], [stability, "stability_help"], [restart, "restart_help"], [privacy, "privacy_help"],
      [portLabel, "port_label"], [portHelp, "port_help"], [apply, "apply_port"], [retry, "retry"],
      [temporary, "temporary_action"], [reset, "reset_action"], [title, "reset_title"],
      [question, "reset_confirmation"], [confirmReset, "reset_confirm"], [cancelReset, "cancel"],
    ];
    for (const el of [...appearance, box]) el.hidden = true;
    copy.disabled = true;
    // One request at a time, so answers arrive in the order asked.
    function send(route, body) {
      const answer = queue.then(() => request(route, typeof body === "function" ? body() : body));
      queue = answer.catch(() => {});
      return answer;
    }
    function say(text) {
      if (message.textContent !== text) message.textContent = text;
    }
    function applyLayout(layout) {
      transparent.checked = layout.transparent;
      labelToggle.checked = layout.labels;
      columnSelect.value = layout.columns;
      namesSelect.value = layout.names;
      for (const [name, toggle] of Object.entries(sectionToggles)) toggle.checked = layout.sections.includes(name);
      if (icons !== layout.icons) {
        iconToggle.checked = icons = layout.icons;  // one control: the app tab's icons follow the remembered choice
        redraw();
      }
      saved = JSON.stringify(obsLayout());
    }
    // The service's state. Only the first answer, and the one that hands this window the stable link (Retry after
    // the managing window closed), bring the saved port and appearance, so no answer takes back a newer choice.
    function display(snapshot, loaded = false) {
      const gained = snapshot?.enabled === true && snapshot.owner && service?.owner === false && layoutWanted === null;
      service = snapshot?.enabled === true ? snapshot : null;
      for (const el of [...appearance, box]) el.hidden = !service;
      if (service && loaded) for (const [el, key] of wording) el.textContent = service.words[key];
      if (service && (loaded || gained)) {
        port.value = String(service.port);
        applyLayout(service.layout);
      }
      if (service) {
        const stableLink = service.serving && !service.temporary;
        stable.hidden = !stableLink;  // the temporary status replaces it during a fallback
        privacy.hidden = !service.serving;
        retry.hidden = stableLink;
        temporary.hidden = service.serving;
        port.disabled = !service.can_reset;  // a damaged file's owner chooses the port its reset uses
        apply.disabled = !service.can_apply;
        reset.disabled = !service.can_reset;
        say(service.message);
      }
      copy.disabled = !obsLink.url;
      updateObs();
    }
    function changed(layout) {
      const value = JSON.stringify(layout);
      if (!service || value === saved) return;
      saved = value;
      const queued = layoutWanted !== null;
      layoutWanted = layout;
      if (queued) return;  // the save still waiting sends this newest choice instead
      send("obs-layout", () => {
        const body = {layout: layoutWanted};
        layoutWanted = null;
        return body;
      }).then((snapshot) => { if (layoutWanted === null) display(snapshot); },
        (error) => { if (layoutWanted === null) say(error.message); });
    }
    async function act(route, body, opener) {
      if (busy) return;
      busy = true;
      try { display(await send(route, body)); }
      catch (error) { say(error.message); }
      finally { busy = false; }
      // A finished action may hide its own button (a temporary link in use): focus moves to the link instead.
      if (opener.hidden || opener.disabled) (copy.disabled ? obsUrl : copy).focus();
    }
    function chosenPort() {
      const value = port.value.trim(), number = /^\d{1,5}$/.test(value) ? Number(value) : 0;
      if (number >= 1024 && number <= 65535) return number;
      say(service.words.invalid_port);
      port.focus();
      return null;
    }
    function applyPort() {
      const chosen = chosenPort();
      if (chosen !== null) act("obs-port", {port: chosen}, apply);
    }
    port.addEventListener("keydown", (event) => {
      if (event.key !== "Enter" || event.isComposing) return;
      event.preventDefault();  // Enter applies the port; it never submits Track seed
      if (!apply.disabled) applyPort();
    });
    apply.addEventListener("click", applyPort);
    retry.addEventListener("click", () => act("obs-retry", {}, retry));
    temporary.addEventListener("click", () => act("obs-temporary", {}, temporary));
    reset.addEventListener("click", () => {
      if (busy || dialog.open || chosenPort() === null) return;
      dialog.showModal();
      cancelReset.focus();
    });
    cancelReset.addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => reset.focus());  // Cancel, Esc or Reset link
    confirmReset.addEventListener("click", () => {
      const chosen = chosenPort();
      dialog.close();
      if (chosen !== null) act("obs-reset", {confirmed: true, port: chosen}, reset);
    });
    return {
      load: () => send("obs").then((snapshot) => display(snapshot, true), (error) => { copyStatus.textContent = error.message; }),
      changed,
      get url() { return service?.serving ? service.url : ""; },
    };
  }
  let followRevision = 0, activeSource = null;
  function useSource(source) {
    activeSource = source;
    seedInput.value = source.seed;
    saveInput.value = source.save_folder || "";
    restoredSlot = source.slot;
  }
  if (!standalone) window.addEventListener("clawshot-follow", ({detail}) => {
    ++followRevision;
    useSource(detail.selection);
    slotSelect.value = "";
    slotSelect.dataset.slots = "";
    reveal.checked = false;
    selected = null;
    lastRevision = "";
    preferenceWarning(detail.snapshot.preferences_warning);
    render(detail.snapshot);
    feedback.textContent = status.textContent;
  });
  async function configure(source = null) {
    if (pending) return;
    pending = true;
    try {
      const paths = source || {
        seed: seedInput.value.trim() || null,
        save_folder: saveInput.value.trim() || null,
      };
      const data = await request("tracker-configure", {
        ...paths,
        slot: slotSelect.value || null,
        show_locations: reveal.checked,
        confirmed: reveal.checked,
      });
      if (data.state) activeSource = paths;
      restoredSlot = null;
      preferenceWarning(data.preferences_warning);
      lastRevision = "";
      render(data);
      feedback.textContent = status.textContent;
    } catch (error) {
      feedback.textContent = status.textContent = error.message;
    }
    finally { pending = false; }
  }
  const show = (value) => value === null || value === undefined ? "?" : String(value);
  const yes = (value) => value === null || value === undefined ? "?" : value ? "Yes" : "No";
  function section(title, parent = content) {
    const section = node("section", "tracker-group");
    section.append(node("h2", "section-title", title));
    parent.append(section);
    return section;
  }
  function localIcon(el, actor) {
    if (!icons || !actor) return;
    const image = node("img", "tracker-icon");
    image.alt = "";
    image.width = 40;
    image.height = 40;
    image.loading = "lazy";
    image.addEventListener("load", () => el.classList.add("tracker-has-icon"), {once: true});
    image.addEventListener("error", () => {
      el.classList.remove("tracker-has-icon");
      image.remove();
    }, {once: true});
    image.src = prefix + "tracker-icons/" + encodeURIComponent(actor) + ".png";
    el.append(image);
  }
  function badge(el, text, kind, description) {
    const value = node("span", "tracker-badge tracker-badge-" + kind, text);
    value.title = description;
    el.append(value);
  }
  // Flat CSS quest chips, not bundled game art. Full names remain on the cell's title/ARIA label.
  const questChips = {
    zeldas_lullaby: "ZL", eponas_song: "Ep", sarias_song: "Sa", suns_song: "Su",
    song_of_time: "SoT", song_of_storms: "SoS", minuet: "Min", bolero: "Bol",
    serenade: "Ser", requiem: "Req", nocturne: "Noc", prelude: "Pre", scarecrows_song: "Scr",
    kokiri_emerald: "Kok", goron_ruby: "Gor", zora_sapphire: "Zor",
  };
  // Short OBS dungeon names, by the save's DungeonInfo struct (state.dungeons[].id).
  const shortDungeons = {
    InsideTheDekuTree: "Deku", DodongoCavern: "Dodongo", InsideJabuJabuBelly: "Jabu", ForestTemple: "Forest",
    FireTemple: "Fire", WaterTemple: "Water", ShadowTemple: "Shadow", SpiritTemple: "Spirit", BottomOfTheWell: "Well",
    IceCavern: "Ice", GerudoTrainingGround: "GTG", InsideGanonCastle: "Ganon", GerudoFortress: "Fortress",
  };
  // Before any save is read every holding is unknown; OBS then draws a new game's empty inventory, not "?" tiles.
  function cells(title, entries, noSave) {
    if (!entries?.length) return;
    const group = section(title), grid = node("div", "tracker-cells");
    for (const cell of entries) {
      const held = noSave && cell.held == null ? false : cell.held;
      const el = node("div", "tracker-cell" + (held === false ? " tracker-missing" : "") + (held == null ? " tracker-unknown" : ""));
      const label = cell.label || cell.name || cell.id;
      const medallion = cell.group === "rewards" && cell.id.endsWith("_medallion");
      if (compact && (questChips[cell.id] || medallion)) {
        el.classList.add("tracker-quest-cell");
        el.setAttribute("role", "img");
        const chip = node("span", "tracker-quest-chip", questChips[cell.id] || "");
        if (medallion) {
          chip.classList.add("tracker-medallion");
          chip.dataset.medallion = cell.id;
        }
        el.append(chip);
      } else {
        localIcon(el, cell.icon);
        el.append(node("span", "tracker-cell-label", label));
      }
      // Without a save, counts and tiers are unread too. The tile's look says held or not; a caption appears only
      // for a tier or a count (Tier 2, 30, 2 bottles), and the full description stays in the tooltip.
      let detail = noSave ? "No save yet" : held == null ? "Unknown" : held ? "Held" : "Not held";
      let caption = "";
      if (!noSave && cell.basis === "slots") detail = caption = cell.count == null ? "Count unknown" : cell.count + " bottle" + (cell.count === 1 ? "" : "s");
      else if (!noSave) {
        if (cell.max_tier > 1 && cell.tier != null && cell.tier > 0) detail = caption = "Tier " + cell.tier;
        if (cell.count != null) {
          detail += " · " + cell.count;
          caption = caption ? caption + " · " + cell.count : String(cell.count);
        }
      }
      if (caption && held !== false) el.append(node("small", "", caption));
      if (cell.contents?.length) el.append(node("small", "", cell.contents.map((bottle) => bottle.content || "?").join(", ")));
      el.title = label + " · " + detail + (cell.contents?.length ? " · " + cell.contents.map((bottle) => bottle.content || "?").join(", ") : "");
      el.setAttribute("aria-label", el.title);
      // A missing item's greyed icon says enough: tier and count badges only on what is held (or unknown).
      if (standalone && held !== false) {
        if (cell.max_tier > 1 && cell.basis !== "slots") badge(el, show(cell.tier), "tier", "Tier " + show(cell.tier));
        if (cell.count != null || cell.basis === "slots") badge(el, show(cell.count), "count", detail);
        if (held == null && cell.max_tier <= 1) badge(el, "?", "count", "Unknown holding");
      }
      grid.append(el);
    }
    group.append(grid);
  }
  // Which dungeon items a dungeon has in this seed: small keys only where the seed holds some (or the save has any).
  function dungeonKinds(dungeon) {
    const keys = dungeon.small_keys || {};
    return {
      small_key: (keys.total ?? 0) > 0 || (keys.held ?? 0) > 0 || (keys.found ?? 0) > 0,
      boss_key: dungeon.has_boss_key !== false, map: dungeon.has_map !== false, compass: dungeon.has_compass !== false,
    };
  }
  function dungeonRows(group, state, noSave) {
    const list = node("div", "tracker-dungeon-rows");
    for (const dungeon of state.dungeons || []) {
      const row = node("div", "tracker-dungeon-row"), keys = dungeon.small_keys || {}, has = dungeonKinds(dungeon);
      const name = node("strong", "tracker-dungeon-name", dungeonNames === "short" ? shortDungeons[dungeon.id] || dungeon.name : dungeon.name);
      name.title = dungeon.name;
      if (dungeonNames !== "none") row.append(name);
      for (const [kind, label, value] of [
        ["small_key", "Small keys", keys.held == null ? null : keys.held > 0],
        ["boss_key", "Boss key", dungeon.boss_key],
        ["map", "Map", dungeon.map],
        ["compass", "Compass", dungeon.compass],
      ]) {
        if (!has[kind]) {
          // Not in this dungeon: an empty slot keeps the columns aligned.
          row.append(node("span", "tracker-dungeon-none"));
          continue;
        }
        const held = noSave && value == null ? false : value;
        const cell = node("div", "tracker-cell tracker-dungeon-item" + (held === false ? " tracker-missing" : "") + (held == null ? " tracker-unknown" : ""));
        localIcon(cell, state.dungeon_icons?.[kind]);
        const detail = noSave ? "no save yet" + (kind === "small_key" ? " · " + show(keys.total) + " in this seed" : "") :
          kind === "small_key" ? show(keys.held) + " held · " + show(keys.found) + " / " + show(keys.total) + " found / total" : held == null ? "Unknown" : held ? "Held" : "Not held";
        cell.title = dungeon.name + " · " + label + " · " + detail;
        cell.setAttribute("aria-label", cell.title);
        cell.append(node("span", "tracker-cell-label", label));
        if (kind === "small_key") {
          if (!noSave && keys.held !== 0) badge(cell, show(keys.held), "count", "Keys held");
          cell.append(node("small", "tracker-key-total", (noSave ? "0" : show(keys.found)) + "/" + show(keys.total)));
        } else {
          cell.append(node("small", "tracker-dungeon-flag", noSave ? "" : yes(held)));
          if (held == null) badge(cell, "?", "count", "Unknown holding");
        }
        row.append(cell);
      }
      list.append(row);
    }
    group.append(list);
  }
  // The in-logic view of the Checks tab: which age key to read, and the one-line notes above the areas.
  function logicView(state, noSave) {
    const logic = state.logic || {};
    if (standalone || !checksRoot) return {key: null, notes: [], unknown: []};
    const available = logic.available === true && !noSave;
    ageSelect.disabled = vanillaToggle.disabled = !available;
    for (const option of showSelect.options) if (option.value === "logic") option.disabled = !available;
    if (!state.logic || noSave) return {key: null, notes: [], unknown: []};
    if (!available) return {key: null, notes: ["In logic unavailable: " + (logic.reason || "unknown reason")], unknown: []};
    const notes = [];
    let key = ageSelect.value;
    if (key === "save") {
      key = logic.save_age || "either";
      if (!logic.save_age) notes.push("Follow save: the save's age could not be read, so either age is shown.");
    }
    // No silver-rupee derivation for this seed (its settings can shuffle them): the backend's reason joins the notes.
    if (logic.silver_rupees_reason) notes.push(logic.silver_rupees_reason);
    const labels = Object.fromEntries([...(state.items || []), ...(state.songs || []), ...(state.rewards || [])].map((cell) => [cell.id, cell.label]));
    const unknown = (logic.unknown_items || []).map((id) => labels[id] || id);
    // The full list of unread items goes to the side panel's In logic row, not above the list.
    return {key, notes, unknown};
  }
  // A check's state in the Checks tab: ``markable`` offers Mark done (D9), ``skippable`` offers Skip. In logic means
  // reachable with what the save holds now or once supplies are fetched. For the age view, an amber diamond tells
  // which: hollow when the route needs supplies the save does not hold (a source the logic assumes, or too few Deku
  // Sticks, Deku Nuts, Magic Beans or rupees), otherwise filled when it uses consumables the save holds enough of.
  // Finished checks have neither, so a stale flag never shows.
  const markable = (check) => check.markable === true;
  const unconfirmed = (check) => check.marked === true && check.collected === false;
  const UNCONFIRMED = "Marked by you. Your save does not confirm it.";
  const reviewable = (check, key) => key && check.would_be_in_logic?.[key] === true;
  // Count the listed checks before applying Show, Hide finished or any folds. Nothing here changes open totals.
  function updateMarkSummary(state, key) {
    let marked = 0, skipped = 0;
    const count = (areas) => {
      for (const area of areas || []) for (const check of area.checks || []) {
        if (!reviewable(check, key)) continue;
        if (check.marked) marked++;
        else if (check.skipped) skipped++;
      }
    };
    if (key) {
      count(state.areas);
      if (vanillaToggle.checked) count(state.vanilla_areas);
    }
    markNotice.hidden = !marked && !skipped;
    if (markNotice.hidden) reviewing = false;
    markCount.hidden = !marked;
    markCount.textContent = marked ? marked + (marked === 1 ? " check" : " checks") +
      " you marked would be in logic and " + (marked === 1 ? "is" : "are") + " not confirmed by your save." : "";
    skipCount.hidden = !skipped;
    skipCount.textContent = skipped ? skipped + " skipped " + (skipped === 1 ? "check" : "checks") + " would be in logic." : "";
    const targets = marked && skipped ? "marks and skips" : marked ? "marks" : "skips";
    reviewMarks.textContent = reviewing ? "Back to checks" : "Review " + targets;
    reviewMarks.setAttribute("aria-pressed", String(reviewing));
  }
  function checkState(check, key, noSave) {
    const pending = unconfirmed(check);
    const done = check.empty ? "empty" : check.collected === true ? "collected" : check.skipped ? "skipped" : check.marked ? "marked" : null;
    const open = !done;
    const inLogic = key && open && check.in_logic ? check.in_logic[key] ?? null : null;
    const manual = open && markable(check);
    let action = null;
    if (!noSave) {
      if (done === "marked") action = "unmark";
      else if (done === "skipped") action = "unskip";
      else if (manual) action = "mark";
      else if (open && check.skippable) action = "skip";
    }
    const conditional = check.after_steps?.[key]?.some((step) => step.condition && check.reachable_now?.[step.for]);
    const short = inLogic === true && !conditional && check.restock?.[key] === true;
    const needs = short ? check.restock_requirements?.[key] || [] : [];
    const sources = inLogic === true && !conditional ? check.assumed_sources?.[key] || [] : [];
    const onHand = inLogic === true && !short && !sources.length ? check.supplies_on_hand?.[key] || [] : [];
    const diamond = short || sources.length ? "needs-supplies" : onHand.length ? "on-hand" : null;
    const adjustments = inLogic === true ? check.tracker_adjustments?.[key] || [] : [];
    return {done, open, pending, inLogic, manual, action, needs, sources, onHand, diamond, adjustments};
  }
  const STATE_WORDS = {collected: "Collected (your save)", marked: "Marked done by you", skipped: "Skipped by you", empty: "Empty vanilla bonus"};
  // Kareem approved this single hollow/filled amber diamond family and these player-facing names.
  const DIAMOND_WORDS = {"needs-supplies": "Needs supplies", "on-hand": "Supplies on hand"};
  const needCount = (count) => count + (count === 1 ? " needs" : " need") + " supplies";
  function stateWords(state, noSave) {
    if (state.pending) return UNCONFIRMED;
    if (state.done) return STATE_WORDS[state.done];
    if (noSave) return "Not read yet: no save";
    const logic = state.inLogic === true ? ", in logic" : state.inLogic === false ? ", out of logic" : "";
    const diamond = state.diamond ? "; " + DIAMOND_WORDS[state.diamond].toLowerCase() : "";
    return "Open" + logic + diamond + (state.manual ? "; your save can't show it" : "");
  }
  const ACTION_WORDS = {
    mark: "Click when you have it: marks it done",
    unmark: "Click to undo your mark",
    skip: "Click to skip it: it leaves the open checks",
    unskip: "Click to undo the skip",
  };
  // Marker shapes for the legend and the rows (CSS only, no fonts or art). The ring says in or out of logic; one amber
  // diamond family, hollow or filled, says whether that route needs supplies or uses ones the save holds.
  const LEGEND = [
    ["collected", "Collected", "Your save shows it collected"],
    ["empty", "Empty bonus", "The owned child Bracelet leaves Darunia's vanilla bonus empty; inferred, not permanently marked"],
    ["marked", "Marked", "Marked done by you"],
    ["skipped", "Skipped", "Skipped by you"],
    ["in-logic", "In logic", "Open, and in logic with what your save holds, or once you fetch the supplies a hollow diamond names"],
    ["out-of-logic", "Out of logic", "Open, and out of logic with what your save holds, even after fetching supplies"],
    ["needs-supplies", DIAMOND_WORDS["needs-supplies"], "In logic only after you fetch supplies your save doesn't hold now: a drop, catch or purchase the logic assumes, or more Deku Sticks, Deku Nuts, Magic Beans or rupees"],
    ["on-hand", DIAMOND_WORDS["on-hand"], "In logic using consumables your save holds enough of now; using them up closes this route until you restock"],
    ["manual", "Mark by hand", "Your save can't show this check: click it when you have it"],
  ];
  function marker(kind) {
    const el = node("span", "tracker-state tracker-state-" + kind + (DIAMOND_WORDS[kind] ? " tracker-diamond" : ""));
    el.setAttribute("aria-hidden", "true");
    return el;
  }
  // One line: a marker and a word each (the longer meaning on hover). Without a save it steps aside.
  function drawLegend(skippable, noSave, empty) {
    legend.replaceChildren();
    legend.hidden = noSave;
    for (const [kind, text, meaning] of LEGEND) {
      if (kind === "skipped" && !skippable) continue;
      if (kind === "empty" && !empty) continue;
      const item = node("span", "tracker-legend-item");
      item.title = meaning;
      item.append(marker(kind), document.createTextNode(text));
      legend.append(item);
    }
  }
  // Row names drop their area's prefix under the area heading ("Lake Hylia: ", "LH ", "LH GS " becomes
  // "Skulltula: "); the side panel keeps the full name. Codes are OoT Randomizer's location-name prefixes.
  const AREA_CODES = {
    "Kokiri Forest": ["KF"], "Lost Woods": ["LW"], "Sacred Forest Meadow": ["SFM"], "Hyrule Field": ["HF"],
    "Lon Lon Ranch": ["LLR"], "Market": ["MK"], "Temple of Time": ["ToT"], "Hyrule Castle": ["HC"],
    "Land outside Ganon's Castle": ["OGC"], "Kakariko Village": ["Kakariko", "Kak"], "Graveyard": ["GY"],
    "Death Mountain Trail": ["DMT"], "Death Mountain Crater": ["DMC"], "Goron City": ["GC"], "Zora's River": ["ZR"],
    "Zora's Domain": ["ZD"], "Zora's Fountain": ["ZF"], "Lake Hylia": ["LH"], "Gerudo Valley": ["GV"],
    "Gerudo's Fortress": ["GF"], "Inside Gerudo's Fortress": ["Gerudo Fortress", "Gerudo's Fortress"],
    "Haunted Wasteland": ["Wasteland"], "Desert Colossus": ["Colossus"],
  };
  const loosely = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/'/g, "'?").replace(/[- ]/g, "[- ]");
  function shortLabel(label, area) {
    const prefixes = [area, ...(AREA_CODES[area] || [])].map(loosely).join("|");
    let rest = label.replace(new RegExp("^(?:" + prefixes + ")(?::\\s*|\\s+)", "i"), "");
    if (rest === label || !rest) return label;
    rest = rest.replace(/^GS(?:\s+|$)/, (gap) => gap.trim() === gap ? "Skulltula" : "Skulltula: ");
    return rest[0].toUpperCase() + rest.slice(1);
  }
  // The side panel: the pointed-at or focused check's own directions and state (app only).
  const panel = checksRoot ? {
    screen: document.getElementById("checks"),
    title: document.getElementById("description-title"),
    text: document.getElementById("description-text"),
    note: document.getElementById("description-note"),
    details: document.getElementById("check-details"),
    toggle: document.getElementById("read-more"),
  } : null;
  let selected = null;  // the selected check's id
  let rows = new Map();  // check id -> {check, state, area}
  let view = {key: null, notes: [], unknown: []}, noSaveNow = false, logicReason = null, skipOffered = false;
  const checksShown = () => panel && panel.screen && !panel.screen.hidden && panel.title && panel.details;
  const KIND_WORDS = {
    chest: "Chest", token: "Gold Skulltula", boss_heart: "Boss heart", freestanding: "Freestanding item",
    scrub: "Deku Scrub", gift: "Gift", shop: "Shop item", other: "Other",
  };
  function howWords(check) {
    if (check.empty) return "Darunia's vanilla bonus gives nothing while you own the child's Bracelet. Inferred from current stock; not a permanent mark.";
    if (unconfirmed(check)) return "This record hasn't been verified in play. If you did the check, keep your mark.";
    if (check.vanilla) return "Not shuffled in this seed: it keeps its usual item. Read from your inventory, as the logic counts it.";
    if (markable(check) && check.collected == null) return "Your save can't show this check" + (check.reason ? " (" + check.reason + ")" : "") + ". Click it when you have it.";
    if (markable(check)) return "Your save reads it through a flag not yet confirmed in play; if it is wrong, click it when you have it.";
    const kind = check.kind;
    if (check.basis === "placement_hash") return "Your save records this pickup once it is collected; until then it shows as open.";
    if (check.basis === "source_pair" || kind === "token") return "Your save records this Gold Skulltula once its token is collected.";
    if (kind === "chest") return "Your save records this chest once it is opened.";
    if (kind === "scrub") return "Your save records this scrub's sale once it completes.";
    if (kind === "gift") return "Your save records this gift once it is given.";
    return "Your save records this check once it is collected.";
  }
  function ageSteps(check, state, details = false) {
    const steps = check.after_steps?.[view.key];
    if (!steps || !view.key || noSaveNow || state.done) return "";
    const routes = steps.filter((step) => typeof step !== "string");
    if (!routes.length) return "";
    if (!details && view.key === "either") {
      // A trip for one collecting age is optional if the other can collect directly.
      if (["child", "adult"].some((age) => check.in_logic[age] && !routes.some((step) => step.for === age))) return "";
    }
    return routes.map((step) => {
      const prefix = details ? "One route to collect it as " + step.for + " — " : "";
      if (!step.step) return prefix + "Your save can't tell whether the way to " + (check.label || check.id) + " is open.";
      const action = "First, as " + step.age + ": " + step.step[0].toLowerCase() + step.step.slice(1) + ".";
      if (step.condition) return prefix + "Your save can't tell whether this is done: " + step.condition + ". If needed: " + action;
      const caveat = step.unknown ? " Your save can't tell whether this is done." : "";
      const later = step.unknown && step.blocked ? " This route also needs another unfinished step." : "";
      return prefix + action + caveat + later;
    }).join("\n");
  }
  function logicWords(entry) {
    const {check, state} = entry;
    if (noSaveNow) return "Shown after your first save.";
    if (logicReason) return "Unavailable: " + logicReason;
    if (state.done === "collected") return "Collected; no longer counted.";
    if (state.done === "empty") return "Empty bonus; no remaining check while the child's Bracelet is owned.";
    if (reviewable(check, view.key)) return "Would be in logic for this age view. Not counted as open.";
    if (state.done) return "Done by you; no longer counted.";
    const ages = check.in_logic;
    if (!ages) return "No logic data for this check.";
    let words;
    const possible = check.collectible_as;
    const only = possible === "child" ? "Child only." : possible === "adult" ? "Adult only." : "";
    if (ages.child && ages.adult) words = "In logic for child and adult.";
    else if (ages.child || ages.adult) {
      const age = ages.child ? "child" : "adult";
      const other = ages.child ? "adult" : "child";
      words = "In logic as " + age;
      if (check.after_steps?.[other]?.some((step) => step.blocked)) words += ". Collecting as " + other + " needs a trip between ages.";
      else if (possible === "both") words += "; " + other + " can't reach it yet with what you hold.";
      else words += possible === age ? ". " + only : ".";
    } else if (ages.either) words = "In logic using both ages: it needs a trip between them." + (only ? " " + only : "");
    else if (possible === "both") words = "Out of logic: neither age can reach it yet with what your save holds, even after fetching supplies.";
    else words = (only ? only + " " : "") + "Out of logic with what your save holds, even after fetching supplies.";
    // In logic is not a claim that the supplies are on hand: name the ages whose route must fetch some first.
    const fetching = (age) => ages[age] === true && (check.restock?.[age] === true || (check.assumed_sources?.[age] || []).length > 0);
    const ageList = ["child", "adult"].filter(fetching);
    if (ageList.length) words += " As " + ageList.join(" and ") + " it needs supplies first.";
    else if (!ages.child && !ages.adult && fetching("either")) words += " It needs supplies first.";
    if (view.unknown.length) words += " May be conservative: the save could not read " + view.unknown.join(", ") + ", so they count as not held.";
    return words;
  }
  const SOURCE_ITEMS = {
    "Deku Stick Drop": "Deku Sticks", "Deku Nut Drop": "Deku Nuts", "Deku Shield Drop": "Deku Shield",
    "Buy Bottle Bug": "Bugs", "Buy Fairy's Spirit": "Fairy",
  };
  const BOTTLED_SUPPLIES = new Set(["Blue Fire", "Bugs", "Fish", "Fairy", "Big Poe", "Poe",
    "Red Potion for 30 Rupees", "Green Potion", "Half Milk"]);
  const sourceItem = (item) => SOURCE_ITEMS[item] || item.replace(/^Buy /, "");
  // Sources are already reachable under their rules. Do not print those rules as player instructions or
  // imply that the first source is geographically nearest: the tracker has no distance model.
  function sourceText(source) {
    const place = supplySourcePlace(source.purchase ? source.purchase.shop : source.region) || "a reachable supply source";
    const where = source.purchase ? "buy at " + place + " · " + source.purchase.price + " rupees (" + source.purchase.budget + ")" :
      "collect in " + place;
    return where + ", as " + source.ages.join(" / ");
  }
  function bottleAvailable() {
    const bottle = lastData?.state?.items?.find((cell) => cell.id === "bottles");
    if (bottle?.contents) {
      if (bottle.contents.some((slot) => slot.content && slot.content !== "Ruto's Letter")) return true;
      return bottle.contents.some((slot) => slot.content == null) ? null : false;
    }
    return bottle?.held === false ? false : null;
  }
  function sourceWords(sources) {
    const bottle = bottleAvailable();
    return sources.map((entry) => {
      if (entry.item === "Deliver Letter") {
        return bottle === true ? "" : "Deliver Ruto's Letter to King Zora to free its bottle (Zora's Domain, as child).";
      }
      if (entry.item === "Sell Big Poe") return "Empty a bottle: sell its Big Poe at the Market Guard House, as adult.";
      const item = sourceItem(entry.item);
      const container = BOTTLED_SUPPLIES.has(item) ? " carried in a bottle. Bottle available: " +
        (bottle === true ? "yes (empty it first if needed)" : bottle === false ? "no" : "unknown in this save") + "." : ".";
      return "Need " + item + container + "\nSupply: " +
        entry.sources.map(sourceText).join("; ") + ".";
    }).filter(Boolean).join("\n");
  }
  // Counted supplies: what the save holds, what the route needs (and the shortfall, if any), where they can be
  // restocked, and any caveat the logic adds.
  function supplyWords(entries) {
    return entries.map((entry) => {
      const short = entry.required > entry.held ? " (" + (entry.required - entry.held) + " short)" : "";
      const where = entry.sources?.length ? ": " + entry.sources.map(sourceText).join("; ") : "";
      return entry.item + ": you hold " + entry.held + ", the route needs " + entry.required + short + where + (entry.note ? "\n" + entry.note : "");
    }).join("\n");
  }
  function showDetails() {
    if (!checksShown()) return;
    const entry = selected && rows.get(selected);
    panel.note.hidden = true;
    panel.details.hidden = false;
    panel.details.replaceChildren();
    if (!entry) {
      panel.title.textContent = "Checks";
      panel.text.textContent = noSaveNow || !rows.size ? "Every check of the seed, by area. Save in the game once to see what is done and what is in logic." :
        "Point at a check, or move to it with ↑ ↓, to see where it is, how your save tracks it and whether it is in logic. " +
        "Click a check your save can't show (square mark) to mark it done" + (skipOffered ? ", or one it shows to skip it" : "") +
        "; click again to undo. “All checks” shows everything you marked. Marks never change your save.";
      return;
    }
    const {check, state, area} = entry;
    panel.title.textContent = check.label || check.name || check.id;
    panel.text.textContent = check.where || "No directions recorded for this check.";
    const list = node("dl", "tracker-detail-list");
    const add = (term, value) => { if (value) list.append(node("dt", "", term), node("dd", "", value)); };
    if (state.pending) list.classList.add("tracker-detail-unconfirmed");
    add("State", stateWords(state, noSaveNow));
    add("Age route", ageSteps(check, state, true));
    add("In logic", logicWords(entry));
    if (state.inLogic === false) add("Shelf release", (check.stock_release?.[view.key] || []).join(" "));
    if (state.inLogic === true) {
      const steps = check.after_steps?.[view.key]?.filter((step) => typeof step === "string").join("\n") || "";
      const puzzles = check.after_puzzles?.[view.key];
      const puzzleNote = puzzles?.length ? puzzles.join(" and ") + ". Reachable puzzles, not recorded as solved." : "";
      add("After", steps && puzzleNote ? steps + "\n" + puzzleNote : steps || puzzleNote);
    }
    if (state.diamond === "needs-supplies") add(DIAMOND_WORDS["needs-supplies"], [
      state.needs.length ? supplyWords(state.needs) + "\nYour saved stock falls short; a restock counts once your save shows it." : "",
      state.sources.length ? sourceWords(state.sources) +
        "\nNot saved stock: the logic assumes you obtain it at a reachable source. One sufficient route is shown; other routes may exist." : "",
    ].filter(Boolean).join("\n"));
    if (state.diamond === "on-hand") add(DIAMOND_WORDS["on-hand"], supplyWords(state.onHand) +
      "\nYour save holds enough now. Using it up closes this route until you restock or another route opens.");
    if (state.adjustments.includes("Goron Bracelet")) add("Tracker adjustment",
      "Your save holds the child's Goron's Bracelet, so the tracker counts child strength wherever you found it. " +
      "The seed's own logic relies only on Darunia's gift, not an early chest copy.");
    add("Save", howWords(check));
    add("Area", area + (check.dungeon && check.dungeon !== area ? " · " + check.dungeon : ""));
    add("Kind", KIND_WORDS[check.kind] || check.kind);
    if (check.item) add(check.vanilla ? "Usual item" : "Item", check.item_label || check.item);
    if (state.action) add("Click", ACTION_WORDS[state.action]);
    panel.details.append(list);
  }
  function choose(id) {
    if (selected === id) return;
    selected = id;
    for (const row of checksList.querySelectorAll("[data-check]")) row.classList.toggle("tracker-check-selected", row.dataset.check === id);
    showDetails();
  }
  // A player can have keyboard focus on one row and point at another before pressing F1.
  checksList.addEventListener("keydown", (event) => {
    if (event.key === "F1" && event.target.dataset.check) choose(event.target.dataset.check);
  });
  if (panel?.screen && typeof MutationObserver !== "undefined") {
    new MutationObserver(() => {
      if (!panel.screen.hidden) { showDetails(); refresh(); }
      else if (panel.details) panel.details.hidden = true;
    }).observe(panel.screen, {attributes: true, attributeFilter: ["hidden"]});
  }
  async function act(check, action) {
    const body = {check: check.id, marked: action === "mark" || action === "skip"};
    if (action === "skip" || action === "unskip") body.kind = "skip";
    try { render(await request("tracker-mark", body)); }
    catch (error) { checksStatus.textContent = error.message; }
  }
  function checkLine(check, area, filter) {
    const state = checkState(check, view.key, noSaveNow);
    const kind = state.done || (noSaveNow ? "unread" : state.inLogic === true ? "in-logic" : state.inLogic === false ? "out-of-logic" : "open");
    const style = state.done ? " tracker-check-" + state.done : state.inLogic === true ? " tracker-check-in-logic" : state.inLogic === false ? " tracker-check-out-of-logic" : "";
    const line = node("button", "tracker-check" + style + (state.manual && !noSaveNow ? " tracker-check-manual" : "") + (state.action ? " tracker-check-actionable" : ""));
    line.type = "button";
    line.dataset.check = check.id;
    line.append(marker(kind));
    const label = check.label || check.name || check.id;
    const name = node("span", "tracker-check-label", shortLabel(label, area) + (check.item ? ": " + (check.item_label || check.item) : ""));
    const route = ageSteps(check, state);
    if (view.key === "either" && route && state.inLogic) name.append(node("span", "tracker-age-step", route));
    line.append(name);
    if (state.pending) {
      const tag = node("span", "tracker-unconfirmed", "Unconfirmed");
      tag.title = UNCONFIRMED;
      line.append(tag);
    }
    if (state.diamond) {
      line.classList.add("tracker-check-" + state.diamond);
      line.append(marker(state.diamond));
    }
    if (check.vanilla) {
      line.classList.add("tracker-check-vanilla");
      const tag = node("span", "tracker-vanilla-tag", "vanilla");
      tag.title = "Not shuffled in this seed: this check keeps its usual item";
      line.append(tag);
    }
    const words = stateWords(state, noSaveNow);
    // Hover and screen readers also get the counted supplies (held / needed); the reward stays hidden.
    const counted = [...state.needs, ...state.onHand].map((entry) => entry.item + " " + entry.held + "/" + entry.required).join(", ");
    const extra = (counted ? " (" + counted + ")" : "") + (route ? ". " + route : "");
    line.title = words + extra;
    if (state.action) line.title += (words.endsWith(".") ? " " : ". ") + ACTION_WORDS[state.action];
    line.setAttribute("aria-label", label + ": " + words + extra);
    if (!state.action) line.setAttribute("aria-disabled", "true");
    else line.dataset.keyAction = state.action === "mark" ? "Mark done" : state.action === "skip" ? "Skip" : "Undo";
    line.addEventListener("click", () => { choose(check.id); if (state.action) act(check, state.action); });
    // Reflow fires pointerover under a parked mouse. While reading, only deliberate focus or a click selects.
    line.addEventListener("pointermove", (event) => {
      if (panel.toggle.ariaExpanded !== "true" && (event.movementX || event.movementY)) choose(check.id);
    });
    line.addEventListener("focus", () => choose(check.id));
    rows.set(check.id, {check, state, area});
    line.hidden = reviewing ? !reviewable(check, view.key) :
      (filter === "open" && !state.open) || (filter === "logic" && (view.key ? state.inLogic !== true : !state.open));
    return {line, state};
  }
  function renderChecks(data, state, noSave) {
    if (!checksRoot) return;
    const focused = document.activeElement?.dataset?.check;
    noSaveNow = noSave;
    view = logicView(state, noSave);
    logicReason = state.logic && state.logic.available !== true ? state.logic.reason || "unknown reason" : null;
    const seed = state.seed || {};
    checksHeading.querySelector("p").textContent = "Seed " + show(seed.seed ?? seed.number) + " · " + (state.areas || []).reduce((sum, area) => sum + (area.checks || []).length, 0) +
      " checks · " + (state.show_locations ? "LOCATION SPOILERS ON" : "spoiler-free");
    updateMarkSummary(state, view.key);
    clearMarks.disabled = noSave;
    showSelect.disabled = hideFinished.disabled = noSave || reviewing;
    checksStatus.textContent = noSave ? "No save loaded yet. This is the seed's check list; done and in-logic states appear once you save in the game." : "";
    checksStatus.classList.toggle("tracker-no-save", noSave);
    checksNotes.replaceChildren(...view.notes.map((note) => node("p", "tracker-logic-note", note)));
    rows = new Map();
    const filter = noSave ? "all" : showSelect.value;
    // Vanilla rows join their area by name; an area with only vanilla rows follows the seed's areas.
    const vanillaShown = view.key !== null && vanillaToggle.checked;
    const vanilla = new Map(vanillaShown ? (state.vanilla_areas || []).map((area) => [area.name, area]) : []);
    const listed = [...(state.areas || []), ...[...vanilla.keys()].filter((name) => !(state.areas || []).some((area) => area.name === name)).map((name) => ({name, checks: []}))];
    let skippable = false, empty = false, selectedLine = null;
    lastAreas = listed.map((area) => area.name);
    checksList.replaceChildren();
    for (const area of listed) {
      const checks = [...(area.checks || []), ...(vanilla.get(area.name)?.checks || [])];
      const lines = checks.map((check) => checkLine(check, area.name, filter));
      // Stable within each priority: in logic with the supplies on hand, in logic once supplies are fetched, other
      // open checks, then finished checks.
      const priority = ({state}) => !state.open ? 3 : state.inLogic !== true ? 2 : state.diamond === "needs-supplies" ? 1 : 0;
      if (!noSave) lines.sort((a, b) => priority(a) - priority(b));
      skippable ||= checks.some((check) => check.skippable || check.skipped);
      empty ||= checks.some((check) => check.empty);
      const finished = lines.filter(({state}) => !state.open).length;
      const inLogic = lines.filter(({state}) => state.inLogic === true).length;
      const fetching = lines.filter(({state}) => state.diamond === "needs-supplies").length;
      const clearable = view.key !== null && inLogic > 0 && inLogic === lines.length - finished;
      const folded = folds().has(area.name);
      const item = node("section", "tracker-area" + (folded ? " tracker-area-collapsed" : ""));
      const head = node("button", "tracker-area-head");
      head.type = "button";
      head.setAttribute("aria-expanded", String(!folded));
      head.dataset.keyAction = folded ? "Expand" : "Collapse";
      const counts = noSave ? lines.length + " checks" : finished + " / " + lines.length + " done" +
        (view.key ? " · " + inLogic + " in logic" + (fetching ? " · " + needCount(fetching) : "") : "");
      head.append(node("span", "tracker-area-fold"), node("strong", "", area.name), node("span", "tracker-area-counts", counts));
      if (clearable) {
        const ready = node("span", "tracker-area-ready", "All in logic");
        ready.title = "Every remaining listed check is in logic for the selected age view. Some may need supplies first (hollow diamond); " +
          "not a promise they can all be collected in one trip.";
        head.append(ready);
      }
      const after = [...new Set([...(area.after_events?.[view.key] || []), ...(vanilla.get(area.name)?.after_events?.[view.key] || [])])];
      if (view.key && !inLogic && after.length) head.append(node("span", "tracker-area-after", "After: " + after.join(" / ")));
      head.title = (folded ? "Expand " : "Collapse ") + area.name;
      head.addEventListener("click", () => {
        folded ? folds().delete(area.name) : folds().add(area.name);
        foldsChanged();
      });
      const body = node("div", "tracker-area-checks");
      body.hidden = folded;
      body.append(...lines.map(({line}) => line));
      item.append(head, body);
      item.hidden = (!noSave && !reviewing && hideFinished.checked && finished === lines.length) ||
        ((reviewing || filter !== "all") && !lines.some(({line}) => !line.hidden));
      if (selected && !selectedLine && !item.hidden && !folded)
        selectedLine = lines.find(({line}) => !line.hidden && line.dataset.check === selected)?.line;
      checksList.append(item);
    }
    skipOffered = skippable;
    drawLegend(skippable, noSave, empty);
    if (selectedLine) selectedLine.classList.add("tracker-check-selected");
    else selected = null;
    showDetails();
    if (focused) [...checksList.querySelectorAll("[data-check]")].find((row) => row.dataset.check === focused)?.focus();
  }
  function noSaveCard(data) {
    const card = node("section", "tracker-no-save");
    card.append(node("h2", "section-title", "No save loaded yet"));
    const folder = data.save_folder;
    card.append(node("p", "", data.status === "no_save_folder" ? "In Tracker & saves, choose the folder your game saves in, then press Track seed." :
      "Start this seed and save in the game once: items, keys and checks fill in from that save, about a second after it is written."));
    if (folder) {
      const where = node("p", "tracker-no-save-folder", "Watching ");
      where.append(node("code", "", folder));
      card.append(where);
    }
    card.append(node("p", "", "Play keeps Longshot and Hookshot saves inside this seed’s folder. For an emulator, choose its save folder in Tracker & saves. Clawshot reads your saves without changing them."));
    content.append(card);
  }
  function renderEntrances(state) {
    entranceList.replaceChildren();
    const connections = state?.entrances?.connections;
    entranceList.hidden = standalone || !state?.show_locations || !Array.isArray(connections);
    if (entranceList.hidden) return;
    entranceList.append(node("h2", "", "Entrance connections (spoilers)"),
      node("p", "", "Front returns are reciprocal. Blue warps stay native, not at the shuffled mouth. No discovered-route status is inferred from your save."));
    const table = node("table", "tracker-dungeons"), head = node("thead"), titles = node("tr");
    for (const title of ["Outer mouth", "Dungeon / front return", "Entry / clear ages", "Native blue warp"]) titles.append(node("th", "", title));
    head.append(titles);
    const body = node("tbody");
    for (const connection of connections) {
      const row = node("tr");
      const values = [connection.outer, connection.dungeon + " → " + connection.outer,
        connection.entry_ages.join("/") + " / " + connection.clear_ages.join("/"), connection.native_blue_warp];
      for (const value of values) row.append(node("td", "", value));
      body.append(row);
    }
    table.append(head, body);
    entranceList.append(table);
  }

  const idleHeading = heading.querySelector("p").textContent;  // the heading before any seed is shown
  function render(data) {
    if (!standalone && data.revision < lastData?.revision) return;
    lastData = data;
    const idle = data.status === "idle" || data.status === "unconfigured";
    const state = data.state;
    if (!standalone) {
      root.dataset.empty = String(idle);
      if (checksRoot) checksRoot.dataset.empty = String(idle);
    }
    renderEntrances(state);
    const noSave = data.status === "waiting" || data.status === "no_save_folder";
    const labels = {ok: "Following saved progress", ready: "Following saved progress", waiting: "No save loaded yet", stale: "Waiting for a complete save", no_save_folder: "Choose a save folder", error: "Unable to read this seed"};
    if (idle) {
      const message = standalone ? "Choose a seed in the app" : idleMessage;
      // Do not announce the same restart notice on every poll.
      if (status.textContent !== message) status.textContent = message;
    } else {
      if (!standalone) idleMessage = "";
      status.textContent = (labels[data.status] || data.status) +
        (data.selected_slot ? " · " + data.selected_slot : "") + (data.save_folder && !standalone ? " · " + data.save_folder : "");
    }
    if (compact) {
      status.hidden = data.status === "ok" || data.status === "ready";
      status.textContent = idle ? "Choose a seed in the app" : noSave ? "No save yet" : labels[data.status] || "Tracker unavailable";
    }
    warnings.replaceChildren();
    // OBS never shows warnings (seed identity, read problems): they stay on the app's Tracker tab.
    // Without a save the waiting reason is the no-save card itself.
    const waitingReasons = noSave ? new Set(data.warnings || []) : new Set();
    if (!standalone)
      for (const warning of [...new Set([...(data.warnings || []), ...(state?.warnings || [])])])
        if (!waitingReasons.has(warning)) warnings.append(node("p", "", warning));
    if (!standalone) {
      const selectedSlot = restoredSlot ?? slotSelect.value;
      restoredSlot = null;
      const signature = JSON.stringify(data.slots || []);
      if (slotSelect.dataset.slots !== signature) {
        slotSelect.replaceChildren(new Option("Newest saved slot", ""));
        for (const slot of data.slots || []) slotSelect.append(new Option(slot.label || slot.id || slot.name, slot.id || slot.name));
        if (selectedSlot && !Array.from(slotSelect.options).some((option) => option.value === selectedSlot))
          slotSelect.append(new Option(selectedSlot, selectedSlot));
        slotSelect.value = selectedSlot;
        slotSelect.dataset.slots = signature;
      }
    }
    if (!state) {
      // A cleared view repaints whatever comes next, even an identical state (OBS after the app restarts).
      lastRevision = "";
      if (standalone) heading.querySelector("p").textContent = idleHeading;
      content.replaceChildren();
      checksList.replaceChildren();
      selected = null;
      rows = new Map();
      if (checksRoot) {
        updateMarkSummary(null, null);
        checksStatus.textContent = idle ? "" : (labels[data.status] || data.status);
        showDetails();
      }
      return;
    }
    const revision = JSON.stringify([data.revision, data.status, state, icons]);
    if (revision === lastRevision) return;
    lastRevision = revision;
    content.replaceChildren();
    const seed = state.seed || {};
    heading.querySelector("p").textContent = "Seed " + show(seed.seed ?? seed.number) + " · saved inventory · " + (standalone ? "spoiler-free" : reveal.checked ? "LOCATION SPOILERS ON" : "spoiler-free");
    renderChecks(data, state, noSave);
    if (noSave && !standalone) {
      noSaveCard(data);
      document.documentElement.dataset.trackerReady = "true";
      return;
    }
    if (sections.has("dungeons")) {
      const dungeonGroup = section("Dungeon keys");
      if (standalone) dungeonRows(dungeonGroup, state, noSave);
      else {
        const table = node("table", "tracker-dungeons");
        const head = node("thead"), row = node("tr");
        for (const title of ["Dungeon", "Held", "Found / total", "Boss", "Map", "Compass"]) row.append(node("th", "", title));
        head.append(row); table.append(head);
        const body = node("tbody");
        for (const dungeon of state.dungeons || []) {
          const tr = node("tr"), keys = dungeon.small_keys || {}, has = dungeonKinds(dungeon);
          // A blank cell: this dungeon has no such item in this seed.
          for (const value of [dungeon.name, has.small_key ? show(keys.held) : "", has.small_key ? show(keys.found) + " / " + show(keys.total) : "",
            has.boss_key ? yes(dungeon.boss_key) : "", has.map ? yes(dungeon.map) : "", has.compass ? yes(dungeon.compass) : ""]) tr.append(node("td", "", value));
          body.append(tr);
        }
        table.append(body); dungeonGroup.append(table);
      }
    }
    if (sections.has("collection")) {
      const health = state.hearts || {}, skulltulas = state.skulltula_checks || {};
      const counts = section("Collection");
      // Token stock and Skulltula source checks differ once Tokens are shuffled; Token-off seeds have no source checks.
      const sources = skulltulas.total ? " · Skulltula checks " + show(skulltulas.collected) + " / " + show(skulltulas.total) +
        (skulltulas.unknown ? " (" + skulltulas.unknown + " unknown)" : "") : "";
      counts.append(node("p", "tracker-counts", noSave ? "No save yet" :
        "Hearts " + show(health.containers ?? health.capacity) + " · Pieces " + show(health.pieces) + " · Gold Skulltulas " + show(state.tokens) + sources));
    }
    if (sections.has("items")) cells("Items & equipment", state.items, noSave);
    if (sections.has("songs")) cells("Songs", state.songs, noSave);
    if (sections.has("rewards")) cells("Stones & medallions", state.rewards, noSave);
    if (standalone && sections.has("areas")) {
      // OBS keeps a spoiler-free per-area count; the check list itself lives on the app's Checks tab.
      const areas = section("Checks by area");
      areas.classList.add("tracker-areas-group");
      const areaGrid = node("div", "tracker-areas");
      for (const area of state.areas || []) {
        const item = node("div", "tracker-area");
        item.append(node("strong", "", area.name), node("span", "tracker-area-counts", show(noSave ? 0 : area.collected) + " / " + show(area.total)));
        areaGrid.append(item);
      }
      areas.append(areaGrid);
    }
    document.documentElement.dataset.trackerReady = "true";
  }
  let failures = 0;
  // The OBS page reloads its own URL, fragment and all, when the app it reaches serves other renderer files.
  let viewRevision = null;
  function rendererChanged(data) {
    const revision = data.view_revision ?? null;
    if (viewRevision === null) viewRevision = revision;
    return revision !== null && revision !== viewRevision;
  }
  async function refresh() {
    if (pending || (!standalone && document.getElementById("tracker")?.hidden && (!panel?.screen || panel.screen.hidden))) return;
    pending = true;
    try {
      const revision = followRevision;
      const data = await request(standalone ? "tracker-obs" : "tracker");
      if (revision !== followRevision) return;
      failures = 0;
      if (standalone && rendererChanged(data)) {
        location.reload();
        return;
      }
      render(data);
    } catch (error) {
      // OBS rides out a missed poll (the next one comes a second later) and never shows a raw error message.
      failures += 1;
      if (!standalone || failures >= 3) {
        status.hidden = false;
        status.textContent = standalone ? "Tracker connection lost" : error.message;
      }
    }
    finally { pending = false; }
  }
  async function start() {
    if (!standalone) {
      const data = await request("schema");
      for (const button of tracking.querySelectorAll("[data-tracker-browse]")) {
        button.disabled = !data.dialogs_available;
        if (button.disabled) button.title = "Disabled in --no-open; paste a path instead";
      }
      const prefs = data.tracker_preferences;
      if (prefs) {
        preferenceWarning(prefs.warning);
        if (reopen) {
          reopen.checked = prefs.reopen;
          reopen.disabled = false;
          reopen.addEventListener("change", () => savePreferences({reopen: reopen.checked}));
        }
        if (checksRoot) {
          ageSelect.value = prefs.checks.age;
          showSelect.value = prefs.checks.show;
          hideFinished.checked = prefs.checks.hide_finished;
          for (const area of prefs.checks.collapsed) collapsed.add(area);
        }
        if (prefs.selection && !followRevision) useSource(prefs.selection);
        if (prefs.reopen_warning && !followRevision) {
          idleMessage = prefs.reopen_warning;
          feedback.textContent = idleMessage;
        }
      }
    }
    await refresh();
  }
  start().catch((error) => { status.textContent = error.message; });
  const timer = setInterval(refresh, 1000);
  window.addEventListener("pagehide", () => clearInterval(timer), {once: true});
})();
