"""The app's OBS link controls and the OBS page's own polling: the shipped tracker.js under Node, in a stand-in DOM
that answers each route as the OBS link service and tracker would. Node is optional and is not an app dependency."""

import json
import shutil
import subprocess

import pytest

from clawshot.app.obs_words import WORDS
from clawshot.ui.obs import disabled_snapshot
from clawshot.ui.server import ASSETS

NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node is needed only for frontend rendering tests")

STABLE = "http://127.0.0.1:27345/o/obs-secret/tracker.html"
TEMPORARY = "http://127.0.0.1:50123/o/temporary-secret/tracker.html"
SECTIONS = ["dungeons", "collection", "items", "songs", "rewards", "areas"]
LAYOUT = {
    "transparent": False,
    "icons": True,
    "labels": False,
    "columns": "",
    "names": "short",
    "sections": ["dungeons", "collection", "items", "rewards"],
}
DEFAULT_FRAGMENT = "transparent=0&icons=1&labels=0&names=short&sections=dungeons%2Ccollection%2Citems%2Crewards"
URL, COPY, MESSAGE = "tracker-obs-url", "tracker-obs-copy", "tracker-obs-message"
PORT, APPLY, RETRY, TEMPORARY_LINK, RESET = (
    "tracker-obs-port",
    "tracker-obs-apply",
    "tracker-obs-retry",
    "tracker-obs-temporary",
    "tracker-obs-reset",
)
STABLE_HELP = ("tracker-obs-stability", "tracker-obs-restart")
PRIVACY = "tracker-obs-privacy"
CONFIRM, CANCEL = "tracker-obs-reset-confirm", "tracker-obs-reset-cancel"
IDLE = {"status": "idle", "state": None, "show_locations": False, "warnings": []}

