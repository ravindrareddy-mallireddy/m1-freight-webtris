"""Static checks on the TMDL model (no Power BI engine needed).

Verifies: tab indentation, that CSV-backed tables declare exactly the CSV's columns, that
relationships point at declared columns, and that DAX measures only reference declared
measures, columns and tables. It does NOT prove the model loads in Power BI.

Usage: python3 scripts/05_check_model.py [--clean DIR_WITH_CSVS]
"""
import argparse, csv, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ap = argparse.ArgumentParser()
ap.add_argument("--clean", default=str(ROOT / "data" / "clean"))
args = ap.parse_args()
CLEAN = pathlib.Path(args.clean)
DEF = next((ROOT / "powerbi").glob("*.SemanticModel")) / "definition"
errors, tables = [], {}

for f in sorted((DEF / "tables").glob("*.tmdl")):
    txt = f.read_text()
    for n, line in enumerate(txt.split("\n"), 1):
        if line.startswith(" "):
            errors.append(f"{f.name}:{n} indented with spaces")
    name = re.search(r"^table (\S+)", txt, re.M).group(1)
    cols = {m.strip("'") for m in re.findall(r"^\tcolumn (\S.*?)$", txt, re.M)}
    measures = set(re.findall(r"^\tmeasure '([^']+)'", txt, re.M))
    src = re.search(r'File\.Contents\(DataFolder & "([^"]+)"\)', txt)
    tables[name] = {"cols": cols, "measures": measures, "txt": txt, "csv": src.group(1) if src else None}

for name, t in tables.items():
    if t["csv"] and name != "_Measures":
        p = CLEAN / t["csv"]
        if not p.exists():
            errors.append(f"{name}: expected CSV {p} not found")
            continue
        header = next(csv.reader(open(p, encoding="utf-8-sig")))
        if set(header) != t["cols"]:
            errors.append(f"{name}: model columns {sorted(t['cols'])} != csv {header}")

rel = (DEF / "relationships.tmdl").read_text()
for tb, c in re.findall(r"(?:fromColumn|toColumn): (\w+)\.(\w+)", rel):
    if c not in tables.get(tb, {}).get("cols", set()):
        errors.append(f"relationship references missing {tb}.{c}")

all_measures = {m for t in tables.values() for m in t["measures"]}
for name, t in tables.items():
    for m in re.finditer(r"^\tmeasure '([^']+)' = (.*)$", t["txt"], re.M):
        expr = re.sub(r'"[^"]*"', '""', m.group(2))  # ignore text inside string literals
        for ref in re.findall(r"(?<![\w'\]])\[([^\]]+)\]", expr):
            if ref not in all_measures:
                errors.append(f"measure '{m.group(1)}' references unknown measure [{ref}]")
        for tb, col in re.findall(r"(\w+)\[([^\]]+)\]", expr):
            if tb in tables and col not in tables[tb]["cols"]:
                errors.append(f"measure '{m.group(1)}' references missing column {tb}[{col}]")

print(f"tables: {sorted(tables)}  measures: {len(all_measures)}")
print("OK" if not errors else "\n".join(errors))
sys.exit(1 if errors else 0)
