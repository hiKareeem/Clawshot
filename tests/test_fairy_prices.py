"""Synthetic price, wallet and recipe contracts; no game resources."""

import base64
import copy
import json
import zlib

import pytest

from clawshot.app import schema
from clawshot.generate import Settings, prepare
from clawshot.patch.logic_world import logic_world
from clawshot.world.fairy_prices import catalog, prices, with_fairy_prices
from clawshot.world.load import load_spec

SITES = tuple(catalog()["fountain"])


@pytest.mark.parametrize("shuffle", [("Chest",), ("Chest", "Gift")])
@pytest.mark.parametrize("price", [0, 10, 200, 201, 500, 501, 1000])
def test_each_fountain_wallet_follows_fixed_fee_without_losing_song_or_summon_gates(shuffle, price):
    spec = load_spec()
    before = copy.deepcopy(spec)
    settings = Settings(shuffle=shuffle, fairy_prices="fixed", fairy_price=price)
    _, generated = prepare(spec, settings)
    _, tracked = logic_world(settings, spec)
    for name in SITES:
        for wallets in (0, 1, 2):
            inventory = {"Ocarina": 1, "Zeldas Lullaby": 1, "Dins Fire": 1, "Progressive Wallet": wallets}
            expected = price <= (200, 500, 1000)[wallets]
            for world in (generated, tracked):
                rule = world.locations[name].rule
                assert rule(inventory, "child", 1) is expected, (name, price, wallets)
                assert not rule({**inventory, "Zeldas Lullaby": 0}, "child", 1)
                if name != "DMT Great Fairy Reward":
                    assert not rule({**inventory, "Dins Fire": 0}, "child", 1)
                else:
                    assert rule({**inventory, "Dins Fire": 0}, "child", 1) is expected
    assert spec == before
    # Region traversal, age and entrance predicates are not rewritten by the fee policy.
    patched = with_fairy_prices(spec, "fixed", price)
    assert [r.get("exits") for r in patched["regions"]] == [r.get("exits") for r in spec["regions"]]


def test_native_policy_retains_all_existing_rules_and_requires_no_dump_or_copy():
    spec = load_spec()
    assert with_fairy_prices(spec, "vanilla", 10) is spec
    assert prices("vanilla", 1000) == dict(zip(SITES, (25, 50, 100, 200, 300, 500), strict=True))
    _, world = prepare(spec, Settings())
    for name, site in catalog()["fountain"].items():
        rule = world.locations[name].rule
        inventory = {"Ocarina": 1, "Zeldas Lullaby": 1, "Dins Fire": 1}
        assert rule(inventory, "child", 1) is (site["price"] <= 200)
        assert rule({**inventory, "Progressive Wallet": 1}, "child", 1)


@pytest.mark.parametrize(
    "field,value",
    [
        ("fairy_prices", "affordable"),
        ("fairy_prices", None),
        ("fairy_price", -1),
        ("fairy_price", 1001),
        ("fairy_price", True),
        ("fairy_price", 10.0),
        ("fairy_price", "10"),
        ("fairy_price", None),
    ],
)
def test_invalid_fee_is_refused(field, value):
    with pytest.raises(ValueError, match=field):
        Settings(**{field: value})


def test_fee_recipe_replays_publicly_without_adding_fields_to_default_recipes():
    settings = Settings(fairy_prices="fixed", fairy_price=0)
    assert settings.as_dict()["fairy_price"] == 0
    assert Settings(**settings.as_dict()) == settings
    assert Settings.from_string(settings.to_string()) == settings
    assert {"fairy_prices", "fairy_price"} <= {row["key"] for row in schema()}
    assert not {"fairy_prices", "fairy_price"} & Settings().as_dict().keys()
    inactive = Settings(fairy_price=999)
    assert Settings.from_string(inactive.to_string()) == inactive


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"shop_slots": 1, "scrub_prices": "fixed", "scrub_price": 500},
        {"dungeon_items": "anywhere", "fast_start": []},
        {"shuffle": ["Chest", "Gift"], "logic": {"free_time_travel": True}, "fast_start": ["intro", "saria"]},
        {"gerudo_fortress": "fast", "big_poe_count": 1},
        {"shuffle_100_token_reward": True, "shuffle": ["Chest", "Gift"]},
    ],
)
def test_existing_recipe_vectors_keep_the_exact_legacy_wire_encoding(payload):
    # Frozen pre-feature algorithm, independent of Settings.to_string/from_string.
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    legacy = "CS1." + base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode().rstrip("=") if payload else "CS1"
    settings = Settings(**payload)
    assert settings.to_string() == legacy
    assert Settings.from_string(legacy) == settings
    assert Settings.from_string(legacy).to_string() == legacy


def test_fixed_rule_transform_is_idempotent_and_refuses_unrecognized_access_changes():
    spec = load_spec()
    patched = with_fairy_prices(spec, "fixed", 10)
    assert with_fairy_prices(patched, "fixed", 10) == patched
    region = next(r for r in spec["regions"] if "OGC Great Fairy Reward" in r.get("locations", {}))
    region["locations"]["OGC Great Fairy Reward"] = "True"
    with pytest.raises(ValueError, match="fairy fee rule changed"):
        with_fairy_prices(spec, "fixed", 10)


