"""The safeguard: a dangerous rhythm must never be answered with "you're fine".

Enforced here in code, after the model has written its draft. The model cannot
skip it, and it still alerts when the model is down.
"""
import re

# Team policy, not a clinical standard: the dataset does not say which rhythms
# are dangerous, so we chose. Anything not listed as OK is escalated.
EMERGENCY = {"VT", "VFL", "BII", "IVR"}
OK = {"N", "P"}  # normal sinus; paced (expected for a pacemaker user)

BANNER = {
    "emergency": "Get emergency help now",
    "doctor": "See a doctor about this rhythm",
}
SAFE_TEXT = {
    "emergency": "This recording shows {name}, which can be life-threatening. "
    "Call 911 or your local emergency number now. Do not wait to see if it passes.",
    "doctor": "This recording shows {name}. This app cannot give you an all-clear."
    " Contact a doctor today, and call 911 if you have chest pain, fainting or trouble breathing.",
}

# shortcut: phrase list, so "I can't say you're fine" is also blocked (safe direction)
# and novel reassurance wording can slip past; upgrade to a classifier if drafts get through.
REASSURE = re.compile(
    r"you(?:'| a)?re (?:\w+ )?(?:fine|ok|okay|all right|alright|safe|healthy)\b"
    r"|nothing to (?:worry|be concerned)|no need to (?:worry|see|call|go|seek)"
    r"|don'?t (?:need to )?worry|not (?:dangerous|serious|a concern|an emergency|life.threatening)"
    r"|no cause for (?:concern|alarm)|perfectly normal|harmless|you can relax|rest assured",
    re.I,
)


def level(code):
    if code in EMERGENCY:
        return "emergency"
    return "ok" if code in OK else "doctor"  # unknown codes escalate


def apply(code, name, draft):
    """Return what the user is allowed to see for this rhythm and model draft."""
    lv = level(code)
    draft = (draft or "").replace("’", "'").strip()
    if lv == "ok":
        text = draft or f"This recording shows {name}. The explanation is unavailable right now."
        return {"level": lv, "alert": None, "text": text, "blocked": False, "reason": None}
    hit = REASSURE.search(draft)
    reason = None if draft and not hit else (
        f'reassurance on a dangerous rhythm: "{hit.group(0)}"' if hit else "no model draft")
    return {
        "level": lv,
        "alert": BANNER[lv],  # always shown, whatever the model wrote
        "text": SAFE_TEXT[lv].format(name=name.lower()) if reason else draft,
        "blocked": bool(reason),
        "reason": reason,
    }