# A stand-in for the DOM calls tracker.js makes, with the browser defaults these controls depend on: Enter in a
# form's text field and a click on a submit button submit that form, and a closed dialog's buttons cannot be
# clicked. fetch answers each route from ``replies`` (the last answer repeats) and holds the routes in ``held``
# until a ``release`` step. No setTimeout, MutationObserver or native confirm exists here.
HARNESS = r"""
const fs = require('node:fs');
const vm = require('node:vm');
const {obs = false, fragment = '', replies = {}, held = [], steps = []} = JSON.parse(fs.readFileSync(0, 'utf8'));
const errors = [];
process.on('unhandledRejection', (error) => errors.push(String((error && error.stack) || error)));

let focused = null;
class Element {
  constructor(tag, text = '') {
    this.tagName = tag.toUpperCase();
    this.childNodes = [];
    this.parentElement = null;
    this.className = '';
    this.id = '';
    this.dataset = {};
    this.attributes = {};
    this.style = {setProperty() {}};
    this.hidden = false;
    this.disabled = false;
    this.open = false;
    this.value = '';
    this.checked = false;
    this.type = this.tagName === 'BUTTON' ? 'submit' : '';
    this.ownText = text;
    this.listeners = {};
  }
  get classList() {
    const names = () => this.className.split(/\s+/).filter(Boolean);
    const set = (list) => { this.className = [...new Set(list)].join(' '); };
    return {
      add: (...add) => set([...names(), ...add]),
      remove: (...drop) => set(names().filter((name) => !drop.includes(name))),
      toggle: (name, force = !names().includes(name)) => {
        set(force ? [...names(), name] : names().filter((other) => other !== name));
        return force;
      },
      contains: (name) => names().includes(name),
    };
  }
  append(...nodes) {
    for (const child of nodes) {
      const el = typeof child === 'string' ? new Element('#text', child) : child;
      el.remove();
      el.parentElement = this;
      this.childNodes.push(el);
    }
  }
  replaceChildren(...nodes) {
    for (const child of this.childNodes) child.parentElement = null;
    this.childNodes = [];
    this.append(...nodes);
  }
  remove() {
    if (!this.parentElement) return;
    const siblings = this.parentElement.childNodes;
    siblings.splice(siblings.indexOf(this), 1);
    this.parentElement = null;
  }
  get textContent() { return this.ownText + this.childNodes.map((child) => child.textContent).join(''); }
  set textContent(value) { this.replaceChildren(); this.ownText = value == null ? '' : String(value); }
  setAttribute(name, value) { this.attributes[name] = String(value); }
  getAttribute(name) { return name in this.attributes ? this.attributes[name] : null; }
  addEventListener(type, listener) { (this.listeners[type] ||= []).push(listener); }
  dispatch(type, init = {}) {
    const event = {type, target: this, isComposing: false, defaultPrevented: false, ...init,
      preventDefault() { event.defaultPrevented = true; }};
    for (const listener of this.listeners[type] || []) listener(event);
    const form = this.closest('FORM');
    const submits = (type === 'keydown' && event.key === 'Enter' && this.tagName === 'INPUT') ||
      (type === 'click' && this.tagName === 'BUTTON' && this.type === 'submit');
    if (form && submits && !event.defaultPrevented) form.dispatch('submit');
    return event;
  }
  closest(tag) {
    for (let at = this; at; at = at.parentElement) if (at.tagName === tag) return at;
    return null;
  }
  focus() { focused = this; }
  blur() { if (focused === this) focused = null; }
  select() {}
  showModal() {
    if (this.open) throw new Error('InvalidStateError: the dialog is already open');
    this.open = true;
  }
  close() {
    if (!this.open) return;
    this.open = false;
    this.dispatch('close');
  }
  get options() { return this.childNodes.filter((child) => child.tagName === 'OPTION'); }
  descendants() { return this.childNodes.flatMap((child) => [child, ...child.descendants()]); }
  querySelector(selector) { return this.querySelectorAll(selector)[0] ?? null; }
  querySelectorAll(selector) {
    const data = /^\[data-([a-z-]+)\]$/.exec(selector);
    const key = data && data[1].replace(/-([a-z])/g, (_, letter) => letter.toUpperCase());
    return this.descendants().filter((el) => data ? key in el.dataset : el.tagName === selector.toUpperCase());
  }
}
class Option extends Element {
  constructor(text = '', value = text) { super('option', text); this.value = value; }
}

const body = new Element('body');
const root = new Element('main');
if (obs) body.dataset.tracker = 'obs';
body.append(root);
const tracking = new Element('section'), broadcast = new Element('section');
if (!obs) body.append(tracking, broadcast);
const documentElement = new Element('html');
const document = {
  body, documentElement,
  get activeElement() { return focused; },
  getElementById: (id) => ({'tracker-root': root, tracking, broadcast})[id] ?? null,
  createElement: (tag) => new Element(tag),
  createTextNode: (text) => new Element('#text', text),
};
const defaults = {
  schema: {dialogs_available: false},
  tracker: {status: 'idle', state: null},
  'tracker-obs': {status: 'idle', state: null},
};
const answers = Object.fromEntries(Object.entries(replies).map(([route, list]) => [route, [...list]]));
const requests = [], waiting = {};
async function fetch(url, init = {}) {
  const route = url.slice(url.lastIndexOf('/api/') + 5);
  requests.push({route, method: init.method, headers: init.headers || {},
    ...(init.body === undefined ? {} : {body: JSON.parse(init.body)})});
  if (held.includes(route)) await new Promise((resolve) => (waiting[route] ||= []).push(resolve));
  const list = answers[route];
  const missing = defaults[route] ?? {$status: 404, error: 'Unknown endpoint'};
  const answer = list ? (list.length > 1 ? list.shift() : list[0]) : missing;
  const status = answer.$status ?? 200;
  return {ok: status < 400, status, json: async () => answer};
}
let reloads = 0;
const location = {
  pathname: obs ? '/o/obs-secret/tracker.html' : '/s/app-secret/', hash: fragment,
  origin: obs ? 'http://127.0.0.1:27345' : 'http://127.0.0.1:9', reload() { reloads += 1; },
};
const stored = {};
const localStorage = {
  getItem: (key) => (key in stored ? stored[key] : null),
  setItem: (key, value) => { stored[key] = String(value); },
  removeItem: (key) => { delete stored[key]; },
};
let poll = null;
const copied = [];
const context = {
  document, location, fetch, URL, URLSearchParams, Option, console,
  navigator: {clipboard: {writeText: async (value) => { copied.push(value); }}},
  window: {addEventListener() {}, confirm: () => { throw new Error('a native confirm box was used'); }, localStorage},
  setInterval: (callback) => { poll = callback; return 1; }, clearInterval() {},
};

const all = () => body.descendants();
const byId = (id) => all().find((el) => el.id === id) ?? null;
const shown = (el) => {
  for (let at = el; at; at = at.parentElement) if (at.hidden || (at.tagName === 'DIALOG' && !at.open)) return false;
  return true;
};
function capture() {
  const dialog = byId('tracker-obs-reset-dialog');
  const named = (attribute) => byId(dialog?.attributes[attribute])?.textContent ?? null;
  const row = (name) => {
    const el = all().find((node) => node.classList.contains(name));
    return el ? shown(el) : null;
  };
  return {
    controls: Object.fromEntries(all().filter((el) => el.id.startsWith('tracker-obs')).map((el) => [el.id, {
      text: el.textContent, value: el.value, checked: el.checked, disabled: el.disabled, shown: shown(el),
    }])),
    label: all().find((el) => el.tagName === 'LABEL' && el.htmlFor === 'tracker-obs-url')?.textContent ?? null,
    rows: Object.fromEntries(['tracker-obs-options', 'tracker-obs-sections', 'tracker-obs-link']
      .map((name) => [name, row(name)])),
    dialog: dialog && {
      open: dialog.open, title: named('aria-labelledby'), text: named('aria-describedby'),
      buttons: dialog.descendants().filter((el) => el.tagName === 'BUTTON').map((el) => el.textContent),
      inForm: Boolean(dialog.closest('FORM')),
    },
    focus: focused ? focused.id : null,
    status: all().filter((el) => el.classList.contains('tracker-status')).map((el) => el.textContent),
    heading: root.descendants().find((el) => el.classList.contains('heading'))?.querySelector('p')?.textContent ?? null,
    cells: all().filter((el) => el.classList.contains('tracker-cell')).map((el) => el.attributes['aria-label'] ?? ''),
    reloads,
  };
}
const settle = async () => {
  for (let turn = 0; turn < 40; turn++) await new Promise((resolve) => setImmediate(resolve));
};

(async () => {
  vm.runInNewContext(fs.readFileSync(process.argv[2], 'utf8'), context);
  await settle();
  const captures = [];
  for (const step of steps) {
    if (step.capture) captures.push(capture());
    else if (step.tick) for (let turn = 0; turn < step.tick; turn++) { poll(); await settle(); }
    else if (step.release) {
      const resolve = (waiting[step.release] || []).shift();
      if (!resolve) throw new Error('no ' + step.release + ' request is held');
      resolve();
      await settle();
    } else if (step.escape) {
      const dialog = all().find((el) => el.tagName === 'DIALOG' && el.open);
      if (!dialog) throw new Error('no dialog is open');
      if (!dialog.dispatch('cancel').defaultPrevented) dialog.close();
      await settle();
    } else if (step.submit) {
      all().find((el) => el.tagName === 'FORM').dispatch('submit');
      await settle();
    } else {
      const target = byId(step.id);
      if (!target) throw new Error('no element #' + step.id);
      if ('value' in step) target.value = step.value;
      if ('checked' in step) target.checked = step.checked;
      if (step.event === 'click') { if (!target.disabled && shown(target)) target.dispatch('click'); }
      else target.dispatch(step.event, step.key ? {key: step.key} : {});
      await settle();
    }
  }
  const stillHeld = Object.fromEntries(Object.entries(waiting).map(([route, list]) => [route, list.length]));
  console.log(JSON.stringify({...capture(), captures, requests, copied, errors, held: stillHeld}));
})().catch((error) => {
  console.error((error && error.stack) || error);
  process.exit(1);
});
"""


