"""A new registered producer must declare its footprint and name each shared-file composition witness."""

import ast
from collections import Counter
from itertools import combinations
from pathlib import Path

import pytest
from writer_pair_registry import (
    BASELINE_TESTS,
    CALLER_PRODUCERS,
    COMPOSITION_TESTS,
    DERIVED_FILES,
    EXCLUSIVE_FILE_PAIRS,
    EXTERNAL_FACTORY_WRITERS,
    EXTERNAL_WRITERS,
    FILE_COMPOSITION_TESTS,
    FILES,
    FLOW_PROFILE_OTHER_WITNESSES,
    NON_WRITING_CALLS,
    PRODUCER_CALLS,
    PRODUCER_WRITERS,
    SINGLE_TARGETS,
)
from writer_pair_support import preserve_edits, snapshot

from clawshot.formats import byml, evfl

ROOT = Path(__file__).resolve().parents[1]


def registered_calls(source, function="make_seed"):
    tree = ast.parse(source)
    imports = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("clawshot.patch"):
            for alias in node.names:
                imports[alias.asname or alias.name] = (node.module + "." + alias.name).removeprefix("clawshot.patch.")
    local = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    scope = (
        next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == function)
        if function
        else tree
    )
    calls = Counter()

    def collect(scope, active):
        for node in ast.walk(scope):
            if not isinstance(node, ast.Call):
                continue
            name = ast.unparse(node.func)
            root, *tail = name.split(".")
            # A composition helper is not a leaf writer: retain every producer beneath it.
            if function and isinstance(node.func, ast.Name) and root in local and root not in PRODUCER_CALLS:
                if root in active:
                    raise ValueError(f"Recursive composition helper: {' -> '.join((*active, root))}")
                collect(local[root], (*active, root))
                continue
            if root in imports:
                name = ".".join([imports[root], *tail])
            elif root not in local:
                continue
            calls[name] += 1

    collect(scope, (function,) if function else ())
    return calls


def shared_pairs(files, exclusions=EXCLUSIVE_FILE_PAIRS):
    excluded = set(exclusions)
    return {
        tuple(sorted(pair))
        for path, writers in files.items()
        for pair in combinations(writers, 2)
        if (path, tuple(sorted(pair))) not in excluded
    }


def test_composition_helpers_cannot_hide_a_new_or_repeated_producer():
    source = """
from clawshot.patch import songs
def make_seed():
    _deliver()
def _deliver():
    _song()
    _song()
def _song():
    songs.build()
def _unused():
    songs.changes()
"""
    assert registered_calls(source) == {"songs.build": 2}


def test_recursive_composition_is_refused_instead_of_silently_omitting_a_writer():
    source = """
def make_seed():
    _deliver()
def _deliver():
    make_seed()
"""
    with pytest.raises(ValueError, match="Recursive composition helper"):
        registered_calls(source)


def test_every_registered_factory_has_an_explicit_writer_declaration():
    source = (ROOT / "src/clawshot/patch/__init__.py").read_text(encoding="utf-8")
    actual = registered_calls(source)
    assert actual.keys() == PRODUCER_CALLS.keys() | set(NON_WRITING_CALLS), (
        "Audit a new/removed patch call; classify reads separately from registered writers",
        actual.keys() ^ (PRODUCER_CALLS.keys() | set(NON_WRITING_CALLS)),
    )
    assert {name: actual[name] for name in PRODUCER_CALLS} == PRODUCER_CALLS, (
        "A repeated factory call is another registration to audit",
        actual,
        PRODUCER_CALLS,
    )
    assert PRODUCER_WRITERS.keys() == PRODUCER_CALLS.keys()
    assert all(PRODUCER_WRITERS.values())
    producers = set(EXTERNAL_WRITERS).union(*PRODUCER_WRITERS.values())
    declared = set(SINGLE_TARGETS).union(*FILES.values())
    assert producers == declared, ("Every producer needs a real file footprint", producers ^ declared)


def test_every_shared_file_pair_names_an_existing_composition_test():
    pairs = shared_pairs(FILES)
    assert pairs == COMPOSITION_TESTS.keys(), (
        "Name a composition test for each new pair; remove obsolete declarations",
        pairs - COMPOSITION_TESTS.keys(),
        COMPOSITION_TESTS.keys() - pairs,
    )
    branches = [set(values) for values in FLOW_PROFILE_OTHER_WITNESSES.values()]
    assert not set.intersection(*branches), "No pair may be waived by every native recipe"
    assert set.union(*branches) <= pairs, "Every branch witness must name a real shared pair"
    for node in sorted(set(COMPOSITION_TESTS.values()) | set(BASELINE_TESTS.values())):
        path, function = node.split("::")
        function = function.split("[", 1)[0]
        assert path.startswith("tests/") and function.startswith("test_"), node
        tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
        assert any(isinstance(entry, ast.FunctionDef) and entry.name == function for entry in tree.body), node


