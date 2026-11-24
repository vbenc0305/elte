from __future__ import annotations

from typing import Any


def wrong_submission(q: dict[str, Any]) -> dict[str, Any]:
    """A submission that is readable but definitely incorrect."""
    t, a = q["type"], q.get("answer") or {}
    if t == "multiple_choice":
        return {"index": (a["index"] + 1) % len(q["choices"])}
    if t == "true_false":
        return {"value": not a["value"], "justification": "A deliberately wrong justification."}
    if t == "numeric":
        return {"text": "987654"}
    if t == "expression":
        return {"text": "x + 987654"}
    if t in ("matrix", "vector"):
        return {"matrix": [["987654"]]}
    if t == "number_list":
        return {"text": "987654"}
    if t == "fill_blank":
        return {"blanks": ["zzzz"] * len(a["blanks"])}
    if t == "proof":
        return {"text": "A deliberately incomplete attempt at the argument.", "checked": [False] * len(a["criteria"])}
    if t == "multi_step":
        return {"answers": [wrong_submission(s) for s in q["steps"]]}
    raise ValueError(t)