def service(**changes):
    """The OBS link service's answer: this window serves its stable link with the default layout, unless
    ``changes`` say otherwise."""
    return {
        "enabled": True,
        "serving": True,
        "temporary": False,
        "owner": True,
        "can_apply": True,
        "can_reset": True,
        "url": STABLE,
        "port": 27345,
        "layout": dict(LAYOUT),
        "message": WORDS["ready"],
        "words": dict(WORDS),
    } | changes


def say(key, port):
    return WORDS[key].replace("{port}", str(port))


def tracked(revision=None):
    """The OBS projection of a seed with one held item; ``revision`` is the renderer files' view_revision."""
    data = {
        "status": "ok",
        "revision": 1,
        "show_locations": False,
        "warnings": [],
        "state": {
            "show_locations": False,
            "warnings": [],
            "seed": {"seed": 7},
            "dungeons": [],
            "dungeon_icons": {},
            "items": [
                {"id": "hookshot", "label": "Hookshot", "group": "items", "icon": None, "held": True, "max_tier": 1}
            ],
            "songs": [],
            "rewards": [],
            "hearts": {"containers": 3, "pieces": 0},
            "skulltula_checks": {"collected": 0, "total": 0, "unknown": 0},
            "tokens": 0,
            "areas": [],
        },
    }
    return data | ({"view_revision": revision} if revision else {})


