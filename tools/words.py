"""Two languages for the figures and the page. Every visible sentence is written once as a pair.

    say = the text in the current language; pair("One fact", "Um fato") registers both and returns the English one.

A sentence without its Portuguese twin stops the build, so the page is never half translated."""
import re

current = "en-GB"
_pt: dict[str, str] = {}
_number = re.compile(r"[\d.,/+ ]+(?: ms| s)?")
_plain = re.compile(r"[^A-Za-zÀ-ÿ]*")


def pair(en: str, pt: str) -> str:
    _pt[en] = pt
    return en


def same(text: str) -> str:
    """A name or a code that reads the same in both languages."""
    return pair(text, text)


def say(text: str) -> str:
    if current == "en-GB" or not text.strip() or (_plain.fullmatch(text) and not _number.fullmatch(text)):
        return text
    if text not in _pt and _number.fullmatch(text):
        return text.translate(str.maketrans(",.", ".,"))          # 1.30 is 1,30 in Portuguese
    if text not in _pt:
        raise KeyError(f"no Portuguese for: {text!r}")
    return _pt[text]
