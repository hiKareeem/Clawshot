"""Stable OBS link copy, kept together for player wording review (round 27's approved table)."""

WORDS = {
    "url_label": "OBS Browser Source URL (private)",
    "stability_help": (
        "This link stays the same across restarts, updates and new seeds. Keep Clawshot running and choose the seed "
        "in Tracker."
    ),
    "privacy_help": (
        "Private read-only link. Anyone with it on this computer can view your saved inventory. It cannot control "
        "Clawshot."
    ),
    "restart_help": "If Clawshot doesn't reopen your seed, choose it in Tracker and keep the same OBS URL.",
    "port_label": "OBS port",
    "port_help": "Changing the port changes your OBS URL. Paste the new URL into OBS.",
    "apply_port": "Apply port",
    "invalid_port": "Enter an OBS port from 1024 to 65535.",
    "ready": "OBS link ready.",
    "port_busy": (
        "OBS port {port} is in use. Choose another port, try again after closing the app using it, or use a "
        "temporary link."
    ),
    "bind_error": "OBS could not use port {port}. Choose another port or use a temporary link.",
    "port_busy_working": "OBS port {port} is in use. Your current OBS link still works.",
    "bind_error_working": "OBS could not use port {port}. Your current OBS link still works.",
    "other_owner": (
        "Another Clawshot window is managing the stable OBS link. Use that window, or use a temporary link for this "
        "window."
    ),
    "retry": "Retry OBS link",
    "stable_after_temporary": "Stable OBS link ready. Copy this URL into OBS to replace the temporary link.",
    "temporary_action": "Use temporary link",
    "temporary": (
        "Temporary OBS link: paste it into OBS for this session. It ends when you switch back to the stable link or "
        "close Clawshot."
    ),
    "temporary_error": "A temporary OBS link could not be started. The app tracker still works.",
    "port_saved": "OBS port saved. Copy the new URL into OBS.",
    "reset_action": "Reset OBS link…",
    "reset_title": "Reset OBS link?",
    "reset_confirmation": "This stops your old OBS link from working. Paste the new link into OBS.",
    "reset_confirm": "Reset link",
    "cancel": "Cancel",
    "reset_saved": "OBS link reset. Copy the new URL into OBS.",
    "read_error": (
        "Saved OBS preferences could not be read. The original file has been kept. Reset the link to create new "
        "preferences."
    ),
    "write_error": "OBS preferences could not be saved. No new link was enabled. Try again.",
}


def text(key: str, **values) -> str:
    return WORDS[key].format(**values)
