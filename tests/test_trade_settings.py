"""Selected Cucco trade pools and reachability, without Egg hatch or chain-order assumptions."""

from collections import Counter
from copy import deepcopy

import pytest
from held_trade import HeldTradeSettings
from test_app_carryover import encoded

from clawshot.__main__ import main
from clawshot.app.schema import settings_payload, validate
from clawshot.generate import FillError, Settings, prepare, trade
from clawshot.generate.fill import shuffled_locations
from clawshot.patch import gifts
from clawshot.world import Search, load_spec
from clawshot.world.rules import ADULT, CHILD, DAY


@pytest.fixture(scope="module")
def spec():
    return load_spec()


def selected(mode="both"):
    return HeldTradeSettings(shuffle=("Chest", *gifts.GIFT_TYPES), shuffle_trade_items=mode, forest="open")


def test_off_keeps_existing_recipe_and_world_untouched(spec):
    assert Settings().to_string() == "CS1"
    assert "shuffle_trade_items" not in Settings().as_dict()
    snapshot = deepcopy(spec)
    assert trade.prepare_spec(spec, Settings()) is spec
    assert spec == snapshot
    assert Settings.from_string("CS1").shuffle_trade_items == "off"


REFUSAL = "Trade items anywhere is not available in this version"


def test_cli_and_app_off_replay_without_advertising_trade(spec, capsys):
    with pytest.raises(SystemExit) as help_exit:
        main(["--help"])
    assert help_exit.value.code == 0
    help_text = " ".join(capsys.readouterr().out.split())
    assert "--skip-zelda-courtyard" in help_text
    assert "Egg/Talon/guards remain." in help_text
    assert "--shuffle-trade-items" not in help_text
    assert "Trade anywhere" not in help_text
    assert "Trade items anywhere" not in help_text
    assert main(["--shuffle", "Chest", "Gift", "--shuffle-trade-items", "off", "--print-settings"]) == 0
    text = capsys.readouterr().out.strip()
    assert text == Settings(shuffle=("Chest", "Gift")).to_string()
    restored = validate(text=text, spec=spec)
    effective, world = prepare(spec, restored)
    assert world.settings["adult_trade_shuffle"] is False
    replay = validate(text=effective.to_string(), spec=spec)
    assert replay.shuffle_trade_items == "off"
    payload = settings_payload(replay)
    assert "shuffle_trade_items" not in payload["values"]
    assert "shuffle_trade_items" not in settings_payload(Settings())["inactive"]


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_trade_refused_by_api_cs1_app_and_cli_even_if_followed_by_off(capsys, mode):
    values = {"shuffle": ["Chest", "Gift"], "shuffle_trade_items": mode}
    text = encoded(values).partition(":")[2]
    with pytest.raises(ValueError, match=REFUSAL):
        Settings(**values)
    with pytest.raises(ValueError, match=REFUSAL):
        Settings.from_string(text)
    with pytest.raises(ValueError, match=REFUSAL):
        validate(values)
    for args in (
        ["--shuffle", "Chest", "Gift", "--shuffle-trade-items", mode],
        ["--shuffle-trade-items", mode, "--shuffle-trade-items", "off"],
        ["--settings", text, "--shuffle-trade-items", "off"],
    ):
        with pytest.raises(SystemExit) as error:
            main([*args, "--print-settings"])
        assert error.value.code == 2
        output = capsys.readouterr()
        assert not output.out and REFUSAL in output.err


@pytest.mark.parametrize("mode", (True, False, None, "yes", "children"))
def test_only_off_is_accepted(mode):
    with pytest.raises(ValueError, match=REFUSAL):
        Settings(shuffle=("Chest", "Gift"), shuffle_trade_items=mode)


@pytest.mark.parametrize("mode", ("child", "adult", "both"))
def test_only_selected_source_holds_are_released_and_tokens_can_enter_chests(spec, mode):
    settings, world = prepare(spec, selected(mode))
    for family in ("child", "adult"):
        for name, item in trade.policy()[family]["sources"].items():
            if family in trade.families(mode):
                assert world.locations[name].keep_vanilla is None
                assert "Chest" in settings.item_location_types[item]
                assert not {"Token", "BossHeart", "Freestanding"} & set(settings.item_location_types[item])
            elif spec["locations"][name].get("keep_vanilla"):
                assert world.locations[name].keep_vanilla == spec["locations"][name]["keep_vanilla"]
            assert world.locations[name].vanilla == (
                item if family in trade.families(mode) else spec["locations"][name]["vanilla"]
            )
    assert world.locations["Hideout Gerudo Membership Card"].keep_vanilla
    pool = Counter(world.locations[name].vanilla for name in shuffled_locations(world, settings))
    assert pool["Weird Egg"] == pool["Pocket Egg"] == 0
    assert pool["Chicken"] == int("child" in trade.families(mode))
    assert pool["Pocket Cucco"] == int("adult" in trade.families(mode))


