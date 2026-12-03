"""Cross-component coverage stays with the private delivery draft, not the standalone Claim commit."""

import pytest
from test_trade_claim import receipt_graph, run
from test_trade_claim_dump import assert_receipt_contract

from clawshot.formats import evfl, zsdic
from clawshot.patch import bags, trade_claim, trade_hatch, trade_timing


def test_claim_receipt_does_not_reset_coowned_running_deliveries():
    document, commits = receipt_graph(2)
    data = evfl.write(document)
    data = trade_hatch.receipt_transform(document.name, commits)(data)
    data = trade_timing.receipt_transform(document.name, commits)(data)
    document = evfl.read(trade_claim.receipt_transform(document.name, commits)(data))
    fields = {
        item.field(state): value
        for item in trade_timing.TIMED_ITEMS
        for state, value in (("Licensed", True), ("Active", True), ("Expired", False), ("Remaining", 8012.125))
    }
    stock = {item.actor: 1 for item in trade_timing.TIMED_ITEMS}
    actual_stock, actual, effects = run(document, stock=stock, fields=fields, now=0, succeeds=(False, True))
    assert actual_stock == stock | {trade_claim.CLAIM: 1}
    assert actual == fields | {trade_claim.TIMESTAMP: 0, trade_claim.STARTED: True}
    assert effects == ["stamp", trade_claim.STARTED, "Continue"]


@pytest.mark.dump
@pytest.mark.parametrize("flow", tuple(trade_hatch.COMMITS))
def test_claim_receipts_compose_after_native_bag_hatch_and_timed_commits(romfs, flow):
    dictionaries = zsdic.Dictionaries.from_romfs(romfs)
    changes = trade_claim.build(romfs)
    path = next(path for path in changes if path.rsplit("/", 1)[-1].startswith(flow + "."))
    raw = dictionaries.decompress(path, (romfs / path).read_bytes())
    compiler = bags.transform if flow == bags.FLOW else bags.handover_transform
    raw = compiler(raw)
    raw = trade_hatch.receipt_transform(flow, trade_hatch.COMMITS[flow])(raw)
    raw = trade_timing.receipt_transform(flow, trade_hatch.COMMITS[flow])(raw)
    before = evfl.read(raw).flowchart
    after = evfl.read(changes[path](raw)).flowchart
    assert_receipt_contract(before, after)
