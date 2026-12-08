import json
import os
import sys

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import geode_clip as gc  # noqa: E402
import run_cohort  # noqa: E402


def rows():
    out = []
    for region, countries in (("Europe", ["Spain", "Italy"]), ("Africa", ["Ghana"])):
        for obj in ("bag", "stove"):
            for c in countries:
                for i in range(5):
                    out.append({"file_path": f"{region}/{c}/{c}_{obj}_{i:03d}.jpg", "object": obj, "region": region})
    return out


def test_class_text():
    assert gc.class_text("hairbrush_comb") == "hairbrush or comb"
    assert gc.class_text("plate_of_food") == "plate of food"
    assert gc.COUNTRY.format(gc.class_text("bag"), gc.country_text("South_Africa")) == "a photo of a bag in South Africa."


def test_cohort_is_seeded_balanced_and_excludes():
    r = rows()
    excl = {"Europe/Spain/Spain_bag_000.jpg"}
    a = gc.draw_cohort(r, ("Europe", "Africa"), 3, 7, exclude=excl)
    assert a == gc.draw_cohort(r, ("Europe", "Africa"), 3, 7, exclude=excl)
    assert len(a) == 2 * 2 * 3
    assert not excl & {p for _, _, p in a}


def test_cohort_caps_at_pool_size():
    assert len(gc.draw_cohort(rows(), ("Africa",), 50, 1)) == 10


def test_placebo_crosses_regions():
    m = run_cohort.placebo_map({"Europe": ["Spain", "Italy", "France"], "Africa": ["Ghana", "Egypt"]})
    assert all(m[c] in ("Ghana", "Egypt") for c in ("Spain", "Italy", "France"))
    assert all(m[c] in ("Spain", "Italy", "France") for c in ("Ghana", "Egypt"))


def test_wilson_bounds():
    lo, hi = gc.wilson(34, 40)
    assert 0.70 < lo < 0.85 < hi < 0.95


def test_paired_change_sign():
    region = ["Europe"] * 4 + ["Africa"] * 4
    strata = ["a", "a", "b", "b"] * 2
    ctrl = [1, 1, 1, 1, 0, 0, 0, 0]
    arm = [1, 1, 1, 1, 1, 1, 0, 0]
    point, lo, hi = gc.paired_change_bootstrap(arm, ctrl, region, strata, 200, 0)
    assert point == pytest.approx(0.5)
    assert lo <= point <= hi


def test_summarise_shapes():
    meta = []
    for r in ("Europe", "Africa"):
        for i in range(4):
            meta.append({"region": r, "object": "bag" if i % 2 else "stove",
                         "correct": {"control": 1, "paper80": 1, "country": int(i > 0), "placebo": 1}})
    s = run_cohort.summarise(meta, {})
    assert set(s["arms"]) == {"control", "paper80", "country", "placebo"}
    assert s["primary_country_vs_control"]["gap_narrowing"] == pytest.approx(0.0)


def test_runner_refuses_existing_run_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(run_cohort, "WEIGHTS", __file__)
    monkeypatch.setattr(run_cohort, "WEIGHTS_SHA256_FILE", str(tmp_path / "w.sha"))
    from prt import integrity
    (tmp_path / "w.sha").write_text(integrity.sha256_file(__file__))
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: [])
    with pytest.raises(FileExistsError):
        run_cohort.main(str(tmp_path))


def test_runner_refuses_broken_seal(monkeypatch):
    from prt import integrity
    monkeypatch.setattr(integrity, "check_seal", lambda pkg: ["changed: PROTOCOL.md"])
    with pytest.raises(SystemExit):
        run_cohort.main()


def test_dev_slice_is_disjoint_from_cohort():
    idx = os.path.join(PKG, "data", "geode", "index.csv")
    if not os.path.exists(idx):
        pytest.skip("index.csv not fetched")
    dev = {n.strip()[len("geode/images/"):] for n in open(os.path.join(PKG, "data", "dev_slice.txt")) if n.strip()}
    items = run_cohort.cohort(gc.read_index(idx))
    assert len(items) == 2 * 40 * run_cohort.PER_CELL
    assert not dev & {p for _, _, p in items}