@pytest.mark.parametrize(
    "check,item,extra",
    [
        ("Kak Anju Trade Pocket Cucco", "Pocket Cucco", {"Wake Up Adult Talon": 1, "Epona": 1}),
        ("LW Trade Cojiro", "Cojiro", {}),
        ("Kak Granny Trade Odd Mushroom", "Odd Mushroom", {}),
        ("LW Trade Odd Potion", "Odd Potion", {}),
        ("GV Trade Poachers Saw", "Poachers Saw", {}),
        ("DMT Trade Broken Sword", "Broken Sword", {}),
        ("ZD Trade Prescription", "Prescription", {"King Zora Thawed": 1}),
        ("LH Trade Eyeball Frog", "Eyeball Frog", {}),
        ("DMT Trade Eyedrops", "Eyedrops", {}),
        ("DMT Biggoron", "Claim Check", {}),
    ],
)
def test_each_handin_needs_its_actual_input_not_previous_or_later_chain_progress(spec, check, item, extra):
    _, world = prepare(spec, selected())
    rule = world.locations[check].rule
    held = Counter({item: 1, **extra})
    assert rule.fn(held, ADULT, DAY), check
    assert not rule.fn(held, CHILD, DAY), check
    held[item] = 0
    held.update({name: 1 for name in trade.policy()["adult"]["events"]})
    assert not rule.fn(held, ADULT, DAY), check


def test_early_letter_opens_kakariko_without_faking_talon_or_zeldas_source(spec):
    _, world = prepare(spec, selected("child"))
    letter = Search.child_only(world, ["Zeldas Letter"])
    assert letter.holds("Kakariko Village Gate Open")
    assert letter.can_reach("Kak Behind Gate", CHILD)
    assert not letter.can_reach("HC Garden", CHILD)
    cucco = Search.child_only(world, ["Chicken"])
    assert cucco.can_reach("HC Garden", CHILD)
    assert not cucco.holds("Kakariko Village Gate Open")
    assert not Search.child_only(world, ["Weird Egg"]).can_reach("HC Garden", CHILD)
    store = next(
        exit
        for region in world.regions.values()
        for exit in region.exits
        if exit.target == "Market Mask Shop Storefront"
    )
    assert store.rule.fn(Counter({"Kakariko Village Gate Open": 1}), CHILD, DAY)


@pytest.mark.parametrize(
    "held,expected",
    [
        (("Fairy Ocarina", "Weird Egg"), False),
        (("Fairy Ocarina", "Chicken"), True),
        (("Fairy Ocarina", "Zeldas Letter"), False),
        (("Fairy Ocarina",), False),
        (("Weird Egg",), False),
    ],
)
def test_malon_song_follows_cucco_castle_access_not_letter_egg_or_source_reward(spec, held, expected):
    _, world = prepare(spec, selected("child"))
    search = Search.child_only(world, held)
    assert search.can_access(world.locations["Song from Malon"], CHILD) is expected
    assert search.holds("Malon Song Source Cleared") is expected


def test_raw_adult_chain_override_cannot_contradict_the_physical_mode(spec):
    with pytest.raises(FillError, match="agree"):
        prepare(
            spec,
            HeldTradeSettings(
                shuffle=("Chest", "Gift"), shuffle_trade_items="adult", logic={"adult_trade_shuffle": False}
            ),
        )


def test_pocket_egg_cannot_stand_in_for_a_shuffled_pocket_cucco(spec):
    _, world = prepare(spec, selected("adult"))
    held = Counter({"Pocket Egg": 1, "Wake Up Adult Talon": 1, "Epona": 1})
    assert not world.locations["Kak Anju Trade Pocket Cucco"].rule.fn(held, ADULT, DAY)
    held["Pocket Cucco"] = 1
    assert world.locations["Kak Anju Trade Pocket Cucco"].rule.fn(held, ADULT, DAY)
