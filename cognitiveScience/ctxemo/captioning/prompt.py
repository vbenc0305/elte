"""The two captioning prompts and the hash that identifies a captioning setup.

Protocol section 6, item 5: the exact prompt and VLM version are hashed and frozen before the
test split is captioned. `prompt_hash` covers everything that changes the output text: the
prompts, the model id, the generation settings and the way the target is marked.
"""

from __future__ import annotations

import hashlib
import json

PROMPT_VERSION = "v2-pilot"  # bump when the text below changes; the hash catches silent edits too

_RULES = (
    "Use at most two sentences and 40 words, and start directly with the scene (do not begin with "
    "'In the image'). Describe only what is visible; do not guess or speculate (avoid 'appears', 'seems', "
    "'possibly'). Do not mention emotions, feelings, moods, atmosphere or facial expressions "
    "(no words such as happy, sad, angry, worried, playful, intimate, smiling, crying, upset). "
    "Do not guess what anyone thinks or feels."
)

# Variant "target": the target person is marked with a red rectangle.
TARGET_PROMPT = (
    "One person in this image is marked with a red rectangle. Describe the situation that person is in: "
    "where they are, what they are doing, who or what is around them and what is happening. "
    "Do not mention the rectangle. " + _RULES
)

# Variant "person_blind": the target person's box is filled with grey (protocol 6, item 2).
BLIND_PROMPT = (
    "A grey rectangle covers one person in this image. Do not describe that person and do not mention the "
    "rectangle. Describe the situation in the rest of the scene: where it is, what is happening and who or "
    "what is around. " + _RULES
)

PROMPTS = {"target": TARGET_PROMPT, "person_blind": BLIND_PROMPT}
DEFAULT_VARIANTS = ("target",)
GENERATION = {"max_new_tokens": 80, "do_sample": False, "max_side_px": 1024}
TARGET_MARK = {"box_color_rgb": [255, 0, 0], "blind_fill": 127}


def prompt_hash(model_id: str, prompts: dict | None = None, generation: dict | None = None, mark: dict | None = None) -> str:
    """12-hex-digit SHA-256 prefix of the full captioning setup (used in `captions_v<hash>.jsonl`)."""
    payload = {
        "version": PROMPT_VERSION,
        "model_id": model_id,
        "prompts": PROMPTS if prompts is None else prompts,
        "generation": GENERATION if generation is None else generation,
        "mark": TARGET_MARK if mark is None else mark,
    }
    blob = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:12]
