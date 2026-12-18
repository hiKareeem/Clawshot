"""Run only a finalized receipt's pure pre-grant guard; never simulate engine stock commits."""

from clawshot.formats import evfl
from clawshot.patch import bags

ADD = "EventTriggerAddOrRemovePouchContent"


def receipt_prefix(chart, selected, stocks, *, after=None):
    arguments = {
        "ActorName": selected,
        "IsShowNumDisplay": True,
        "IsTreasureBox": True,
        "IsGetInEvent": True,
    }
    strings = {}
    grants = []
    seen = set()
    index = (
        chart.entry_point("GetPouchContent").main_event
        if after is None
        else next(event.next for event in chart.events if event.name == after)
    )
    while index != evfl.NONE:
        assert index not in seen, ("receipt guard cycle", chart.name, index)
        seen.add(index)
        event = chart.events[index]
        params = {
            k: arguments.get(str(v), v) if isinstance(v, evfl.Argument) else v for k, v in (event.params or {}).items()
        }
        actor = chart.actors[event.actor]
        if isinstance(event, evfl.ActionEvent):
            operation = actor.actions[event.action]
            if operation == "EventTriggerSetGameDataString64":
                assert params["GameDataName"] == bags.MESSAGE_TARGET and params["Index"] == -1
                strings[params["GameDataName"]] = params["Value"]
            else:
                assert actor.name == "PouchSystemActor" and operation == ADD, (actor.name, operation, params)
                grants.append(params)
                if params["IsGetEvent"] is True:
                    assert params["Actor"] == selected and params["Num"] == 1, params
                    return grants
                assert params["IsGetEvent"] is False and params["Num"] == 1, params
            index = event.next
        else:
            assert isinstance(event, evfl.SwitchEvent), (chart.name, event)
            query = actor.queries[event.query]
            if query == "EventQueryIsGameDataString64":
                assert params["GameDataName"] in strings, ("target queried before its setter", params)
                result = 0 if strings[params["GameDataName"]] == params["Value"] else 1
            else:
                assert actor.name == "PouchSystemActor" and query == "EventQueryIsExistInPouch", query
                result = 0 if stocks.get(params["Actor"], 0) >= params["Num"] else 1
            index = dict(event.cases)[result]
    raise AssertionError(("receipt ends before the primary grant", chart.name, selected, grants))


def assert_bag_prefix(chart, selected, stocks, *, after=None):
    grants = receipt_prefix(chart, selected, stocks, after=after)
    family = next((tiers for contents, tiers in bags.FAMILIES.values() if selected in contents), ())
    missing = bool(family) and not any(stocks.get(actor, 0) > 0 for actor in family)
    expected = ([family[0]] if missing else []) + [selected]
    assert [params["Actor"] for params in grants] == expected, (selected, stocks, grants)
    assert [params["IsGetEvent"] for params in grants] == ([False] if missing else []) + [True]
    if missing:
        assert grants[0]["IsEquipDIrect"] is False and grants[0]["IsSetMessageTargetActorName"] is False
    return grants
