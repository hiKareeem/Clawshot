"""Exercise saved progress through the real token/loopback HTTP boundary; never start a game."""

import json
import os
import struct
from pathlib import Path

import pytest
from obs_support import obs_request
from test_pack_nx import write_nx
from test_tracker_icons import icon_file, noise, png_pixels, romfs_with, tree
from test_ui import request, running_server

from clawshot.app.library import write_manifest
from clawshot.app.preferences import Preferences
from clawshot.app.schema import schema
from clawshot.generate import Settings
from clawshot.pack import tree_digest
from clawshot.save import BOOL, BOOL64, INT, MAGIC, key
from clawshot.tracker import icons
from clawshot.tracker.seeds import Place
from clawshot.ui.server import Application

# The HTTP state's presentation contract for dungeon rows (round 15): the generic UI/Tex/Icon dungeon files.
DUNGEON_ICONS = {
    "small_key": "Item_Dungeon_SmallKey",
    "boss_key": "Item_Dungeon_BossKey",
    "map": "Item_Dungeon_Map",
    "compass": "Item_Dungeon_Compass",
}
FOREST_FLAGS = {"IsGetBossKey": False, "IsGetMap": True, "IsGetCompass": False}


def save_bytes(*, opened=False, held=1, found=2, flags=None):
    """A complete synthetic progress.sav. A ``flags`` value of None leaves that Forest Temple Bool out of the save."""
    forest_flags = {
        f"DungeonInfo.ForestTemple.{name}": value
        for name, value in (FOREST_FLAGS | (flags or {})).items()
        if value is not None
    }
    fields = {
        BOOL: {"IsTreasureBoxOpen.123": opened, "IsTreasureBoxOpen.124": False, **forest_flags},
        INT: {
            "DungeonInfo.ForestTemple.SmallKeyNum": held,
            "DungeonInfo.ForestTemple.SmallKeyTotalNum": found,
            "PouchData.Item_Token_Gold.StockNum": 17,
        },
    }
    pairs = []
    for section, values in fields.items():
        pairs.append((0, section))
        pairs.extend((key(name), int(value)) for name, value in values.items())
    pairs.extend(((0, BOOL64), (789, 0)))
    end = 32 + len(pairs) * 8
    pairs[-1] = (789, end)
    # Conflicting raw flag proves HTTP collection uses the named chest Bool, not this raw Hash.
    return (
        struct.pack("<III20x", MAGIC, 1, end)
        + b"".join(struct.pack("<II", *p) for p in pairs)
        + struct.pack("<QQ", 123, 0)
    )


@pytest.fixture
def tracker_seed(tmp_path, monkeypatch):
    import clawshot.tracker.seeds as seeds

    monkeypatch.setattr(
        seeds, "location_index", lambda: {name: Place("Test", None, "Chest") for name in ("Test Chest", "Test Key")}
    )
    root = tmp_path / "output"
    (root / "seed").mkdir(parents=True)
    (root / "seed/spoiler.json").write_text(
        json.dumps(
            {
                "generator": "clawshot 0.2.0",
                "seed": 73,
                "settings": Settings().as_dict(),
                "settings_string": Settings().to_string(),
                "placements": {"Test Chest": "Synthetic secret reward", "Test Key": "Small Key (Forest Temple)"},
                "locations": {
                    "Test Chest": {"name": "Test Chest", "where": "Test", "ids": ["123"]},
                    "Test Key": {"name": "Test Key", "where": "Test", "ids": ["124"]},
                },
                "patch": {
                    "changes": [
                        {"location": name, "id": str(identity), "chest": "Obj_TBox_A_01"}
                        for name, identity in (("Test Chest", 123), ("Test Key", 124))
                    ],
                    "unchanged": [],
                },
            }
        ),
        encoding="utf-8",
    )
    slot = root / "user/save/profile/slot_01/progress.sav"
    slot.parent.mkdir(parents=True)
    slot.write_bytes(save_bytes())
    return root, slot


@pytest.fixture
def icon_cache(tmp_path, monkeypatch):
    """Decoded PNGs go to this private folder instead of the user's real cache."""
    cache = tmp_path / "icon-cache"
    monkeypatch.setattr(icons, "default_cache_dir", lambda: cache)
    return cache