def fee_chart(site):
    from clawshot.formats import evfl

    return evfl.Flowchart(
        site["flow"],
        [
            evfl.Actor("GameSystemActor", queries=["EventQueryTalkChoice2"]),
            evfl.Actor("PouchSystemActor", queries=["EventQueryHasRuppe"]),
        ],
        [
            evfl.SwitchEvent(site["choice"], 0, 0, [(0, 1), (1, 4)]),
            evfl.SwitchEvent(site["check"], 1, 0, [(0, 2), (1, 5)], {"Value": site["price"]}),
            evfl.SubFlowEvent(
                site["pay"],
                "" if site["flow"].endswith("_Din") else "Dm_FairyFountain_Din",
                "Pay",
                3,
                {"Value": -site["price"]},
            ),
            evfl.SubFlowEvent(site["pay_next"], "Invented", "GrantAndFinish"),
            evfl.SubFlowEvent("Decline", "Dm_FairyFountain_Din", "DontPay1"),
            evfl.SubFlowEvent("Shortfall", "Dm_FairyFountain_Din", "DontPay2"),
        ],
        [evfl.EntryPoint("Offer", 0, [2, 3, 4, 5])],
    )


@pytest.mark.parametrize("name", SITES)
@pytest.mark.parametrize("price", [0, 10, 200, 201, 500, 501, 1000])
def test_payment_writer_changes_only_check_and_debit_not_choice_failure_or_success(name, price):
    from clawshot.formats import evfl
    from clawshot.patch import fairy_prices as writer

    site = catalog()["fountain"][name]
    before = fee_chart(site)
    original = evfl.write(evfl.EventFlowFile(site["flow"], flowchart=before))
    transform = writer.changes(Settings(fairy_prices="fixed", fairy_price=price))[
        f"Event/EventFlow/{site['flow']}.bfevfl.zs"
    ]
    after = evfl.read(transform(original)).flowchart
    assert after.events[1].params == {"Value": price}
    assert after.events[2].params == {"Value": -price}
    # Includes zero: the native prompt/choice and all shortfall/refusal/grant edges survive.
    after.events[1].params["Value"] = site["price"]
    after.events[2].params["Value"] = -site["price"]
    assert after == before


@pytest.mark.parametrize("damage", ["check", "pay", "actor", "edge", "duplicate", "missing"])
def test_stale_fee_contract_refuses_before_either_operand_changes(damage):
    from clawshot.patch import fairy_prices as writer
    from clawshot.patch.plan import PatchError

    site = catalog()["fountain"][SITES[0]]
    chart = fee_chart(site)
    if damage == "check":
        chart.events[1].params["Value"] += 1
    elif damage == "pay":
        chart.events[2].params["Value"] = 25
    elif damage == "actor":
        chart.actors[1].name = "AnotherActor"
    elif damage == "edge":
        chart.events[1].cases = [(0, 4), (1, 5)]
    elif damage == "duplicate":
        chart.events.append(copy.deepcopy(chart.events[1]))
    else:
        chart.events[2].name = "Other"
    before = copy.deepcopy(chart)
    with pytest.raises(PatchError, match="fairy"):
        writer.patch_flowchart(chart, site, 10)
    assert chart == before


@pytest.mark.parametrize("price", [0, 10, 1000])
def test_display_defaults_are_unsaved_and_only_the_six_numbers_change(price):
    from clawshot.formats import byml
    from clawshot.patch import fairy_prices as writer
    from clawshot.patch.gamedata import GAME_DATA_LIST
    from clawshot.save import murmur3_32

    rows = [
        {
            "Hash": byml.U32(murmur3_32(site["variable"].encode())),
            "DefaultValue": byml.I32(site["price"]),
            "ResetTypeValue": byml.I32(8),
            "SaveFileIndex": byml.I32(-1),
        }
        for site in catalog()["fountain"].values()
    ]
    original = {"Data": {"Int": rows, "Bool": [{"Synthetic": True}]}, "Synthetic": "preserved"}
    changes = writer.changes(Settings(fairy_prices="fixed", fairy_price=price))
    output = byml.read(changes[GAME_DATA_LIST](byml.write(original)))
    assert [int(row["DefaultValue"]) for row in output["Data"]["Int"]] == [price] * 6
    for old, new in zip(rows, output["Data"]["Int"], strict=True):
        new["DefaultValue"] = old["DefaultValue"]
    assert byml.same(output, original)
    assert writer.changes(Settings()) == {}


def test_saved_price_rows_cannot_silently_replace_localized_unsaved_defaults():
    from clawshot.formats import byml
    from clawshot.patch import fairy_prices as writer
    from clawshot.patch.gamedata import GAME_DATA_LIST
    from clawshot.patch.plan import PatchError
    from clawshot.save import murmur3_32

    data = {
        "Data": {
            "Int": [
                {
                    "Hash": byml.U32(murmur3_32(site["variable"].encode())),
                    "DefaultValue": byml.I32(site["price"]),
                    "ResetTypeValue": byml.I32(8),
                    "SaveFileIndex": byml.I32(0),
                }
                for site in catalog()["fountain"].values()
            ]
        }
    }
    with pytest.raises(PatchError, match="stale unsaved"):
        writer.changes(Settings(fairy_prices="fixed"))[GAME_DATA_LIST](byml.write(data))
