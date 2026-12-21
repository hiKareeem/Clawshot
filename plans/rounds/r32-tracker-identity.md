# Tracker: checking whether a save fits a seed

A player can open an older Child trade seed without the tracker treating the two trade records as
signs of a different seed. The version warning is separate: this does not turn on automatic check
reads that require the same generator version. A matching layout still cannot prove a seed number.

## How the comparison works

- Compare both the number and names of saved flags above the native baseline
  ([game data, section 19](../03-game-data.md)). An unset flag still occupies a slot.
- The trade patch installs an entire active family's records, even if only one source is shuffled.
  Adult trade also records the start of the claim wait. The first trade implementation in 0.3.13
  installed requested families before the later check for a shuffled source.
- Count moved gifts, mandatory sale and expert gates, one actor for Nothing, one per other player's
  item, and one shared Bomb Bag carrier when the changed chests use it. A native chest drop in an
  older patch plan is not that carrier. Versions before 0.3.13 never used it. For later or unknown
  versions, a Bomb Bag chest without a recorded drop actor leaves the carrier uncertain, just like
  a missing plan. Only a complete pair of carrier records can explain the difference, whether or
  not the remote item event is present. The two actor-history names come from the same pure helper
  as the patch. No change to generated files, settings or patch order is intended.
- The spoiler omits the optional remote item event. It can also lack a chest plan or omit unshuffled
  sales and expert prizes whose admission depends on the game files. When those known additions
  explain the entire difference, the tracker cannot confirm a match. It does not infer a build
  option from the save. An unrelated extra flag or a missing required flag still warns.
- Report a count of missing records rather than internal names: a missing carrier record would
  otherwise name the reward. No game files are needed to read the seed.

## Evidence and limits

[Identity cases](../../tests/test_tracker_identity.py) use invented spoilers and binary saves, including
older versions, a partial trade shuffle, unset flags, a missing or extra record and a same-size
substitution. [Trade cases](../../tests/test_tracker_trade.py) cover collection independently of identity.
No personal seed or save was inspected. No game or app run, dump test or whole-output comparison was
performed for this change. Optional one-minute check: open a previously affected seed with its own
save, switch slots and check that the wrong-seed warning stays absent. A version warning may remain.