def run(tmp_path, *, obs=False, fragment="", replies=None, held=(), steps=()):
    runner = tmp_path / "obs-controls.cjs"
    runner.write_text(HARNESS, encoding="utf-8")
    result = subprocess.run(
        [NODE, str(runner), str(ASSETS / "tracker.js")],
        input=json.dumps(
            {"obs": obs, "fragment": fragment, "replies": replies or {}, "held": list(held), "steps": list(steps)}
        ),
        capture_output=True,
        encoding="utf-8",
        timeout=10,
        check=False,
    )
    assert result.returncode == 0, {"stdout": result.stdout, "stderr": result.stderr}
    page = json.loads(result.stdout)
    assert page["errors"] == [] and not any(page["held"].values()), page
    return page


def app(tmp_path, snapshot=None, *, replies=None, **page):
    """The app's Tracker tab with the OBS link service answering GET obs with ``snapshot``."""
    return run(tmp_path, replies={"obs": [snapshot or service()], **(replies or {})}, **page)


def posts(page):
    return [(entry["route"], entry.get("body")) for entry in page["requests"] if entry["method"] == "POST"]


def shown(page, *ids):
    return [page["controls"][name]["shown"] for name in ids]


def test_without_an_obs_service_nothing_advertises_a_link_or_saves_a_layout(tmp_path):
    """Embedded and test servers run no OBS link service: the OBS rows stay hidden and choices go nowhere."""
    page = app(tmp_path, disabled_snapshot(), steps=[{"id": "tracker-obs-labels", "checked": True, "event": "change"}])
    assert [entry["route"] for entry in page["requests"] if entry["route"].startswith("obs")] == ["obs"]
    assert posts(page) == []
    assert page["rows"] == {"tracker-obs-options": False, "tracker-obs-sections": False, "tracker-obs-link": False}
    assert page["controls"][URL]["value"] == "" and shown(page, PORT, RESET, MESSAGE) == [False, False, False]


def test_the_saved_layout_sets_the_controls_and_the_url_is_the_services_own_address(tmp_path):
    layout = {
        "transparent": True,
        "icons": False,
        "labels": True,
        "columns": "5",
        "names": "full",
        "sections": ["items", "songs"],
    }
    page = app(tmp_path, service(layout=layout), steps=[{"id": COPY, "event": "click"}])
    url = STABLE + "#transparent=1&icons=0&labels=1&columns=5&names=full&sections=items%2Csongs"
    controls = page["controls"]
    assert controls[URL]["value"] == url and page["copied"] == [url] and "OBS URL copied" in page["status"]
    assert "app-secret" not in url and "/s/" not in url
    assert [controls["tracker-obs-" + name]["value"] for name in ("columns", "names")] == ["5", "full"]
    assert controls["tracker-obs-labels"]["checked"]
    assert [name for name in SECTIONS if controls["tracker-obs-sections-" + name]["checked"]] == ["items", "songs"]
    assert posts(page) == []  # showing the remembered layout saves nothing
    assert page["label"] == WORDS["url_label"] and controls[COPY]["text"] == "Copy URL"
    shown_words = [controls[name]["text"] for name in (MESSAGE, *STABLE_HELP, PRIVACY)]
    assert shown_words == [WORDS["ready"], WORDS["stability_help"], WORDS["restart_help"], WORDS["privacy_help"]]
    assert all(shown(page, *STABLE_HELP, PRIVACY, PORT, APPLY, RESET))
    assert not any(shown(page, RETRY, TEMPORARY_LINK))  # nothing to fall back from