def test_a_new_writer_on_an_existing_archive_cannot_inherit_old_pair_coverage():
    path = "Mals/<language>.Product.110.sarc.zs"
    files = {**FILES, path: (*FILES[path], "future_writer")}
    missing = shared_pairs(files) - COMPOSITION_TESTS.keys()
    assert missing == {tuple(sorted(("future_writer", writer))) for writer in FILES[path]}


def test_two_actor_edits_survive_but_a_later_native_rebuild_is_rejected():
    path = "Banc/Synthetic/Synthetic_Static.bcett.byml.zs"
    native = {"Actors": [{"Hash": byml.U64(1), "Gyaml": "Chest"}, {"Hash": byml.U64(2), "Gyaml": "Heart"}]}
    before, _ = snapshot(path, byml.write(native))
    native["Actors"][0]["Gyaml"] = "ChangedChest"
    chest, _ = snapshot(path, byml.write(native))
    owners = {}
    preserve_edits(path, before, chest, {}, owners, "chests")
    native["Actors"][1]["Gyaml"] = "ChangedHeart"
    both, _ = snapshot(path, byml.write(native))
    preserve_edits(path, chest, both, {}, owners, "freestanding")
    native["Actors"][0]["Gyaml"] = "Chest"
    clobbered, _ = snapshot(path, byml.write(native))
    with pytest.raises(AssertionError, match="earlier writer"):
        preserve_edits(path, both, clobbered, {}, owners, "native_rebuild")


def test_serial_event_guards_preserve_the_earlier_continuation():
    path = "Event/EventFlow/Synthetic.bfevfl.zs"
    chart = evfl.Flowchart(
        "Synthetic",
        events=[evfl.SubFlowEvent("Give", "Native", "Grant"), evfl.SubFlowEvent("OldTail", "Native", "Tail")],
        entry_points=[evfl.EntryPoint("Start", 0, [0, 1])],
    )
    before, _ = snapshot(path, evfl.write(evfl.EventFlowFile("Synthetic", chart)))
    chart.events[0].params = {"ActorName": "ChangedReward"}
    chart.events[0].next = 1
    first, _ = snapshot(path, evfl.write(evfl.EventFlowFile("Synthetic", chart)))
    owners = {}
    preserve_edits(path, before, first, {}, owners, "gift")
    chart.events.append(evfl.SubFlowEvent("KeepTime", "Native", "Guard", 1))
    chart.events[0].next = 2
    guarded, graph = snapshot(path, evfl.write(evfl.EventFlowFile("Synthetic", chart)))
    preserve_edits(path, first, guarded, graph, owners, "ocarina")
    # A subsequent writer cannot restore the old reward while keeping the new continuation.
    chart.events[0].params = None
    lost, graph = snapshot(path, evfl.write(evfl.EventFlowFile("Synthetic", chart)))
    with pytest.raises(AssertionError, match="earlier writer"):
        preserve_edits(path, guarded, lost, graph, owners, "native_rebuild")


def test_public_callers_declare_their_external_patch_factories():
    verbs = {"changes", "build", "seed_setup", "seed_changes", "seed_delivery", "patch_step"}
    factories = set()
    for path, expected in CALLER_PRODUCERS.items():
        calls = registered_calls((ROOT / path).read_text(encoding="utf-8"), function=None)
        actual = {name: count for name, count in calls.items() if name.rsplit(".", 1)[-1] in verbs}
        assert actual == expected, ("Audit new external-step factory", path, actual, expected)
        factories.update(actual)
    assert factories == EXTERNAL_FACTORY_WRITERS.keys()
    assert set(EXTERNAL_WRITERS) == set().union(*EXTERNAL_FACTORY_WRITERS.values())


def test_file_witnesses_cover_each_direct_and_derived_output_and_every_shared_peer():
    audited = {writer for writer, _ in FILE_COMPOSITION_TESTS}
    assert set(DERIVED_FILES) <= audited
    producers = set(EXTERNAL_WRITERS).union(*PRODUCER_WRITERS.values())
    assert audited <= producers
    for writer in audited:
        direct = {path for path, owners in FILES.items() if writer in owners} | set(SINGLE_TARGETS.get(writer, ()))
        derived = DERIVED_FILES.get(writer, {})
        assert not direct & derived.keys(), (writer, "derived outputs are not direct factory transforms")
        declared = {path for owner, path in FILE_COMPOSITION_TESTS if owner == writer}
        assert declared == direct | derived.keys(), (writer, declared ^ (direct | derived.keys()))
        for path in sorted(declared):
            peers, witnesses = FILE_COMPOSITION_TESTS[writer, path]
            expected = {derived[path]} if path in derived else set(FILES.get(path, ())) - {writer}
            assert len(peers) == len(set(peers)) and set(peers) == expected, (writer, path, peers, expected)
            assert witnesses, (writer, path, "name a real composition witness")
            for node in witnesses:
                file, function = node.split("::")
                function = function.split("[", 1)[0]
                assert file.startswith("tests/") and function.startswith("test_"), node
                tree = ast.parse((ROOT / file).read_text(encoding="utf-8"))
                assert any(isinstance(entry, ast.FunctionDef) and entry.name == function for entry in tree.body), node
