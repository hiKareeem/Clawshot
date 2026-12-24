"""From a seed to a mod folder: the item-to-actor table, the patch plan and the writer.

    out = make_seed(romfs, 12345, Settings())     # census, remake pool, fill, beatability search, plan
    write_seed(out, romfs, Path("seed-12345"))     # romfs overlay, spoiler.json and play-note.md

The chest pool uses ``remake_vanilla``; opt-in Shop locations use the native shop
catalog; opt-in Token checks keep their native token pool and are written by
``clawshot.patch.tokens`` (new pickup packs, spoiler ``patch.tokens``). The fill and
beatability search are ``clawshot.generate``'s.
"""

import json
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

from clawshot.census import definitions as census_definitions
from clawshot.census.scan import GAME_DATA_LIST, RUPEE, read_romfs_byml, scan
from clawshot.formats import zsdic
from clawshot.generate import Seed, Settings, from_placements, generate, key_families, play_note, prepare, spoiler
from clawshot.generate import hints as stone_hints
from clawshot.generate import names as location_names
from clawshot.generate import tokens as token_policy
from clawshot.generate import trade as trade_policy
from clawshot.generate.fill import SWORD_PEDESTAL_SOURCE, shuffled_locations, validate_generation_settings
from clawshot.patch import (
    bags,
    big_poes,
    bombs,
    custom_items,
    darunia,
    drops,
    fortress,
    freestanding,
    gamedata,
    gifts,
    merchant_prices,
    pickup_table,
    rupees,
    scrubs,
    shops,
    text,
    tokens,
    trade,
    trials,
)
from clawshot.patch import events as chest_events
from clawshot.patch import items as item_actors
from clawshot.patch import receive_event as receive_event_patch
from clawshot.patch._goggles import longshot_vines
from clawshot.patch.custom_items import Foreign
from clawshot.patch.plan import Links, PatchError, Plan, link, make_plan, remake_vanilla, restrict_event_openings
from clawshot.patch.write import FileChanges, NewFile, WrittenFile, write
from clawshot.settings import CATALOG, validate_logic_overrides
from clawshot.world import merchants
from clawshot.world.load import load_spec

__all__ = ["PatchError", "PatchStep", "SeedOutput", "make_seed", "write_seed"]

# A kind-specific step closes over its census/romfs context. File transforms receive decompressed bytes;
# multiple steps touching one file compose in registration order, after the chest changes.
PatchStep = Callable[[Mapping[str, str]], FileChanges]


@dataclass(frozen=True)
class SeedOutput:
    seed: Seed
    links: Links
    plan: Plan
    extra_changes: tuple[FileChanges, ...] = ()
    fast_start_files: tuple[gamedata.BuiltFile, ...] = ()
    item_names: dict[str, str] = field(default_factory=dict)
    """The game's (English) names of the items the hints name, as the stones say them."""
    new_files: dict[str, NewFile] = field(default_factory=dict)
    """Files the dump does not hold: custom item/Skulltula actor packs and receive-event flow."""
    token_sources: tuple[tokens.SourceChange, ...] = ()
    """Every shuffled Token location's source and grant, for the spoiler's ``patch.tokens``."""
    steps: tuple[str, ...] = ()
    """The optional build steps that ran (:data:`OPTIONAL_STEPS`, in that order), for the spoiler's
    ``patch.steps``: a bug report shows which build a seed has without working it out from the settings."""

    def spoiler(self) -> dict[str, Any]:
        patch = self.plan.as_dict()
        if self.token_sources:
            patch["tokens"] = [source.as_dict() for source in self.token_sources]
        patch["steps"] = list(self.steps)
        return spoiler(self.seed, self.item_names) | {"patch": patch}

    def spoiler_json(self) -> str:
        return json.dumps(self.spoiler(), indent=2, ensure_ascii=False) + "\n"


OCARINA_GET_MODEL = "ocarina_get_model"
SONG_GET_EFFECTS = "song_get_effects"
OCARINA_PICKUPS = "ocarina_pickups"
WORLD_PICKUPS = "world_pickups"
OPTIONAL_STEPS = (OCARINA_GET_MODEL, SONG_GET_EFFECTS, OCARINA_PICKUPS, WORLD_PICKUPS)
"""Public display-step names: native cosmetics follow settings; world pickup bodies follow actual placements."""


def _courtyard_handoff(romfs: str | Path, settings: Settings, prior_changes: Sequence[FileChanges]):
    # The independent trade branch adds this setting. An absent field on the
    # current base means trade is off; do not import or bypass its transaction.
    if not settings.skip_zelda_courtyard or getattr(settings, "shuffle_trade_items", "off") in ("child", "both"):
        return None
    from clawshot.patch import zelda_courtyard

    return zelda_courtyard.build(romfs, prior_changes=prior_changes)