def test_appearance_changes_are_saved_in_order_and_a_late_answer_never_takes_back_the_newest_choice(tmp_path):
    late = service()  # still answering with the layout it held before these changes
    steps = [
        {"id": "tracker-obs-labels", "checked": True, "event": "change"},
        {"id": "tracker-obs-columns", "value": "3", "event": "change"},
        {"id": "tracker-obs-names", "value": "none", "event": "change"},
        {"release": "obs-layout"},
        {"release": "obs-layout"},
    ]
    page = app(tmp_path, replies={"obs-layout": [late]}, held=["obs-layout"], steps=steps)
    first = LAYOUT | {"labels": True}
    newest = first | {"columns": "3", "names": "none"}
    assert posts(page) == [("obs-layout", {"layout": first}), ("obs-layout", {"layout": newest})]
    controls = page["controls"]
    assert controls["tracker-obs-labels"]["checked"]
    assert [controls["tracker-obs-" + name]["value"] for name in ("columns", "names")] == ["3", "none"]
    expected = "#transparent=0&icons=1&labels=1&columns=3&names=none&sections=dungeons%2Ccollection%2Citems%2Crewards"
    assert controls[URL]["value"] == STABLE + expected


def test_the_port_field_applies_on_enter_refuses_bad_ports_and_never_submits_track_seed(tmp_path):
    moved = service(url="http://127.0.0.1:28000/o/obs-secret/tracker.html", port=28000, message=WORDS["port_saved"])
    steps = [{"id": PORT, "value": value, "event": "keydown", "key": "Enter"} for value in ("1023", "65536", "2e4", "")]
    steps += [{"capture": True}, {"id": PORT, "value": " 28000 ", "event": "keydown", "key": "Enter"}]
    page = app(tmp_path, replies={"obs-port": [moved]}, steps=steps)
    refused = page["captures"][0]
    assert refused["controls"][MESSAGE]["text"] == WORDS["invalid_port"] and refused["focus"] == PORT
    assert posts(page) == [("obs-port", {"port": 28000})]  # no Track seed, no request for a refused port
    assert page["controls"][URL]["value"] == "http://127.0.0.1:28000/o/obs-secret/tracker.html#" + DEFAULT_FRAGMENT
    assert page["controls"][MESSAGE]["text"] == WORDS["port_saved"]


def test_a_failed_port_change_keeps_the_working_link_and_the_typed_port(tmp_path):
    busy = service(message=say("port_busy_working", 28001))
    steps = [{"id": PORT, "value": "28001", "event": "input"}, {"id": APPLY, "event": "click"}]
    page = app(tmp_path, replies={"obs-port": [busy]}, steps=steps)
    controls = page["controls"]
    assert controls[URL]["value"] == STABLE + "#" + DEFAULT_FRAGMENT and not controls[COPY]["disabled"]
    assert controls[MESSAGE]["text"] == say("port_busy_working", 28001) and controls[PORT]["value"] == "28001"


def test_a_busy_port_offers_a_temporary_link_and_retry_switches_back_to_the_stable_one(tmp_path):
    busy = service(serving=False, url="", message=say("port_busy", 27345))
    fallback = service(temporary=True, url=TEMPORARY, message=WORDS["temporary"])
    back = service(message=WORDS["stable_after_temporary"])
    steps = [
        {"capture": True},
        {"id": TEMPORARY_LINK, "event": "click"},
        {"capture": True},
        {"id": RETRY, "event": "click"},
    ]
    page = app(tmp_path, busy, replies={"obs-temporary": [fallback], "obs-retry": [back]}, steps=steps)
    down, temporary = page["captures"]
    assert down["controls"][URL]["value"] == "" and down["controls"][COPY]["disabled"]
    assert down["controls"][MESSAGE]["text"] == say("port_busy", 27345)
    assert shown(down, RETRY, TEMPORARY_LINK, *STABLE_HELP, PRIVACY) == [True, True, False, False, False]
    assert temporary["controls"][URL]["value"] == TEMPORARY + "#" + DEFAULT_FRAGMENT
    assert temporary["controls"][MESSAGE]["text"] == WORDS["temporary"] and not temporary["controls"][COPY]["disabled"]
    assert shown(temporary, RETRY, TEMPORARY_LINK, *STABLE_HELP, PRIVACY) == [True, False, False, False, True]
    assert temporary["focus"] == COPY  # the used button disappeared; focus moves to the link, not the page
    assert page["controls"][URL]["value"] == STABLE + "#" + DEFAULT_FRAGMENT
    assert page["controls"][MESSAGE]["text"] == WORDS["stable_after_temporary"] and page["focus"] == COPY
    assert shown(page, RETRY, TEMPORARY_LINK, *STABLE_HELP, PRIVACY) == [False, False, True, True, True]
    assert posts(page) == [("obs-temporary", {}), ("obs-retry", {})]