def forest(snapshot):
    return next(d for d in snapshot["state"]["dungeons"] if d["name"] == "Forest Temple")


def icon(server, actor, **options):
    """An icon as the OBS page's <img> loads it: authorised by the token path alone."""
    return obs_request(server, relative=f"tracker-icons/{actor}.png", token=False, **options)


def test_http_save_refresh_named_chests_keys_and_spoiler_consent(tracker_seed):
    root, slot = tracker_seed
    before = slot.read_bytes(), slot.stat().st_mtime_ns
    app = Application(preferences=Preferences())
    with running_server(app) as server:
        body = {"seed": str(root)}
        assert request(server, "tracker-configure", body, token=False)[0] == 403
        assert request(server, "tracker-browse", {"kind": "save"})[0] == 400
        status, _, first = request(server, "tracker-configure", body)
        assert status == 200, first
        assert first["state"]["areas"][0]["collected"] == 0
        assert forest(first)["small_keys"]["held"] == 1
        assert forest(first)["small_keys"]["found"] == 2
        assert "Synthetic secret reward" not in json.dumps(first)
        assert (slot.read_bytes(), slot.stat().st_mtime_ns) == before
        assert request(server, "tracker-configure", body | {"show_locations": True})[0] == 400
        shown = request(server, "tracker-configure", body | {"show_locations": True, "confirmed": True})[2]
        assert "Synthetic secret reward" in json.dumps(shown)
        obs = obs_request(server)[2]
        assert "Synthetic secret reward" not in json.dumps(obs)
        assert all("checks" not in area for area in obs["state"]["areas"])
        assert "save_folder" not in obs
        # Exercise the actual poll endpoint after a save is replaced, without reconfiguring/reloading.
        slot.write_bytes(save_bytes(opened=True, held=0, found=2))
        os.utime(slot, ns=(before[1] + 10_000_000, before[1] + 10_000_000))
        updated = request(server, "tracker")[2]
        assert updated["revision"] != first["revision"]
        assert forest(updated)["small_keys"]["held"] == 0
        assert forest(updated)["small_keys"]["found"] == 2
        assert updated["state"]["areas"][0]["collected"] == 1
        # A game save in flight must not replace good inventory with a blank tracker.
        slot.write_bytes(b"partial")
        incomplete = request(server, "tracker")[2]
        assert incomplete["state"] == updated["state"]
        assert incomplete["warnings"]


def test_tracker_assets_and_icons_keep_transport_guards(tracker_seed):
    root, _ = tracker_seed
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        for asset in ("tracker.html", "tracker.css", "tracker.js"):
            status, headers, _ = obs_request(server, relative=asset, token=False)
            assert status == 200
            assert headers["Cache-Control"] == "no-store"
            assert "default-src 'none'" in headers["Content-Security-Policy"]
            assert obs_request(server, relative=asset, headers={"Origin": "https://evil.example"})[0] == 403
        for actor in ("../../progress.sav", "%2e%2e%2fsecret", "Unlisted_Actor"):
            assert request(server, "", path=server.prefix + "tracker-icons/" + actor + ".png")[0] == 404
        assert obs_request(server, token=False)[0] == 403
        assert request(server, "tracker-obs")[0] == 404
        assert request(server, "", path=server.prefix + "tracker.html")[0] == 404
        assert request(server, "", path="/s/wrong/tracker.html")[0] == 403


def test_tracker_icons_come_from_the_remembered_nx_dump_and_separate_update(tracker_seed, tmp_path, monkeypatch):
    root, _ = tracker_seed
    monkeypatch.setattr(icons, "default_cache_dir", lambda: tmp_path / "icon-cache")
    base, update = noise(60, 30), noise(60, 31)
    dump = write_nx(tmp_path / "game.nx", [(0, 0, {"romfs/UI/Tex/Icon/Item_Bottle.bntx.zs": icon_file(pixels=base)})])
    separate = romfs_with(tmp_path / "update", {"Item_Bottle": icon_file(pixels=update)})
    preferences = Preferences()
    preferences.remember("dump", str(dump))
    with running_server(Application(preferences=preferences)) as server:
        url = server.prefix + "tracker-icons/Item_Bottle.png"
        for remembered, expected in (("", base), (str(separate), update), ("", base)):
            preferences.remember("update", remembered)  # as choosing the dump on Generate remembers it
            assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
            status, _, image = request(server, "", path=url)
            assert status == 200, image
            assert png_pixels(image)[2] == expected
    dump.rename(tmp_path / "closed.nx")  # no leaked handle (Windows)