def make_seed(
    romfs: str | Path,
    seed: int,
    settings: Settings,
    spec: Mapping[str, Any] | None = None,
    *,
    extra_steps: Sequence[PatchStep] = (),
    placements: Mapping[str, str] | None = None,
    foreign: Mapping[str, Foreign] | None = None,
    possessive_text: bool = False,
    receive_event: bool = False,
    event_models: Collection[str] | None = None,
    dev_strength_models: bool = False,
) -> SeedOutput:
    """Fill a seed; kind-specific steps turn placements into decompressed file transforms.

    With ``placements`` the shuffled locations take those items instead of Clawshot's fill (another placer's, such
    as an Archipelago multiworld's; see ``generate.from_placements``), and no Gossip Stone hints are chosen.
    ``foreign`` names the player and item of each location placed ``Archipelago Item``; ``possessive_text`` makes
    the get line of every item the seed holds say "your" (``clawshot.patch.custom_items``); ``receive_event`` adds
    the event a runtime module requests to give an item with the game's own notice (``patch.receive_event``).
    A solo seed places neither custom item and sets neither switch, so none of this changes its output.

    ``dev_strength_models`` retains the private, default-off progressive chest model experiment.
    It is not a public seed setting.
    """
    validate_generation_settings(settings)
    spec = load_spec() if spec is None else spec
    validate_logic_overrides(spec, settings.logic)
    # An unrelated step cannot deliver the sales. Reuse the caller's prepared writer exactly once.
    gift_steps = [step for step in extra_steps if isinstance(step, gifts.GiftStep)]
    if len(gift_steps) > 1:
        raise PatchError("Multiple gift writers for the same seed")
    if gift_steps and not gift_steps[0].matches(spec, settings):
        raise PatchError("Gift writer, spec and settings must come from the same gifts.seed_setup")
    if gift_steps and gift_steps[0].foreign != (foreign or {}):
        raise PatchError("Foreign rewards changed since gifts.seed_setup; prepare the gift writer again")
    if settings.expensive_merchants == "shuffle" and not gift_steps:
        spec, settings, step = gifts.seed_setup(romfs, spec, settings, foreign=foreign)
        gift_steps.append(step)
        extra_steps = (step, *extra_steps)
    definitions = census_definitions.load()
    if scrubs.SHUFFLE in settings.shuffle:
        spec, settings, step = scrubs.seed_setup(spec, settings)
        extra_steps = (*extra_steps, step)
    if freestanding.SHUFFLE in settings.shuffle:
        spec = freestanding.restrict_spec(spec, definitions)
    fast_settings = gamedata.load()
    if rupees.SHUFFLE in settings.shuffle:
        required = {d.oot_randomizer_name or d.name for d in definitions if d.kind == RUPEE}
        admitted = {
            name
            for name, info in spec.get("locations", {}).items()
            if info.get("type") == rupees.SHUFFLE and not info.get("keep_vanilla") and not info.get("n64_only")
        }
        if not required or admitted != required:
            raise PatchError(
                f"Freestanding rupee admission is held: all {len(required)} catalogued Rupee sources "
                f"must be admitted together; missing {len(required - admitted)}, "
                f"unexpected {len(admitted - required)}"
            )
    if settings.dungeon_rewards:
        from clawshot.patch import rewards

        extra_steps = (*extra_steps, lambda placements: rewards.changes(romfs, placements))
    names = [*settings.fast_start, *CATALOG["forest"][settings.forest]["fast_start"]]
    from clawshot.patch import start_items

    chosen = [
        *gamedata.load_always(),
        *gamedata.select(fast_settings, names),
        *start_items.initial_values(settings),
        *trials.initial_values(seed, settings.trials_count),
    ]
    _, world = prepare(spec, settings, seed=seed)
    table = trade.actor_table(settings.shuffle_trade_items)
    table.check(world.items)
    shuffled = shuffled_locations(world, settings)
    if gift_steps:
        writer = gift_steps[0]
        if writer.sales != merchants.PRICES.keys() & shuffled:
            raise PatchError("Gift writer, spec and settings must come from the same gifts.seed_setup")
    elif world.progressive and not set(settings.shuffle).isdisjoint(gifts.GIFT_TYPES):
        # A scrub or other extra step supplies neither the gift exclusions nor a tier selector.
        raise PatchError("Progressive gift destinations require the spec and GiftStep from gifts.seed_setup")
    chests = [name for name in shuffled if world.locations[name].type == "Chest"]
    shop_locations = tuple(name for name in shuffled if world.locations[name].type == "Shop")
    floor_pickups = sum(
        world.locations[name].type in (drops.SHUFFLE, freestanding.SHUFFLE, rupees.SHUFFLE) for name in shuffled
    )
    key_pickups = sum(
        world.locations[name].type in (key_families.FLOOR_KEY_SOURCE, key_families.HIDEOUT_KEY_SOURCE)
        for name in shuffled
    )
    token_locations = [name for name in shuffled if world.locations[name].type == token_policy.SHUFFLE]
    sword_pickups = sum(world.locations[name].type == SWORD_PEDESTAL_SOURCE for name in shuffled)
    if (
        len(chests) + len(shop_locations) + floor_pickups + len(token_locations) + key_pickups + sword_pickups
        != len(shuffled)
        and not extra_steps
    ):
        raise PatchError("non-chest shuffle needs a kind-specific extra patch step")
    token_rewards = token_policy.REWARDS if token_locations else {}
    if unadmitted := sorted({family for _, family in token_rewards.values()} - token_policy.ADMITTED_FAMILIES):
        raise PatchError(f"Token rewards name grant families production does not admit: {unadmitted}")
    if shop_locations or settings.cheap_deku_shield:
        extra_steps = (
            *extra_steps,
            shops.patch_step(
                romfs,
                shop_locations,
                shop_prices=settings.shop_prices,
                cheap_deku_shield=settings.cheap_deku_shield,
            ),
        )
    census = scan(romfs)
    links = link(world, chests, definitions, census)
    token_sources = tokens.link_sources(token_locations, definitions, census) if token_locations else {}
    vanilla = remake_vanilla(world, links, table)
    spec = restrict_event_openings(spec, world, links, chest_events.load())
    from clawshot.patch import pickup_builder

    # Another player's item has one actor, and so one pickup, per location (plan task 11).
    foreign_pickups = pickup_builder.location_pickups(foreign or {})
    if freestanding.SHUFFLE in settings.shuffle:
        settings, step = freestanding.seed_setup(
            world, settings, census, definitions, vanilla, location_pickups=foreign_pickups
        )
        extra_steps = (*extra_steps, step)
    if drops.SHUFFLE in settings.shuffle:
        settings, step = drops.seed_setup(
            world, settings, census, definitions, vanilla, location_pickups=foreign_pickups
        )
        extra_steps = (*extra_steps, step)
    if rupees.SHUFFLE in settings.shuffle and any(world.locations[name].type == rupees.SHUFFLE for name in shuffled):
        dicts = zsdic.Dictionaries.from_romfs(romfs)
        rupee_files = sorted({path for loc in census if loc.kind == RUPEE for path in loc.files})
        rupee_banc = {path: read_romfs_byml(Path(romfs), dicts, path) for path in rupee_files}
        rupee_data = read_romfs_byml(Path(romfs), dicts, GAME_DATA_LIST)
        settings, step = rupees.seed_setup(
            world,
            settings,
            census,
            definitions,
            vanilla,
            banc=rupee_banc,
            game_data=rupee_data,
            location_pickups=foreign_pickups,
        )
        extra_steps = (*extra_steps, step)
    if placements is None:
        out = generate(spec, seed, settings, vanilla=vanilla)
    else:
        out = from_placements(spec, seed, settings, placements, vanilla=vanilla)
    custom = custom_step(romfs, out, links, table, foreign or {}, possessive_text=possessive_text)
    changes = tuple(step(out.placements) for step in extra_steps)
    changes += (longshot_vines.changes(),)
    if out.world.entrances:
        from clawshot.patch import entrances as entrance_patch

        changes += (entrance_patch.changes(romfs, out.world),)
    flags = list(custom.flags)
    new_files = dict(custom.new_files)
    token_rows: tuple[tokens.SourceChange, ...] = ()
    from clawshot.patch import ocarina_pickup

    # Build only placed world actors/contracts; keep native display cosmetics settings-selected and include
    # the plain song/ocarina donors actually needed by Skulltulas.
    shuffled_placements = {name: out.placements[name] for name in out.shuffled}
    song_delivery, ocarina_delivery, world_delivery = _pickup_deliveries(
        romfs, out, settings, table, custom, links, shuffled_placements
    )
    # W35 sets the canonical song/ocarina PouchGetType to Large in every seed; scripted scenes can retain their get.
    changes += (pickup_builder.large_get_changes(),)
    if token_sources:
        placed_actors = {
            token_rewards[out.placements[name]][0] for name in token_sources if out.placements[name] in token_rewards
        }
        generated = {}
        if any(actor.startswith(tokens.GENERATED_PREFIX) for actor in placed_actors):
            steps = [(d.changes, d.new_files) for d in (song_delivery, ocarina_delivery) if d is not None]
            generated = tokens.generated_donors(romfs, steps)
        # Token insertion validates the original dump row snapshot; custom rows then insert by name.
        delivery, token_rows = tokens.seed_delivery(
            romfs, out.placements, token_sources, links.names, census, rewards=token_rewards, generated=generated
        )
        changes += (delivery.changes,)
        if overlap := sorted(new_files.keys() & delivery.new_files.keys()):
            raise PatchError(f"custom items and Skulltula pickups both create {overlap}")
        new_files.update(delivery.new_files)
    # Marked prize names read these seed-local pouch labels later; keep custom text before event_lines.
    if custom.changes:
        changes += (custom.changes,)
    from clawshot.patch import floor_keys, jail_keys

    floor_placements = {
        name: out.placements[name]
        for name in out.shuffled
        if out.world.locations[name].type == key_families.FLOOR_KEY_SOURCE
    }
    jail_placements = {
        name: out.placements[name]
        for name in out.shuffled
        if out.world.locations[name].type == key_families.HIDEOUT_KEY_SOURCE
    }
    if jail_placements:
        changes += (jail_keys.build(romfs, jail_placements).changes,)
    if floor_placements:
        delivery = floor_keys.build(romfs, floor_placements)
        changes += (delivery.changes,)
        if overlap := sorted(new_files.keys() & delivery.new_files.keys()):
            raise PatchError(f"custom items and floor-key pickups both create {overlap}")
        new_files.update(delivery.new_files)
    if receive_event:
        event_changes, event_files = receive_event_patch.changes(romfs)
        changes += (event_changes,)
        new_files.update(event_files)
        flags.append(receive_event_patch.FLAG)
    if flags:
        from clawshot.patch.gifts import game_data_transform

        changes += ({gamedata.GAME_DATA_LIST: game_data_transform(flags)},)
    # Fast-start initial values compose before gift flag additions; its flow edits run before other flow steps.
    if scrubs.SHUFFLE not in settings.shuffle:
        changes += (scrubs.changes({}),)
    # Pin the native win boundary before kind-specific gift/bag guards rewrite the reward event.
    changes = (gamedata.changes(chosen), gifts.skull_kid_changes(), *changes)
    if world.settings.get("free_time_travel", False):
        from clawshot.patch.age import changes as age_changes

        changes += (age_changes(out.placements, free_time_travel=True),)
    from clawshot.patch import (
        dampe_first_race,
        dampe_safety,
        door,
        equipment,
        fire_cells,
        fishing,
        king_zora,
        lacs_guard,
        market_bridge,
        master_sword,
        mido_schedule,
        reward_bridge,
        richard,
        richard_white_dog,
        rolling_goron,
        scene_gifts,
        story_gates,
        talon,
    )

    changes += (
        door.changes(out.placements, mode=settings.door_of_time, dungeon_rewards=settings.dungeon_rewards),
        market_bridge.changes(),
        start_items.changes(settings),
        bombs.changes(enabled=world.settings.get("bombs_without_bracelet", False)),
        story_gates.changes(romfs),
        richard.changes(),
        equipment.changes(),
        fire_cells.changes(),
        king_zora.changes(),
        rolling_goron.changes(),
        *([master_sword.changes(out.placements)] if settings.shuffle_master_sword else []),
        dampe_safety.changes(),
        dampe_first_race.changes(),
        text.dampe_refusal_changes(romfs),
        talon.changes(romfs, out.placements),
        scene_gifts.changes(out.placements, table, location_actors=custom.actors),
    )
    changes += (reward_bridge.changes(mode=settings.bridge, count=settings.bridge_count),)
    changes += (big_poes.changes(romfs, count=settings.big_poe_count),)
    if settings.merchant_prices == "affordable" and gifts.GRANNY_CHECK in shuffled_placements:
        changes += (merchant_prices.granny_changes(romfs),)
    scrub_previews = {name: out.placements[name] for name in out.shuffled if name in scrubs.SALES}
    changes += (text.scrub_hint_changes(romfs, scrub_previews, table, scrubs.sale_prices(settings)),)
    changes += (text.static_hint_changes(romfs, out, table),)
    giver_actors = {
        name: custom.actors[name] for name in ("Song from Malon", "ZR Frogs Ocarina Game") if name in custom.actors
    }
    changes += (
        text.giver_hint_changes(
            romfs, out, table, custom_names=custom_items.location_names(text.NAME_LANGUAGE, giver_actors, foreign or {})
        ),
    )
    # Prize lines name a moved gift's item (event-items 1.4), whatever event_item_models says (1.5).
    from clawshot.patch import event_lines

    moved_lines = event_lines.moved_lines(
        event_lines.load(),
        shuffled_placements,
        {name: out.world.locations[name].vanilla for name in out.shuffled},
        table.actor,
        location_actors=custom.actors,
    )
    changes += (
        event_lines.changes(
            romfs,
            moved_lines,
            big_poe_count=settings.big_poe_count,
            fishing_prize_any_size=settings.fishing_prize_any_size,
        ),
        fishing.changes(enabled=settings.fishing_prize_any_size),
    )
    if settings.event_item_models or event_models is not None:
        # Events show the given item through containers (event-items, setting event_item_models); the pilot's
        # event_models keyword limits it to the events named.
        from clawshot.patch import event_models as models_step
        from clawshot.patch import event_props as props_data

        prop_checks = {prop.check for prop in props_data.load().props}
        moved_props = {
            name: custom.actors.get(name) or table.actor(item)  # a custom item shows the letter (model_actor)
            for name, item in shuffled_placements.items()
            if name in prop_checks and item != out.world.locations[name].vanilla
        }
        model_changes, model_files = models_step.seed_changes(romfs, moved_props, events=event_models)
        changes += (model_changes,)
        if overlap := sorted(new_files.keys() & model_files.keys()):
            raise PatchError(f"event containers and another step both create {overlap}")
        new_files.update(model_files)
    # Every seed (event-items Q2/D9): the bridge Saria has an actor of her own, so her farewell shows one ocarina.
    from clawshot.patch import saria_farewell

    farewell_changes, farewell_files = saria_farewell.changes(romfs)
    changes += (farewell_changes,)
    if overlap := sorted(new_files.keys() & farewell_files.keys()):
        raise PatchError(f"Saria's farewell actor and another step both create {overlap}")
    new_files.update(farewell_files)
    trade_checks = trade_policy.checks(settings.shuffle_trade_items)
    trade_build = trade.build(
        romfs,
        {
            name: custom.actors.get(name) or table.actor(out.placements[name])
            for name in sorted(trade_checks)
            if name in shuffled_placements
        },
        mode=settings.shuffle_trade_items,
    )
    changes += trade_build.changes
    if overlap := sorted(new_files.keys() & trade_build.new_files.keys()):
        raise PatchError(f"trade sources and another step both create {overlap}")
    new_files.update(trade_build.new_files)
    item_names: dict[str, str] = {}
    if out.hints:
        item_names, hint_changes = hint_step(romfs, out, table)
        changes += (hint_changes,)
    changes += (hookshot_hint_step(romfs, out),)
    changes += (trials.changes(romfs, seed=seed, count=settings.trials_count),)
    fast_files = (
        *trade_build.files,
        *door.build(romfs, mode=settings.door_of_time, dungeon_rewards=settings.dungeon_rewards),
        *richard.build(romfs),
        *reward_bridge.build(romfs, mode=settings.bridge, count=settings.bridge_count),
    )
    kept_mido = settings.forest != "open"
    changes += (mido_schedule.changes(kept=kept_mido),)
    fast_files += tuple(mido_schedule.build(romfs, kept=kept_mido))
    plan = make_plan(out, links, table, chest_events.load(), overrides=custom.actors)
    if settings.shuffle_master_sword:
        from clawshot.patch import master_sword_get

        plan, display_changes, display_files = master_sword_get.build(romfs, plan)
        changes += (display_changes,)
        new_files.update(display_files)
    from clawshot.patch import (
        getitem,
        keys,
        ocarina,
        progressive,
        progressive_bonus,
        progressive_carriers,
        scene_handoff,
    )

    if any(change.item == progressive_carriers.FAMILY for change in plan.changes):
        carrier = progressive_carriers.build(romfs)
        changes += (carrier.changes, {GAME_DATA_LIST: gifts.game_data_transform(carrier.flags)})
        if overlap := sorted(new_files.keys() & carrier.new_files.keys()):
            raise PatchError(f"another step and the progressive carrier both create {overlap}")
        new_files.update(carrier.new_files)
        plan = replace(
            plan,
            changes=[
                replace(change, new_actor=carrier.actors[change.item]) if change.item in carrier.actors else change
                for change in plan.changes
            ],
        )

    if settings.shuffle_master_sword:
        from clawshot.patch import pedestal_window

        changes += (
            pedestal_window.changes(romfs, out.placements, table, prior_changes=changes, location_actors=custom.actors),
        )
    handoff = scene_handoff.build(romfs, skip_saria_farewell=settings.skip_saria_farewell, prior_changes=changes)
    changes += (handoff.changes,)
    new_files.update(handoff.new_files)
    courtyard = _courtyard_handoff(romfs, settings, changes)
    if courtyard is not None:
        changes += (courtyard.changes,)
        new_files.update(courtyard.new_files)
    if settings.skip_first_master_sword_pull:
        from clawshot.patch import first_pull

        shortened = first_pull.build(romfs, prior_changes=changes)
        changes += (shortened.changes,)
        if overlap := sorted(new_files.keys() & shortened.new_files.keys()):
            raise PatchError(f"first pull and another step both create {overlap}")
        new_files.update(shortened.new_files)
    # Darunia's source flag and forward-only Fire step precede Event127's bonus wrapper, which keeps its next.
    changes += (darunia.changes(),)
    # Bonus guards and source-bound selections precede bag guards; unrelated native callers stay unchanged.
    changes += (progressive_bonus.changes(romfs, out, prior_changes=changes),)
    plan, key_changes = keys.changes(romfs, plan, prior_changes=changes)
    changes += (key_changes,)
    plan, progressive_changes = progressive.changes(romfs, plan, prior_changes=changes)
    changes += (progressive_changes, bags.changes(romfs))
    changes += trade_build.receipts
    # Both normal and camera-obstructed world receipts precede the shared keep-Time guard.
    if ocarina_delivery is not None and ocarina_delivery.receipt:
        changes += (ocarina_pickup.receipt_changes(romfs),)
    # A progressive copy at a world pickup picks its tier in the same two flows, after the receipt (plan task 15).
    from clawshot.patch import progressive_pickup

    pickup_families = progressive_pickup.placed(
        shuffled_placements, {name: out.world.locations[name].type for name in shuffled_placements}
    )
    if pickup_families:
        changes += (progressive_pickup.changes(romfs, pickup_families, prior_changes=changes),)
    changes += (ocarina.changes(romfs, prior_changes=changes),)
    # The carrier's own row/pack precede the ocarina and song cosmetic finalizers.
    from clawshot.patch import digging

    if digging.CHECK in out.placements:
        changes += (digging.changes(romfs, out.placements, table, actors=custom.actors),)
    # Cosmetic get-display steps follow settings, not actual placements (PR #41 option 2).
    # Gift-only settings also need the ocarina model: display hand-overs crash with native packs (r22 arms07–09).
    steps: list[str] = []
    ocarinas = getitem.ocarina_locations(out.placements, out.shuffled, table)
    gift_ocarinas = [name for name in ocarinas if out.world.locations[name].type in gifts.GIFT_TYPES]
    if gift_ocarinas:
        receipts = gifts.check_steps(gifts.scan_gifts(romfs), definitions)
        missing = [name for name in gift_ocarinas if not receipts.get(name)]
        if missing:
            raise PatchError(f"ocarina gifts lack an audited receipt; native-pack hand-overs are unsafe: {missing}")
    # Last on the ocarina packs and after prior ActorInfo row edits. Missing model inputs fail closed.
    if getitem.ocarina_get_model_possible(settings.shuffle):
        changes += (getitem.ocarina_changes(romfs),)
        steps.append(OCARINA_GET_MODEL)
    elif ocarinas:
        raise PatchError(f"{ocarinas} hold an ocarina, but the settings do not run the ocarina get model")
    # Song get effects: when the settings let songs leave their places. Songs show an ocarina with their own effect;
    # their floor pickups, for the floor and Skulltula kinds, only when the settings could place a song there
    # (songs.pickups_possible; Kareem's rule, rounds/r21-pr41.md finding 4). Last on ActorInfo and the song packs.
    if song_delivery is not None:
        delivery = song_delivery
        changes += (delivery.changes,)
        if overlap := sorted(new_files.keys() & delivery.new_files.keys()):
            raise PatchError(f"another step and the song pickups both create {overlap}")
        new_files.update(delivery.new_files)
        steps.append(SONG_GET_EFFECTS)
    # The ocarinas' world actors, glow and pickup receipt: when the settings could put an ocarina on a floor or at a
    # Skulltula (ocarina_pickup.pickups_for). Rows inserted by name.
    if ocarina_delivery is not None:
        delivery = ocarina_delivery
        changes += (delivery.changes,)
        if overlap := sorted(new_files.keys() & delivery.new_files.keys()):
            raise PatchError(f"another step and the ocarina pickups both create {overlap}")
        new_files.update(delivery.new_files)
        steps.append(OCARINA_PICKUPS)
    if world_delivery is not None:
        changes += (world_delivery.changes,)
        if overlap := sorted(new_files.keys() & world_delivery.new_files.keys()):
            raise PatchError(f"another step and the world pickups both create {overlap}")
        new_files.update(world_delivery.new_files)
        steps.append(WORLD_PICKUPS)
    # Last on both Fortress arrival flows: preserve Door, Sword, fast-start and scene-handoff edits.
    changes += (fortress.changes(romfs, mode=settings.gerudo_fortress),)
    if settings.fairy_prices != "vanilla":
        from clawshot.patch import fairy_prices

        changes += (fairy_prices.changes(settings),)
    # Guard at the final writer indices after the scene handoff, bridge and sword edits.
    changes += (lacs_guard.changes(romfs),)
    # Copy the finalized reward, not its vanilla item or Richard-only actor choreography.
    changes += (richard_white_dog.changes(),)
    from clawshot.patch import deku_tree_story

    changes += (deku_tree_story.changes(enabled=settings.skip_deku_tree_story),)
    # Copy the shared receipt only after bag guards and all other receipt finalizers, including LACS.
    if dev_strength_models:
        from clawshot.patch import progressive_models

        model_changes, model_files = progressive_models.changes(romfs, plan, prior_changes=changes)
        changes += (model_changes,)
        if overlap := sorted(new_files.keys() & model_files.keys()):
            raise PatchError(f"another step and the progressive model receipt both create {overlap}")
        new_files.update(model_files)
    return SeedOutput(out, links, plan, changes, fast_files, item_names, new_files, token_rows, tuple(steps))