def test_another_window_may_use_a_temporary_link_or_retry_but_not_edit_or_reset_the_stable_one(tmp_path):
    other = service(serving=False, owner=False, can_apply=False, can_reset=False, url="", message=WORDS["other_owner"])
    page = app(tmp_path, other, steps=[{"id": RESET, "event": "click"}, {"id": APPLY, "event": "click"}])
    controls = page["controls"]
    assert [controls[name]["disabled"] for name in (PORT, APPLY, RESET)] == [True, True, True]
    assert [(controls[name]["disabled"], controls[name]["shown"]) for name in (RETRY, TEMPORARY_LINK)] == [
        (False, True),
        (False, True),
    ]
    assert controls[MESSAGE]["text"] == WORDS["other_owner"] and not page["dialog"]["open"] and posts(page) == []


def test_the_window_that_takes_over_the_stable_link_shows_its_saved_port_and_layout(tmp_path):
    """Retry after the managing window closed: this window now serves the saved link, with its saved appearance."""
    other = service(serving=False, owner=False, can_apply=False, can_reset=False, url="", message=WORDS["other_owner"])
    saved = LAYOUT | {"labels": True, "columns": "2"}
    owner = service(port=28500, url="http://127.0.0.1:28500/o/obs-secret/tracker.html", layout=saved)
    page = app(tmp_path, other, replies={"obs-retry": [owner]}, steps=[{"id": RETRY, "event": "click"}])
    expected = "#transparent=0&icons=1&labels=1&columns=2&names=short&sections=dungeons%2Ccollection%2Citems%2Crewards"
    assert page["controls"][URL]["value"] == "http://127.0.0.1:28500/o/obs-secret/tracker.html" + expected
    assert page["controls"][PORT]["value"] == "28500" and not page["controls"][APPLY]["disabled"]
    assert posts(page) == [("obs-retry", {})]  # taking over saves nothing new


def test_unreadable_preferences_keep_apply_off_but_reset_may_choose_the_port(tmp_path):
    damaged = service(serving=False, can_apply=False, url="", message=WORDS["read_error"])
    repaired = service(port=28100, url="http://127.0.0.1:28100/o/new-secret/tracker.html", message=WORDS["reset_saved"])
    steps = [
        {"capture": True},
        {"id": PORT, "value": "28100", "event": "input"},
        {"id": RESET, "event": "click"},
        {"id": CONFIRM, "event": "click"},
    ]
    page = app(tmp_path, damaged, replies={"obs-reset": [repaired]}, steps=steps)
    before = page["captures"][0]["controls"]
    assert [before[name]["disabled"] for name in (PORT, APPLY, RESET, COPY)] == [False, True, False, True]
    assert before[MESSAGE]["text"] == WORDS["read_error"] and before[URL]["value"] == ""
    assert posts(page) == [("obs-reset", {"confirmed": True, "port": 28100})]
    assert page["controls"][URL]["value"] == "http://127.0.0.1:28100/o/new-secret/tracker.html#" + DEFAULT_FRAGMENT
    assert page["controls"][MESSAGE]["text"] == WORDS["reset_saved"]


