"""Preset and compatibility copy, kept together for player wording review."""

WORDS = {
    "heading": "Presets",
    "help": "Save your choices to use again after an update. Presets do not include a seed number.",
    "save": "Save these settings…",
    "name": "Preset name",
    "save_help": "Give these settings a name. Defaults and Recommended cannot be replaced.",
    "save_confirm": "Save preset",
    "cancel": "Cancel",
    "name_error": "Use a preset name from 1 to 80 characters.",
    "reserved": "Defaults and Recommended are built-in presets. Choose another name.",
    "saved": "Saved “{name}”.",
    "load": "Load preset “{name}”",
    "loaded": "Loaded “{name}”.",
    "overwrite": "Overwrite",
    "delete": "Delete",
    "overwrite_label": "Overwrite preset “{name}”",
    "delete_label": "Delete preset “{name}”",
    "overwrite_title": "Overwrite preset?",
    "overwrite_help": "Replace “{name}” with the settings shown now?",
    "overwrite_confirm": "Overwrite preset",
    "updated": "Updated “{name}”.",
    "delete_title": "Delete preset?",
    "delete_help": "Delete “{name}”? Your current settings and saved seeds will not change.",
    "delete_confirm": "Delete preset",
    "deleted": "Deleted “{name}”.",
    "missing": "This preset is no longer saved. Choose another preset or save these settings again.",
    "write_error": "Your preset change could not be saved. Your saved presets have not changed. Try again.",
    "read_error": "Some saved presets could not be read. Your other presets and saved folders are still available.",
    "carry": "Use these settings in this version",
    "older_guidance": (
        "These settings were made with Clawshot {version}. Use that version for the same seed, "
        "or choose “Use these settings in this version” to reuse just the settings."
    ),
    "seed_warning": "The same seed number will make a different seed than the old version did.",
    "shared_guidance": "For settings only, open Seed settings and choose “Use these settings in this version”.",
    "carried": "Settings carried over from Clawshot {version}.",
    "report_heading": "Settings carried over",
    "note_heading": "Settings note",
    "lost_heading": "Not carried over",
    "removed": "{setting}: no longer available; ignored.",
    "invalid": "{setting}: {old_value} is no longer allowed; using {default}.",
    "invalid_member": "{setting}: {old_value} is no longer allowed; removed from the selection.",
    "invalid_logic": "{setting}: {old_value} is no longer supported; override removed.",
    "retired": "{setting}: no longer available; using {default}.",
    "renamed_heading": "Renamed",
    "renamed": "{old_setting} → {new_setting}: {value}.",
    "translated": "{setting}: {old_value} → {new_value}.",
    "collision": "{old_setting}: not carried over because {new_setting} is already recorded.",
    "added_heading": "Added since Clawshot {version}",
    "added": "{setting}: {default} (default).",
    "detail": "{setting}: {value}.",
    "on": "On",
    "off": "Off",
    "none": "None",
    "missing_heading": "Not recorded in the source",
    "unknown_defaults": (
        "The original defaults for Clawshot {version} are unknown. Settings not recorded in this string "
        "use this version’s defaults."
    ),
    "clean": "All recorded settings carried over.",
    "conflict_heading": "Some settings need your attention",
    "conflict_help": (
        "Your supported choices are shown below. Fix the settings error before generating or saving a preset."
    ),
    "bad_string": "These settings could not be read. Paste the whole Clawshot settings string.",
    "too_large": "This settings string is too large to load.",
    "dismiss": "Dismiss report",
}


def text(key: str, **values) -> str:
    return WORDS[key].format(**values)