def _placed_pickup_contracts(
    out: Seed, table: item_actors.ItemActors, custom: custom_items.CustomItems
) -> dict[str, tuple[pickup_table.Contract, ...]]:
    """Placed floor bodies and required Skulltula donors, not the settings' eligible item/contract ceiling."""
    from clawshot.patch import pickup_builder

    compatibility = pickup_table.table()
    wanted: dict[str, set[pickup_table.Contract]] = {}
    for name in out.shuffled:
        kind, item = out.world.locations[name].type, out.placements[name]
        if kind == token_policy.SHUFFLE:
            actor = table.actor(item)
            if not pickup_builder.token_donor(actor):
                continue
            contract = pickup_builder.TOKEN_DONOR
        elif kind in compatibility.location_types and compatibility.contract(kind).pickup:
            entry = compatibility.require(item, kind)
            if compatibility.native_here(entry, kind):
                continue
            actor = custom.actors.get(name, entry.actor)
            contract = compatibility.contract(kind)
        else:
            continue
        wanted.setdefault(actor, set()).add(contract)
    return {
        actor: tuple(contract for contract in pickup_table.CONTRACTS if contract in contracts)
        for actor, contracts in wanted.items()
    }


def _pickup_deliveries(
    romfs: str | Path,
    out: Seed,
    settings: Settings,
    table: item_actors.ItemActors,
    custom: custom_items.CustomItems,
    links: Links,
    shuffled_placements: Mapping[str, str],
):
    """Build the seed's pickup deliveries before composing their shared-table changes."""
    from clawshot.patch import getitem, ocarina_pickup, pickup_builder, songs

    contracts = _placed_pickup_contracts(out, table, custom)
    song_pickups = songs.pickups_possible(settings.shuffle, settings.songs)
    song_contracts = (
        {actor: contracts[actor] for actor in getitem.SONG_MODELS if actor in contracts} if song_pickups else {}
    )
    song_delivery = (
        songs.build(romfs, pickups=bool(song_contracts), contracts=song_contracts or None)
        if songs.songs_can_move(settings.shuffle)
        else None
    )
    if song_delivery is None and (moved := songs.moved_songs(out.placements, out.world, table)):
        raise PatchError(f"{moved} hold a moved song, but the settings do not run the song get effects")
    if not song_pickups and (placed := songs.placed_pickups(shuffled_placements, out.world, table)):
        raise PatchError(f"{placed} hold a song as a world pickup, but the settings do not build the song pickups")
    ocarina_delivery = None
    possible_ocarinas = ocarina_pickup.pickups_for(settings.shuffle)
    if possible_ocarinas:
        ocarinas = [actor for actor in possible_ocarinas if actor in contracts]
        if ocarinas:
            ocarina_delivery = pickup_builder.build(
                romfs,
                ocarinas,
                with_static=song_delivery is None,
                contracts={actor: contracts[actor] for actor in ocarinas},
            )
    elif ocarinas := ocarina_pickup.needed(shuffled_placements, out.world, table):
        raise PatchError(f"{ocarinas} sit at world pickups, but the settings do not run the ocarina pickups")
    world_items = [
        actor
        for actor in (*pickup_builder.items_for(settings.shuffle), *pickup_builder.variants_for(settings.shuffle))
        if actor in contracts
    ]
    floor_kinds = pickup_table.table().location_types
    custom_packs = {
        actor: custom.new_files[custom_items.PACK.format(actor=actor)].data
        for name, actor in sorted(custom.actors.items())
        if actor in contracts
        and name not in links.chests
        and out.world.locations[name].type in floor_kinds
        and out.world.locations[name].type not in custom_items.GIFT_KINDS
    }
    world_items = [*world_items, *custom_packs]
    world_delivery = (
        pickup_builder.build(
            romfs,
            world_items,
            with_static=song_delivery is None and ocarina_delivery is None,
            item_packs=custom_packs,
            contracts={actor: contracts[actor] for actor in world_items},
        )
        if world_items
        else None
    )
    return song_delivery, ocarina_delivery, world_delivery


