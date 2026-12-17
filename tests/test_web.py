"""The write-up page: every number in it matches results/, and its files and links are in place."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
NUMBER = re.compile(r'<(\w+)[^>]*?\sdata-src="([^"]+)"(?:\s+data-format="(\w+)")?[^>]*>([^<]*)</\1>')
SANDBOX = "https://science-center-recovery.onrender.com/"


def _value(src: str):
    file, _, path = src.partition(":")
    v = json.loads((ROOT / "results" / file).read_text(encoding="utf-8"))
    for key in path.split("/"):
        v = v[int(key)] if isinstance(v, list) else v[key]
    return v


def _text(v, fmt: str | None) -> str:
    if fmt == "pct":
        return f"{round(v * 100)}%"
    if fmt and fmt.isdigit():
        return f"{v:.{int(fmt)}f}"
    return f"{v:,}" if isinstance(v, int) else str(v)


def test_every_number_matches_the_results():
    found = NUMBER.findall(HTML)
    assert len(found) == HTML.count("data-src=") >= 25      # every marked number is checked
    for _, src, fmt, shown in found:
        assert shown == _text(_value(src), fmt or None), src


def test_the_page_files_exist():
    for name in re.findall(r'(?:href|src)="([\w./-]+\.(?:css|js|svg))(?:\?[^"]*)?"', HTML):
        assert (ROOT / "web" / name).exists(), name


def test_links():
    assert HTML.count(SANDBOX) >= 2
    assert "localhost" not in HTML
    assert "https://yurysergeev.github.io/" in HTML
