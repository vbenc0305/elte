"""Emotion / expression lexicon for the caption leakage filter (protocol section 6, item 1).

Two layers, reported separately:
  core : the 26 EMOTIC category names with their inflections and near-synonyms, a list of common
         emotion words, general words ("emotion", "feeling", "mood"), and facial-expression words
         (smile, frown, cry ...). Built in, so the filter runs anywhere.
  nrc  : optional. The NRC Emotion Lexicon (EmoLex) word list, loaded from the file the licence
         gives you (`load_nrc_emolex`). It is large and masks many neutral words, so it is only used
         as a second, stricter rate; it is not shipped here.

The patterns are deliberately conservative (a neutral word such as "engaged in conversation" is masked
too); the report gives the hit rate so the cost is visible.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

# category (canonical EMOTIC name) -> regex alternatives, matched on whole words, case-insensitive
CATEGORY_PATTERNS: dict[str, tuple[str, ...]] = {
    "Affection": (r"affection\w*", r"fond(?:ly|ness)", r"lov(?:e|es|ed|ing|ingly)", r"tender(?:ly|ness)?"),
    "Anger": (r"anger\w*", r"angr(?:y|ily)", r"furious\w*", r"fury", r"rage[sd]?", r"enrag\w*", r"mad", r"irate",
              r"outrag\w*", r"livid", r"hostil\w*"),
    "Annoyance": (r"annoy\w*", r"irritat\w*", r"frustrat\w*", r"bother(?:ed|ing)", r"exasperat\w*"),
    "Anticipation": (r"anticipat\w*", r"expectan\w*", r"eager\w*"),
    "Aversion": (r"aversion", r"avers\w*", r"disgust\w*", r"repuls\w*", r"revolt(?:ed|ing)", r"loath\w*"),
    "Confidence": (r"confident(?:ly)?", r"confidence", r"self-assured", r"assured"),
    "Disapproval": (r"disapprov\w*", r"disdain\w*", r"contempt\w*", r"scorn\w*"),
    "Disconnection": (r"disconnect\w*", r"detach(?:ed|ment)", r"indifferen\w*", r"apath\w*", r"aloof", r"bored\w*",
                      r"boredom", r"uninterested"),
    "Disquietment": (r"disquiet\w*", r"uneas\w*", r"anxi\w*", r"worr\w*", r"nervous\w*", r"tense", r"tension",
                     r"restless\w*", r"apprehens\w*", r"stress(?:ed|ful)", r"troubled", r"concerned"),
    "Doubt/Confusion": (r"doubt\w*", r"confus\w*", r"puzzl\w*", r"perplex\w*", r"bewilder\w*", r"uncertain\w*",
                        r"unsure", r"baffl\w*"),
    "Embarrassment": (r"embarrass\w*", r"ashamed", r"shame\w*", r"humiliat\w*", r"awkward\w*", r"sheepish\w*",
                      r"self-conscious"),
    "Engagement": (r"engag\w*",),
    "Esteem": (r"esteem\w*", r"respect(?:ed|ful|fully|ing)", r"admir\w*", r"proud\w*", r"pride"),
    "Excitement": (r"excit\w*", r"thrill\w*", r"enthusias\w*", r"exhilarat\w*", r"elat(?:ed|ion)"),
    "Fatigue": (r"fatigu\w*", r"tired\w*", r"exhaust\w*", r"weary", r"weari\w*", r"sleepy", r"drowsy"),
    "Fear": (r"fear\w*", r"afraid", r"scare[sd]?", r"scary", r"terrif\w*", r"terror\w*", r"frighten\w*", r"fright\w*",
             r"panic\w*", r"horrif\w*", r"dread\w*"),
    "Happiness": (r"happ(?:y|ily|iness)", r"joy\w*", r"glad\w*", r"cheerful\w*", r"cheery", r"delight\w*", r"merry",
                  r"jolly", r"contented", r"contentment"),
    "Pain": (r"pain(?:s|ed|ful|fully)?", r"hurt\w*", r"ache[sd]?", r"aching", r"agon\w*"),
    "Peace": (r"peace\w*", r"calm\w*", r"serene\w*", r"serenity", r"tranquil\w*", r"relax\w*", r"placid"),
    "Pleasure": (r"pleasure", r"pleased", r"pleasing", r"pleasant\w*", r"enjoy\w*", r"gratif\w*", r"satisf\w*"),
    "Sadness": (r"sad(?:ly|ness|den\w*)?", r"sorrow\w*", r"gloom\w*", r"mourn\w*", r"grie(?:f|ve|ves|ving|ved)",
                r"melanchol\w*", r"depress\w*", r"unhapp\w*", r"miserable", r"heartbr\w*", r"downcast", r"lonel\w*",
                r"tearful"),
    "Sensitivity": (r"sensitiv\w*", r"vulnerab\w*"),
    "Suffering": (r"suffer\w*", r"distress\w*", r"anguish\w*", r"torment\w*", r"misery"),
    "Surprise": (r"surpris\w*", r"astonish\w*", r"amaz\w*", r"shock\w*", r"startl\w*", r"stunned", r"astound\w*"),
    "Sympathy": (r"sympath\w*", r"compassion\w*", r"empath\w*", r"pity", r"piti\w*", r"condol\w*"),
    "Yearning": (r"yearn\w*", r"longing", r"longed", r"nostalg\w*", r"crav\w*", r"wistful\w*"),
}

# common emotion words that are not (inflections of) the 26 names
GENERAL_EMOTION_WORDS: tuple[str, ...] = (
    r"emotion\w*", r"feel(?:s|ing|ings)?", r"felt", r"mood\w*", r"upset", r"jealous\w*", r"envy\w*", r"envious",
    r"guilt\w*", r"hopeful\w*", r"hopeless\w*", r"optimistic", r"pessimistic", r"grumpy", r"irritable", r"relieved",
    r"relief", r"stoic", r"cheerless", r"elated", r"ecstatic", r"overjoyed", r"devastated", r"heartbroken",
    r"disappoint\w*", r"dismay\w*", r"alarm(?:ed|ing)", r"intrigu\w*", r"fascinat\w*", r"curious\w*", r"curiosity",
    r"interested", r"attentive\w*", r"absorbed", r"content", r"gloomy", r"hysteric\w*", r"smug", r"bitter\w*",
    r"playful\w*", r"intimate\w*", r"romantic\w*", r"cozy", r"cosy", r"atmosphere\w*", r"ambien\w*", r"vibe",
)

EXPRESSION_WORDS: tuple[str, ...] = (
    r"smil\w*", r"grin\w*", r"laugh\w*", r"giggl\w*", r"chuckl\w*", r"smirk\w*", r"frown\w*", r"scowl\w*",
    r"glar(?:e|es|ed|ing)", r"grimac\w*", r"sneer\w*", r"cry", r"cries", r"cried", r"crying", r"sob\w*", r"weep\w*",
    r"wept", r"tears?", r"teary", r"expression\w*",
)


@dataclass(frozen=True)
class Hit:
    kind: str    # "category" | "general" | "expression" | "extra"
    label: str   # EMOTIC category name, or the kind for the other groups
    text: str
    start: int
    end: int


def _compile(patterns: tuple[str, ...]) -> re.Pattern:
    return re.compile(r"\b(?:" + "|".join(patterns) + r")\b", re.IGNORECASE)


def load_nrc_emolex(path: str | Path) -> list[str]:
    """Words with at least one association in NRC EmoLex's eight emotions (positive/negative alone are skipped).

    Expects the word-level file `NRC-Emotion-Lexicon-Wordlevel-v0.92.txt`: `word<TAB>emotion<TAB>0|1` per line.
    """
    emotions = {"anger", "anticipation", "disgust", "fear", "joy", "sadness", "surprise", "trust"}
    words: set[str] = set()
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.strip().split("\t")
        if len(parts) == 3 and parts[1] in emotions and parts[2] == "1":
            words.add(parts[0])
    return sorted(words)


class EmotionLexicon:
    """Finds and masks emotion or expression words. `extra_words` (e.g. NRC EmoLex) are matched literally."""

    def __init__(self, extra_words: list[str] | None = None, include_expression: bool = True):
        self._groups: list[tuple[str, str, re.Pattern]] = [
            ("category", cat, _compile(pats)) for cat, pats in CATEGORY_PATTERNS.items()
        ]
        self._groups.append(("general", "general", _compile(GENERAL_EMOTION_WORDS)))
        if include_expression:
            self._groups.append(("expression", "expression", _compile(EXPRESSION_WORDS)))
        if extra_words:
            self._groups.append(("extra", "extra", _compile(tuple(re.escape(w) for w in extra_words))))

    def find(self, text: str) -> list[Hit]:
        raw = [Hit(kind, label, m.group(0), m.start(), m.end())
               for kind, label, rx in self._groups for m in rx.finditer(text)]
        raw.sort(key=lambda h: (h.start, -(h.end - h.start)))
        hits: list[Hit] = []
        for h in raw:  # drop matches that overlap an earlier (longer) one
            if not hits or h.start >= hits[-1].end:
                hits.append(h)
        return hits

    def has_hit(self, text: str) -> bool:
        return bool(self.find(text))

    def mask(self, text: str, token: str = "[MASK]") -> str:
        out, pos = [], 0
        for h in self.find(text):
            out.append(text[pos:h.start])
            out.append(token)
            pos = h.end
        out.append(text[pos:])
        return re.sub(r"\s{2,}", " ", "".join(out)).strip()