def custom_step(
    romfs: str | Path,
    seed: Seed,
    links: Links,
    table: item_actors.ItemActors,
    foreign: Mapping[str, Foreign],
    *,
    possessive_text: bool,
) -> custom_items.CustomItems:
    """The custom items the seed places (Nothing, other players' items) and the "your" get lines."""
    by_item: dict[str, list[str]] = {item: [] for item in custom_items.CUSTOM_ITEMS}
    for name in seed.shuffled:
        if seed.placements.get(name) in by_item:
            by_item[seed.placements[name]].append(name)
    # Outside chests: only where the compatibility table admits the custom item (a played row, spec 6.6).
    table_kinds = pickup_table.table()
    refused = []
    for item, names in by_item.items():
        for name in sorted(names):
            if name in links.chests:
                continue
            kind = seed.world.locations[name].type
            try:
                table_kinds.require(item, custom_items.GIFT_KIND if kind in custom_items.GIFT_KINDS else kind)
            except PatchError as reason:
                refused.append(f"{name}: {reason}")
    if refused:
        raise PatchError(
            "Nothing and other players' items go only to chests and to location types the compatibility table "
            f"admits: {refused[:5]}"
        )
    unnamed = sorted(set(by_item[custom_items.FOREIGN_ITEM]) - set(foreign))
    if unnamed:
        raise PatchError(f"no player and item named for the Archipelago items at {unnamed[:5]}")
    stray = sorted(set(foreign) - set(by_item[custom_items.FOREIGN_ITEM]))
    if stray:
        raise PatchError(f"other players' items named for locations that do not hold one: {stray[:5]}")
    own = []
    if possessive_text:
        from clawshot.progressive import CHAINS

        for name in seed.shuffled:
            item = seed.placements[name]
            if item in table.actors:
                own.append(table.actors[item])
            if item in CHAINS:
                own.extend(tier.actor for tier in CHAINS[item])
    return custom_items.changes(
        romfs, nothing_locations=by_item[custom_items.NOTHING_ITEM], foreign=foreign, own_actors=own
    )