def test_tracker_folder_picker_is_explicit_and_read_only(tmp_path):
    calls = []

    def chooser(kind, window):
        calls.append((kind, window))
        return tmp_path

    with running_server(Application(preferences=Preferences(), chooser=chooser)) as server:
        assert request(server, "tracker-browse", {"kind": "bad"})[0] == 400
        assert calls == []
        picked = request(server, "tracker-browse", {"kind": "save"})[2]
        assert Path(picked["path"]) == tmp_path
        assert calls == [("tracker-save", None)]
        assert list(tmp_path.iterdir()) == []


def test_dungeon_icons_are_served_only_while_a_configured_state_names_them(tracker_seed, tmp_path, icon_cache):
    root, _ = tracker_seed
    pictures = {actor: noise(5 * 3 * 4, seed) for seed, actor in enumerate(DUNGEON_ICONS.values(), 20)}
    # A decodable file sits behind every refused name: refusal must come from the state, not a missing file.
    files = {actor: icon_file(name=actor, pixels=pixels) for actor, pixels in pictures.items()}
    source = romfs_with(tmp_path / "romfs", files | {"Unlisted_Actor": icon_file(name="Unlisted_Actor")})
    preferences = Preferences()
    preferences.remember("dump", str(source))
    with running_server(Application(preferences=preferences)) as server:
        assert request(server, "tracker")[2]["state"] is None
        assert obs_request(server)[2]["state"] is None
        for actor in DUNGEON_ICONS.values():
            assert icon(server, actor)[0] == 404
        assert not icon_cache.exists()  # nothing is decoded before a state names an icon

        status, _, app = request(server, "tracker-configure", {"seed": str(root)})
        assert status == 200, app
        obs = obs_request(server)[2]  # The OBS page polls, then loads the icons its state names.
        assert app["state"]["dungeon_icons"] == obs["state"]["dungeon_icons"] == DUNGEON_ICONS
        named = {cell["icon"] for group in ("items", "songs", "rewards") for cell in obs["state"][group]}
        assert not {"Obj_Dungeon_SmallKey", "Unlisted_Actor"} & named
        spare = min(icons.ICON_IDS - named - set(DUNGEON_ICONS.values()))
        romfs_with(source, {spare: icon_file(name=spare)})
        before = tree(source), tree(root)
        for actor, pixels in pictures.items():
            status, headers, body = icon(server, actor)
            assert status == 200, (actor, body)
            assert headers["Content-Type"].startswith("image/png")
            assert png_pixels(body) == (5, 3, pixels)
        # A whitelisted file the state does not name, an alias of a served icon, and an unknown name stay refused.
        for actor in (spare, "Obj_Dungeon_SmallKey", "Unlisted_Actor"):
            assert icon(server, actor)[0] == 404
        assert icon(server, "Item_Dungeon_Map", headers={"Origin": "https://evil.example"})[0] == 403
        assert request(server, "", path="/s/wrong/tracker-icons/Item_Dungeon_Map.png")[0] == 403
        # Decoded copies live only in the private cache; the dump and the seed output are only read.
        assert sorted(p.name.split(".")[0] for p in icon_cache.iterdir()) == sorted(DUNGEON_ICONS.values())
        assert (tree(source), tree(root)) == before

        status, _, failed = request(server, "tracker-configure", {"seed": str(tmp_path / "not-a-seed")})
        assert status == 200, failed
        assert failed["status"] == "error" and failed["state"] is None
        assert obs_request(server)[2]["state"] is None
        for actor in DUNGEON_ICONS.values():
            assert icon(server, actor)[0] == 404  # an earlier seed's icons do not outlive its state


