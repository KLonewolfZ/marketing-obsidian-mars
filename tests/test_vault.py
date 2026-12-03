"""Checks that the Obsidian files in this repo are valid and consistent."""
import datetime as dt
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parent.parent
CUSTOMERS = ROOT / "ลูกค้า" / "รายชื่อ"
PLAN_NOTES = ROOT / "แผนการตลาด" / "หัวข้อ"
CANVAS_SIDES = {"top", "right", "bottom", "left"}
CANVAS_ENDS = {"none", "arrow"}
NODE_TYPES = {"text", "file", "link", "group"}


def frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path.name}: missing frontmatter"
    block = text.split("---\n", 2)[1]
    data = yaml.safe_load(block)
    assert isinstance(data, dict), f"{path.name}: frontmatter is not a mapping"
    return data


# ---------- Canvas ----------

@pytest.mark.parametrize("path", sorted(ROOT.rglob("*.canvas")), ids=lambda p: str(p.relative_to(ROOT)))
def test_canvas_is_valid(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    nodes, edges = data.get("nodes", []), data.get("edges", [])
    ids = [n["id"] for n in nodes] + [e["id"] for e in edges]
    assert len(ids) == len(set(ids)), "duplicate ids"
    node_ids = {n["id"] for n in nodes}
    for n in nodes:
        for key in ("id", "type", "x", "y", "width", "height"):
            assert key in n, f"node {n.get('id')} missing {key}"
        assert n["type"] in NODE_TYPES
        if n["type"] == "text":
            assert "\\n" not in n["text"], f"node {n['id']} has a literal \\n"
        if n["type"] == "file":
            assert (ROOT / n["file"]).is_file(), f"node {n['id']} points to missing file {n['file']}"
    for e in edges:
        assert e["fromNode"] in node_ids and e["toNode"] in node_ids, f"edge {e['id']} is dangling"
        assert e.get("fromSide", "top") in CANVAS_SIDES and e.get("toSide", "top") in CANVAS_SIDES
        assert e.get("fromEnd", "none") in CANVAS_ENDS and e.get("toEnd", "arrow") in CANVAS_ENDS


# ---------- Bases ----------

@pytest.mark.parametrize("path", sorted(ROOT.rglob("*.base")), ids=lambda p: str(p.relative_to(ROOT)))
def test_base_is_valid(path):
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    formulas = set((data.get("formulas") or {}).keys())
    assert data.get("views"), "no views"
    for view in data["views"]:
        assert view.get("type") in {"table", "cards", "list", "map", "kanban"}
        for prop in view.get("order", []):
            if prop.startswith("formula."):
                assert prop[len("formula."):] in formulas, f"{view['name']}: undefined {prop}"
        for s in view.get("sort", []):
            assert s.get("direction") in {"ASC", "DESC"}
        if view["type"] == "kanban":
            assert view.get("groupBy"), "kanban view needs groupBy"
    for key in (data.get("properties") or {}):
        assert key.startswith(("note.", "file.", "formula.")), f"property key {key} needs a prefix"


# ---------- Markdown notes ----------

@pytest.mark.parametrize("path", sorted(p for p in ROOT.rglob("*.md") if p.name != "README.md" and "Templates" not in p.parts),
                         ids=lambda p: str(p.relative_to(ROOT)))
def test_note_frontmatter_parses(path):
    frontmatter(path)


def test_marketing_plan_links_resolve():
    names = {p.stem for p in PLAN_NOTES.glob("*.md")}
    assert len(names) == 9
    for p in PLAN_NOTES.glob("*.md"):
        for target in re.findall(r"\[\[([^\]|#\\]+)", p.read_text(encoding="utf-8")):
            assert target in names, f"{p.name}: broken link [[{target}]]"


# ---------- Customer notes ----------

def customers():
    return [frontmatter(p) for p in sorted(CUSTOMERS.glob("*.md"))]


def test_customer_counts():
    rows = customers()
    assert len(rows) == 200
    assert sum(r["plan"] == "Free" for r in rows) == 120
    assert sum(r["plan"] == "Paid" for r in rows) == 80


def test_customer_fields():
    for r in customers():
        assert "ลูกค้า" in r["tags"]
        assert r["plan"] in {"Free", "Paid"}
        signup = r["signup_date"]
        assert isinstance(signup, dt.date)
        if r["plan"] == "Paid":
            assert r["package"] in {"Basic", "Pro"}
            assert isinstance(r["monthly_fee"], int) and r["monthly_fee"] > 0
            assert isinstance(r["upgrade_date"], dt.date)
            assert r["upgrade_date"] >= signup, "upgrade before signup"
        else:
            assert "upgrade_date" not in r and "package" not in r


def test_dashboard_data_matches_notes():
    html = (ROOT / "web" / "customer-dashboard.html").read_text(encoding="utf-8")
    m = re.search(r'<script type="text/csv" id="customers-csv">\n(.*?)</script>', html, re.S)
    assert m, "embedded CSV not found"
    lines = m.group(1).strip().split("\n")
    header, body = lines[0].split(","), [dict(zip(lines[0].split(","), l.split(","))) for l in lines[1:]]
    assert header == ["customer", "plan", "package", "monthly_fee", "signup_date", "upgrade_date", "status"]
    notes = {p.stem: frontmatter(p) for p in CUSTOMERS.glob("*.md")}
    assert {r["customer"] for r in body} == set(notes)
    for r in body:
        n = notes[r["customer"]]
        assert r["plan"] == n["plan"]
        assert r["signup_date"] == n["signup_date"].isoformat()
        assert r["upgrade_date"] == (n["upgrade_date"].isoformat() if "upgrade_date" in n else "")
