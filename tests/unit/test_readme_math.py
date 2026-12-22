"""The README writes the model's symbols as mathematics, not as code."""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.unit

ROOT = Path(__file__).resolve().parents[2]
FENCE = re.compile(r"^```.*?^```$", flags=re.DOTALL | re.MULTILINE)
MATH = re.compile(r"\$`[^`\n]+`\$")
CODE = re.compile(r"`[^`\n]+`")
SYMBOL = re.compile(r"[\u0370-\u03ff]|\^t|\b(?:T_f|f_d|d_sep|p_loss)\b")


def readme_without_fences() -> str:
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    return FENCE.sub("", text)


def test_symbols_are_not_code_or_plain_text() -> None:
    text = readme_without_fences()
    assert MATH.search(text)
    outside_math = MATH.sub("", text)
    assert SYMBOL.findall(outside_math) == []


def test_math_delimiters_are_paired() -> None:
    rest = CODE.sub("", MATH.sub("", readme_without_fences()))
    assert "$`" not in rest
    assert "`$" not in rest