def test_dungeon_keys_and_flags_stay_distinct_while_obs_polls_spoiler_free(tracker_seed):
    root, slot = tracker_seed
    first = {"IsGetBossKey": True, "IsGetMap": False, "IsGetCompass": None}
    slot.write_bytes(save_bytes(held=3, found=5, flags=first))
    with running_server(Application(preferences=Preferences())) as server:
        body = {"seed": str(root), "show_locations": True, "confirmed": True}
        status, _, app = request(server, "tracker-configure", body)
        assert status == 200, app
        obs = obs_request(server)[2]
        assert app["show_locations"] is True and "Synthetic secret reward" in json.dumps(app)
        assert obs["show_locations"] is False and obs["state"]["show_locations"] is False
        keys = forest(obs)
        # Held (spendable) and found (acquired) stay separate counts; a saved true, a saved false and a missing
        # field stay true, false and unknown instead of collapsing into "not found".
        assert (keys["small_keys"]["held"], keys["small_keys"]["found"]) == (3, 5)
        assert keys["boss_key"] is True and keys["map"] is False and keys["compass"] is None
        others = [d for d in obs["state"]["dungeons"] if d["name"] != "Forest Temple"]
        assert others and all(d["small_keys"]["held"] is None and d["boss_key"] is None for d in others)

        mtime = slot.stat().st_mtime_ns + 10_000_000
        changed = {"IsGetBossKey": None, "IsGetMap": True, "IsGetCompass": False}
        slot.write_bytes(save_bytes(opened=True, held=2, found=5, flags=changed))
        os.utime(slot, ns=(mtime, mtime))
        polled = obs_request(server)[2]  # The OBS poll alone re-reads the replaced save.
        assert polled["revision"] != obs["revision"]
        keys = forest(polled)
        assert (keys["small_keys"]["held"], keys["small_keys"]["found"]) == (2, 5)
        assert keys["boss_key"] is None and keys["map"] is True and keys["compass"] is False
        assert polled["state"]["areas"][0]["collected"] == 1
        assert all("checks" not in area for area in polled["state"]["areas"])
        assert "Synthetic secret reward" not in json.dumps(polled)
        assert polled["state"]["dungeon_icons"] == DUNGEON_ICONS
        app_after = forest(request(server, "tracker")[2])
        assert (app_after["small_keys"]["held"], app_after["small_keys"]["found"]) == (2, 5)
        assert (app_after["boss_key"], app_after["map"], app_after["compass"]) == (None, True, False)


@pytest.fixture
def marks_seed(tracker_seed, monkeypatch):
    """The tracker seed plus a shop check, which no save records (``collected`` stays unknown)."""
    import clawshot.tracker.seeds as seeds

    root, slot = tracker_seed
    places = {name: Place("Test", None, "Chest") for name in ("Test Chest", "Test Key")}
    places["Test Shop"] = Place("Test", None, "Shop")
    monkeypatch.setattr(seeds, "location_index", lambda: places)
    spoiler_path = root / "seed/spoiler.json"
    spoiler = json.loads(spoiler_path.read_text(encoding="utf-8"))
    spoiler["placements"]["Test Shop"] = "Synthetic shop reward"
    spoiler_path.write_text(json.dumps(spoiler), encoding="utf-8")
    return root, slot


def check_entry(snapshot, check):
    return next(c for area in snapshot["state"]["areas"] for c in area["checks"] if c["id"] == check)


# 9.1, 9.3
def test_mark_endpoint_toggles_unknown_checks_only(marks_seed):
    root, _ = marks_seed
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-mark", {"check": "Test Shop", "marked": True})[0] == 400  # no seed yet
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        status, _, marked = request(server, "tracker-mark", {"check": "Test Shop", "marked": True})
        assert status == 200, marked
        assert check_entry(marked, "Test Shop")["marked"] is True
        assert "Synthetic shop reward" not in json.dumps(marked)
        assert check_entry(request(server, "tracker")[2], "Test Shop")["marked"] is True
        unmarked = request(server, "tracker-mark", {"check": "Test Shop", "marked": False})[2]
        assert "marked" not in check_entry(unmarked, "Test Shop")
        for body in (
            {"check": "Test Chest", "marked": True},  # save-confirmed: not collected
            {"check": "No Such Check", "marked": True},
            {"check": "Test Shop", "marked": "yes"},
            {"check": 5, "marked": True},
        ):
            assert request(server, "tracker-mark", body)[0] == 400, body
        assert request(server, "tracker-mark")[0] == 404  # GET: marks change only by POST
        assert request(server, "tracker-mark", {"check": "Test Shop", "marked": True}, token=False)[0] == 403
        assert (
            request(
                server,
                "tracker-mark",
                {"check": "Test Shop", "marked": True},
                headers={"Origin": "https://evil.example"},
            )[0]
            == 403
        )


