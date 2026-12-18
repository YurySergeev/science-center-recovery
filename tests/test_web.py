"""The write-up pages: every number in them matches results/, and their files and links are in place."""
import json
import re
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
PAGES = ["index.html", "story/index.html"]
NUMBER = re.compile(r'<(\w+)[^>]*?\sdata-src="([^"]+)"(?:\s+data-format="(\w+)")?[^>]*>([^<]*)</\1>')
SANDBOX = "https://science-center-recovery.onrender.com/"


def _html(page: str) -> str:
    return (WEB / page).read_text(encoding="utf-8")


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


@pytest.mark.parametrize("page", PAGES)
def test_every_number_matches_the_results(page):
    html = _html(page)
    found = NUMBER.findall(html)
    assert len(found) == html.count("data-src=") >= 10      # every marked number is checked
    for _, src, fmt, shown in found:
        assert shown == _text(_value(src), fmt or None), src


@pytest.mark.parametrize("page", PAGES)
def test_the_page_files_exist(page):
    html = _html(page)
    for name in re.findall(r'(?:href|src)="([\w./-]+\.(?:css|js|svg))(?:\?[^"]*)?"', html):
        assert ((WEB / page).parent / name).resolve().exists(), name


@pytest.mark.parametrize("page", PAGES)
def test_links(page):
    html = _html(page)
    assert SANDBOX in html
    assert "localhost" not in html
    assert "https://yurysergeev.github.io/" in html


def test_the_pages_link_each_other():
    assert 'href="story/"' in _html("index.html")
    assert 'href="../"' in _html("story/index.html")


def test_story_names_no_organization():
    """The story talks about the data's problems; it must not name the organizations they were in."""
    text = _html("story/index.html").lower()
    for word in ["cosmocaixa", "mosac", "carnegie", "kamin", "cosmosphere", "aquatika", "explora", "houston",
                 "boston", "great lakes", "glsc", "o0"]:
        assert word not in text, word
