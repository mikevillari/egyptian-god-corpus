"""One rule for commissioning, checking and displaying modern portraits."""
import re

REFUSES = re.compile(r"^\**\s*(hold|none|not recommended|not yet|no\b)", re.I)


def hold_reason(entry):
    """Return a reason to withhold modern art, or an empty string if eligible."""
    if entry.get("grade") not in ("full", "partial"):
        return "Outside the illustrated grades."
    for line in entry.get("art_notes") or []:
        _, marker, note = line.partition("New art:")
        if marker and REFUSES.match(note.strip()):
            return " ".join(note.split())
    icon = entry.get("iconography", "").replace("*", "").strip()
    if not icon or re.match(r"not (described|stated|recorded)", icon, re.I):
        return icon or "No appearance recorded in this entry."
    return ""