def test_marks_need_a_save_slot(marks_seed, tmp_path):
    root, slot = marks_seed
    slot.unlink()
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        assert request(server, "tracker-mark", {"check": "Test Shop", "marked": True})[0] == 400
        assert request(server, "tracker-clear-marks", {"confirmed": True})[0] == 400


# 9.2, 9.3
def test_clear_marks_needs_confirmation_and_clears_this_slot(marks_seed):
    root, _ = marks_seed
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-clear-marks", {"confirmed": True})[0] == 400  # no seed yet
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        assert request(server, "tracker-mark", {"check": "Test Shop", "marked": True})[0] == 200
        assert request(server, "tracker-clear-marks", {})[0] == 400
        assert request(server, "tracker-clear-marks", {"confirmed": "yes"})[0] == 400
        assert request(server, "tracker-clear-marks", {"confirmed": True}, token=False)[0] == 403
        assert check_entry(request(server, "tracker")[2], "Test Shop")["marked"] is True
        status, _, cleared = request(server, "tracker-clear-marks", {"confirmed": True})
        assert status == 200, cleared
        assert "marked" not in check_entry(cleared, "Test Shop")


@pytest.fixture
def track_seed(tracker_seed, monkeypatch):
    """The tracker seed made by this version, plus two gifts read by track flags: LW Skull Kid's provisional, Song
    from Saria's accepted; both read "not collected" in the slot (tracker-auto-checks 3.1, 3.2)."""
    from test_tracker_state import build_save

    import clawshot.tracker.seeds as seeds
    from clawshot.patch import gifts

    root, slot = tracker_seed
    rules = gifts.loads(
        '[check."LW Skull Kid"]\nclass = "swap"\n'
        'track = [{ bool = "Flag_P", source = "s", accepted = false }]\n'
        '[check."Song from Saria"]\nclass = "swap"\n'
        'track = [{ bool = "Flag_A", source = "s", accepted = true, played_by = "p" }]\n'
    )
    monkeypatch.setattr(seeds, "_gift_rules", lambda: rules)
    places = {name: Place("Test", None, "Chest") for name in ("Test Chest", "Test Key")}
    places |= {"LW Skull Kid": Place("Test", None, "NPC"), "Song from Saria": Place("Test", None, "Song")}
    monkeypatch.setattr(seeds, "location_index", lambda: places)
    spoiler_path = root / "seed/spoiler.json"
    spoiler = json.loads(spoiler_path.read_text(encoding="utf-8"))
    spoiler["generator"] = f"clawshot {seeds.installed_version()}"
    spoiler["placements"] |= {"LW Skull Kid": "Synthetic gift reward", "Song from Saria": "Synthetic song reward"}
    spoiler_path.write_text(json.dumps(spoiler), encoding="utf-8")
    slot.write_bytes(build_save({"IsTreasureBoxOpen.123": False, "Flag_P": False, "Flag_A": False}))
    return root, slot


# tracker-auto-checks P7.d, 3.4
def test_marks_on_a_provisional_not_collected_gift_only_and_obs_unchanged(track_seed):
    root, _ = track_seed
    schema()  # Build the real location index outside the loopback deadline, as on the app's settings page.
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        status, _, marked = request(server, "tracker-mark", {"check": "LW Skull Kid", "marked": True})
        assert status == 200, marked
        kid = check_entry(marked, "LW Skull Kid")
        assert (kid["collected"], kid["marked"], kid["markable"]) == (False, True, True)
        assert "Synthetic gift reward" not in json.dumps(marked)
        assert request(server, "tracker-mark", {"check": "Song from Saria", "marked": True})[0] == 400
        unmarked = request(server, "tracker-mark", {"check": "LW Skull Kid", "marked": False})
        assert unmarked[0] == 200 and "marked" not in check_entry(unmarked[2], "LW Skull Kid")
        obs = obs_request(server)[2]
        assert all("checks" not in area for area in obs["state"]["areas"])
        assert "markable" not in json.dumps(obs) and "marked" not in json.dumps(obs["state"]["areas"])