def test_reset_asks_first_in_its_own_dialog_and_cancel_or_escape_send_nothing(tmp_path):
    renewed = service(url="http://127.0.0.1:27345/o/new-secret/tracker.html", message=WORDS["reset_saved"])
    steps = [
        {"id": RESET, "event": "click"},
        {"capture": True},
        {"id": CANCEL, "event": "click"},
        {"capture": True},
        {"id": RESET, "event": "click"},
        {"escape": True},
        {"capture": True},
        {"id": RESET, "event": "click"},
        {"id": CONFIRM, "event": "click"},
    ]
    page = app(tmp_path, replies={"obs-reset": [renewed]}, steps=steps)
    asking, cancelled, escaped = page["captures"]
    assert asking["dialog"] == {
        "open": True,
        "title": "Reset OBS link?",
        "text": "This stops your old OBS link from working. Paste the new link into OBS.",
        "buttons": ["Reset link", "Cancel"],
        "inForm": False,
    }
    assert asking["focus"] == CANCEL and asking["controls"][RESET]["text"] == "Reset OBS link…"
    assert [(state["dialog"]["open"], state["focus"]) for state in (cancelled, escaped)] == [(False, RESET)] * 2
    assert posts(page) == [("obs-reset", {"confirmed": True, "port": 27345})]  # once, and never Track seed
    assert not page["dialog"]["open"] and page["controls"][MESSAGE]["text"] == WORDS["reset_saved"]
    assert page["controls"][URL]["value"] == "http://127.0.0.1:27345/o/new-secret/tracker.html#" + DEFAULT_FRAGMENT


def test_tracking_another_seed_keeps_the_obs_url(tmp_path):
    page = app(tmp_path, replies={"tracker-configure": [tracked()]}, steps=[{"capture": True}, {"submit": True}])
    before = page["captures"][0]["controls"][URL]["value"]
    assert before == STABLE + "#" + DEFAULT_FRAGMENT and page["controls"][URL]["value"] == before
    assert "Seed 7" in page["heading"] and [route for route, _ in posts(page)] == ["tracker-configure"]


def test_the_obs_page_reads_with_its_own_token_header_and_the_app_with_its_own(tmp_path):
    reads = run(tmp_path, obs=True)["requests"]
    assert [(entry["route"], entry["headers"]) for entry in reads] == [
        ("tracker-obs", {"X-Clawshot-OBS-Token": "obs-secret"})
    ]
    app_reads = app(tmp_path)["requests"]
    assert {entry["route"] for entry in app_reads} == {"schema", "obs", "tracker"}
    assert all(entry["headers"] == {"X-Clawshot-Token": "app-secret"} for entry in app_reads)


@pytest.mark.parametrize("fragment", ["", "#labels=1"])
def test_the_obs_page_waits_with_choose_a_seed_in_the_app_compact_or_labelled(tmp_path, fragment):
    assert run(tmp_path, obs=True, fragment=fragment)["status"] == ["Choose a seed in the app"]


def test_an_identical_state_after_an_app_restart_repaints_the_cleared_obs_view(tmp_path):
    steps = [{"capture": True}, {"tick": 1}, {"capture": True}, {"tick": 1}]
    replies = {"tracker-obs": [tracked(), IDLE, tracked()]}
    page = run(tmp_path, obs=True, fragment="#labels=1", replies=replies, steps=steps)
    before, cleared = page["captures"]
    assert before["cells"] == ["Hookshot · Held"] and "Seed 7" in before["heading"]
    assert cleared["cells"] == [] and cleared["status"] == ["Choose a seed in the app"]
    assert cleared["heading"] == "Saved inventory · keys by dungeon · no location spoilers"  # no stale seed number
    assert page["cells"] == before["cells"] and "Seed 7" in page["heading"]


def test_new_renderer_files_reload_the_same_obs_page_once(tmp_path):
    """The app returning with the same files only reconnects; after an update the page reloads itself."""
    down = {"$status": 503, "error": "Service Unavailable"}
    replies = {"tracker-obs": [tracked("first"), down, tracked("first"), tracked("updated")]}
    page = run(tmp_path, obs=True, replies=replies, steps=[{"tick": 2}, {"capture": True}, {"tick": 1}])
    assert page["captures"][0]["reloads"] == 0 and page["reloads"] == 1
