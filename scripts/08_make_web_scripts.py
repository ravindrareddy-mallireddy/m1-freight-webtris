"""Write the TMDL scripts to paste into the TMDL view of Power BI on the web.

Power BI on the web cannot read local CSVs, so the model reads the Excel workbook built by
07_make_excel.py from OneDrive. This swaps each table's CSV source for that workbook and writes
three scripts, to be applied in this order (one pass fails if it tries everything at once):
  1_tables.tmdl         tables and columns, measures stubbed as 0
  2_measures.tmdl       the real measures
  3_relationships.tmdl  the three relationships
The OneDrive link is read from the environment and is never written to the repo:
  M1_WORKBOOK_URL="https://.../M1_Freight_data.xlsx" python3 scripts/08_make_web_scripts.py OUTDIR
"""
import os, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = os.environ["M1_WORKBOOK_URL"]
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
d = next((ROOT / "powerbi").glob("*.SemanticModel")) / "definition"
ind = lambda t: "".join(("\t" + l if l.strip() else l) for l in t.splitlines(True))

# The fact table is not scripted: Power BI on the web attaches an automatic date table to its date
# column, and replacing the table fails ("must be a target of a variation"). The table as imported
# from the workbook already has the right columns and types, so it is left alone.
tables = ["dim_hour", "dim_site", "dim_date"]
body = []
for f in tables:
    t = (d / "tables" / f"{f}.tmdl").read_text()
    if f != "dim_date":
        types = re.search(r'Typed = Table.TransformColumnTypes\(Promoted, (\{\{.*\}\}), "en-US"\)', t).group(1)
        part = f'''\tpartition {f} = m
\t\tmode: import
\t\tsource =
\t\t\t\tlet
\t\t\t\t\tSource = Excel.Workbook(Web.Contents("{URL}"), null, true),
\t\t\t\t\tNav = Source{{[Item = "{f}", Kind = "Table"]}}[Data],
\t\t\t\t\tTyped = Table.TransformColumnTypes(Nav, {types}, "en-US")
\t\t\t\tin
\t\t\t\t\tTyped
'''
        t = t[: t.index("\tpartition")] + part
    body.append(ind(t.rstrip("\n") + "\n") + "\n")
meas = (d / "tables" / "_Measures.tmdl").read_text()
stub = re.sub(r"(\tmeasure '[^']+' = ).*", r"\g<1>0", meas)
(out / "1_tables.tmdl").write_text("createOrReplace\n\n" + "".join(body) + ind(stub))
(out / "2_measures.tmdl").write_text("createOrReplace\n\n" + ind(meas))
(out / "3_relationships.tmdl").write_text("createOrReplace\n\n" + ind((d / "relationships.tmdl").read_text()))
for f in sorted(out.glob("*.tmdl")):
    print(f.name, len(f.read_text().splitlines()), "lines")
