"""Small helpers to write a Power BI semantic model as TMDL text files (PBIP-style)."""
import json, pathlib


def tabs(text):
    """TMDL needs tab indentation: each leading group of 4 spaces becomes one tab."""
    out = []
    for line in text.strip("\n").split("\n"):
        n = len(line) - len(line.lstrip(" "))
        out.append("\t" * (n // 4) + line.lstrip(" "))
    return "\n".join(out) + "\n"


class Model:
    def __init__(self, root, name):
        self.sm = pathlib.Path(root) / f"{name}.SemanticModel"
        self.name = name
        self.tables = []
        self.sm.mkdir(parents=True, exist_ok=True)
        (self.sm / "definition.pbism").write_text(json.dumps({"version": "4.0", "settings": {}}, indent=2) + "\n")

    def write(self, rel, text):
        p = self.sm / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(tabs(text))

    @staticmethod
    def col(name, dtype, fmt=None, summ="none", sort=None, hidden=False, key=False, category=None):
        s = f"\n    column {name}\n        dataType: {dtype}\n"
        if key: s += "        isKey\n"
        if hidden: s += "        isHidden\n"
        if fmt: s += f"        formatString: {fmt}\n"
        if category: s += f"        dataCategory: {category}\n"
        s += f"        summarizeBy: {summ}\n        sourceColumn: {name}\n"
        if sort: s += f"        sortByColumn: {sort}\n"
        return s

    @staticmethod
    def calc_col(name, dtype, fmt=None, sort=None, key=False, hidden=False):
        s = f"\n    column '{name}'\n        dataType: {dtype}\n        isNameInferred\n"
        if key: s += "        isKey\n"
        if hidden: s += "        isHidden\n"
        if fmt: s += f"        formatString: {fmt}\n"
        s += f"        summarizeBy: none\n        sourceColumn: [{name}]\n"
        if sort: s += f"        sortByColumn: '{sort}'\n"
        return s

    @staticmethod
    def csv_partition(name, file, types):
        cols = ", ".join('{"%s", %s}' % (c, t) for c, t in types)
        return f"""
    partition {name} = m
        mode: import
        source =
            let
                Source = Csv.Document(File.Contents(DataFolder & "{file}"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
                Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
                Typed = Table.TransformColumnTypes(Promoted, {{{cols}}}, "en-US")
            in
                Typed
"""

    def csv_table(self, name, file, cols, hidden_cols=(), keys=(), sorts=None, categories=None, formats=None):
        """cols: list of (column, tmdl dtype, m type). Writes tables/<name>.tmdl."""
        sorts, categories, formats = sorts or {}, categories or {}, formats or {}
        body = f"table {name}\n"
        for c, dt, mt in cols:
            body += self.col(c, dt, fmt=formats.get(c), sort=sorts.get(c), hidden=c in hidden_cols, key=c in keys, category=categories.get(c))
        body += self.csv_partition(name, file, [(c, mt) for c, _, mt in cols])
        self.write(f"definition/tables/{name}.tmdl", body)
        self.tables.append(name)

    def calc_table(self, name, dax, columns, table_props=""):
        """columns: list of calc_col strings."""
        body = f"table {name}\n" + table_props + "".join(columns) + f"\n    partition {name} = calculated\n        mode: import\n        source =\n"
        body += "".join("            " + l + "\n" for l in dax.strip("\n").split("\n"))
        self.write(f"definition/tables/{name}.tmdl", body)
        self.tables.append(name)

    def measures_table(self, measures):
        """measures: list of (name, dax, format, folder, description|None)."""
        body = "table _Measures\n    isHidden\n"
        for n, e, f, d, desc in measures:
            if desc: body += f"\n    /// {desc}"
            body += f"\n    measure '{n}' = {e}\n        formatString: {f}\n        displayFolder: {d}\n"
        body += """
    column Dummy
        dataType: int64
        isHidden
        summarizeBy: none
        sourceColumn: Dummy

    partition _Measures = m
        mode: import
        source =
            let
                Source = #table(type table [Dummy = Int64.Type], {})
            in
                Source
"""
        self.write("definition/tables/_Measures.tmdl", body)
        self.tables.append("_Measures")

    def finish(self, relationships, data_folder_placeholder):
        self.write("definition/database.tmdl", f"database {self.name}\n    compatibilityLevel: 1600\n")
        refs = "\n".join(f"ref table {t}" for t in self.tables)
        self.write("definition/model.tmdl", "model Model\n    culture: en-GB\n    defaultPowerBIDataSourceVersion: powerBI_V3\n    sourceQueryCulture: en-GB\n    discourageImplicitMeasures\n\n" + refs + "\n\nref expression DataFolder\n")
        self.write("definition/expressions.tmdl", 'expression DataFolder = "' + data_folder_placeholder + '" meta [IsParameterQuery = true, Type = "Text", IsParameterQueryRequired = true]\n')
        rel = ""
        for name, frm, to in relationships:
            rel += f"relationship {name}\n    fromColumn: {frm}\n    toColumn: {to}\n\n"
        self.write("definition/relationships.tmdl", rel)