def hookshot_hint_step(romfs: str | Path, seed: Seed) -> FileChanges:
    """Sheik names the same earliest reachable Hookshot copy as the diary."""
    source = stone_hints.hookshot_location(seed)
    locations = []
    if source is not None:
        catalog = location_names.for_seed(seed)
        label = catalog[source].name if source in catalog else source
        locations.append(location_names.rupee_labels().get(source, label))
    return text.sheik_hint_changes(romfs, locations)


def hint_step(romfs: str | Path, seed: Seed, table: item_actors.ItemActors) -> tuple[dict[str, str], FileChanges]:
    """The seed's hints as text changes: every language archive's stone lines (English: D26) and, with
    ``hints = "always"``, the flow that lets stones speak without the Mask of Truth. Returns the item names used."""
    names = text.item_names(romfs, [hint.item for hint in seed.hints if hint.item], table)
    # Dungeon families share actor text, so its generic noun loses the key/map's owner.
    display = location_names.item_names()
    names.update(
        (item, display.get(item, item))
        for item in names
        if seed.world.items[item].type
        in {
            "SmallKey",
            "HideoutSmallKey",
            "SmallKeyRing",
            "HideoutSmallKeyRing",
            "BossKey",
            "GanonBossKey",
            "Map",
            "Compass",
        }
    )
    catalog = location_names.for_seed(seed)
    lines = {
        hint.label: stone_hints.text(
            hint,
            lambda item: names.get(item, item),
            lambda name: catalog[name].name if name in catalog else name,
            marked=True,
        )
        for hint in seed.hints
    }
    changes = text.hint_changes(romfs, lines, text.languages(romfs), without_mask=seed.settings.hints == "always")
    return names, changes


def write_seed(output: SeedOutput, romfs: str | Path, out: str | Path) -> list[WrittenFile]:
    """Write changed romfs files, ``spoiler.json`` and the readable ``play-note.md``."""
    out = Path(out)
    log = output.spoiler()
    spoiler_text = json.dumps(log, indent=2, ensure_ascii=False) + "\n"
    note_text = play_note(output.seed, log)
    written = write(
        output.plan,
        romfs,
        out,
        extra_changes=output.extra_changes,
        fast_start_files=output.fast_start_files,
        new_files=output.new_files,
    )
    (out / "spoiler.json").write_text(spoiler_text, encoding="utf-8", newline="\n")
    (out / "play-note.md").write_text(note_text, encoding="utf-8", newline="\n")
    return written
