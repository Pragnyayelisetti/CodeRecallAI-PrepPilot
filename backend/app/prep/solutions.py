"""Load only the authored reference bank. No network calls or user code execution."""

from functools import lru_cache
from pathlib import Path
import json, gzip
from .catalog import EXERCISES, LANGUAGES


@lru_cache(maxsize=1)
def _bank():
    with gzip.open(
        Path(__file__).with_name("solutions.json.gz"), "rt", encoding="utf-8"
    ) as reader:
        return json.load(reader)


def solution_for(key, language):
    if language not in LANGUAGES:
        raise KeyError(language)
    if language == "JavaScript":
        return EXERCISES[key]["code"]
    return _bank()[key][language]