# Round 21: skips through the same route (plans/rounds/r21-tracker.md).
def test_skip_kind_on_the_mark_route_and_obs_strips_it(marks_seed):
    root, _ = marks_seed
    with running_server(Application(preferences=Preferences())) as server:
        assert request(server, "tracker-configure", {"seed": str(root)})[0] == 200
        status, _, skipped = request(server, "tracker-mark", {"check": "Test Chest", "marked": True, "kind": "skip"})
        assert status == 200, skipped
        entry = check_entry(skipped, "Test Chest")
        assert (entry["skippable"], entry["skipped"]) == (True, True)
        for body in (
            {"check": "Test Shop", "marked": True, "kind": "skip"},  # unknown: mark it done instead
            {"check": "Test Chest", "marked": True, "kind": "later"},
        ):
            assert request(server, "tracker-mark", body)[0] == 400, body
        obs = obs_request(server)[2]
        assert "skipped" not in json.dumps(obs["state"]["areas"]) and "skippable" not in json.dumps(obs)
        back = request(server, "tracker-mark", {"check": "Test Chest", "marked": False, "kind": "skip"})[2]
        assert "skipped" not in check_entry(back, "Test Chest")


@pytest.mark.parametrize("action", ["select-seed", "play"])
def test_follow_only_on_success_and_leave_previous_seed_on_refusal(tmp_path, tracker_seed, monkeypatch, action):
    root, slot = tracker_seed
    (root / "seed/romfs").mkdir()
    record = {
        "seed": 73,
        "settings_string": Settings().to_string(),
        "output_sha256": tree_digest(root / "seed"),
        "shuffled": 2,
        "resources": 0,
        "spheres": 1,
    }
    write_manifest(root, record)
    original = tmp_path / "other"
    original.mkdir()
    (original / "spoiler.json").write_text(json.dumps({"seed": 82, "placements": {}}))
    app = Application(preferences=Preferences(tmp_path / "paths.json"), allow_play=True)
    app.preferences.remember_root(str(root))
    launched = []

    def start(entry, game):
        if not game:
            raise ValueError("Choose a launcher")
        launched.append(entry["output"])
        return {"started": True}

    monkeypatch.setattr(app.player, "start", start)
    with running_server(app) as server:
        source = {"seed": str(original), "save_folder": str(slot.parent), "slot": "slot_02"}
        request(server, "tracker-configure", source)
        assert obs_request(server)[2]["state"]["seed"] == {"seed": 82}
        url = app.obs.snapshot()["url"]
        target = {"output": str(root), "game": "Practice"}
        write_manifest(root, record | {"seed": 74})
        assert request(server, action, target)[0] == 400
        assert not launched
        write_manifest(root, record)
        if action == "play":
            assert request(server, action, target | {"game": ""})[0] == 400
        assert app.tracker.choices()["selection"] == source
        assert obs_request(server)[2]["state"]["seed"] == {"seed": 82}
        assert request(server, "job")[2]["status"] == "idle"
        status, _, reply = request(server, action, target)
        assert status == 200, reply
        assert launched == ([str(root)] if action == "play" else [])
        assert reply["tracking"]["selection"] == {"seed": str(root), "save_folder": None, "slot": None}
        assert request(server, "tracker")[2]["state"]["areas"][0]["checks"]
        assert request(server, "job")[2]["result"]["seed"] == 73
        assert obs_request(server)[2]["state"]["seed"] == {"seed": 73}
        assert app.obs.snapshot()["url"] == url
        request(server, "select-seed", {"output": None})
        assert obs_request(server)[2]["state"]["seed"] == {"seed": 73}
