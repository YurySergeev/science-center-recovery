"""Every results file passes the privacy check (a copy of the one the export ran)."""
import json
from pathlib import Path
from checks.privacy import check_bundle

RESULTS = Path(__file__).resolve().parents[1] / "results"


def _bundle() -> dict:
    return {p.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob("*.json"))}


def test_results_pass_the_privacy_check():
    assert check_bundle(_bundle()) == []


def test_the_check_still_catches_a_planted_id():
    bundle = _bundle()
    bundle["overview.json"]["planted"] = {"O0123": 1.0}
    assert check_bundle(bundle)


def test_results_hold_json_only():
    assert {p.suffix for p in RESULTS.iterdir()} == {".json"}


def test_manifest_lists_every_file_of_a_full_export():
    manifest = json.loads((RESULTS / "manifest.json").read_text(encoding="utf-8"))
    assert sorted(manifest["files"]) == sorted(p.name for p in RESULTS.glob("*.json"))
    assert manifest["quick"] is False and manifest["min_group"] == 5
