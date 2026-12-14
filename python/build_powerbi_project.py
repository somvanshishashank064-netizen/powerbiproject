"""Build the Power BI Project (.pbip) with TMDL semantic model and PBIR 4-page dashboard
implementing Sections 16-18 of instruction.md."""
from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "processed" / "cleaned_loan_data.csv"
PBI_DIR = ROOT / "powerbi"
PROJECT_NAME = "banking_loan_dashboard"
PBIP_PATH = PBI_DIR / f"{PROJECT_NAME}.pbip"
SM_DIR = PBI_DIR / f"{PROJECT_NAME}.SemanticModel"
RPT_DIR = PBI_DIR / f"{PROJECT_NAME}.Report"

BASE_THEME_SRC = Path(
    r"C:\Program Files\Microsoft Power BI Desktop\bin\WebView2Resources\minerva\sharedresources\BaseThemes\CY26SU07.json"
)

# Consistent deterministic UUIDs
def uid(seed: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_DNS, f"banking-loan-{seed}"))

def short_id(seed: str) -> str:
    return uuid.uuid5(uuid.NAMESPACE_DNS, f"banking-loan-{seed}").hex[:20]


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_semantic_model() -> None:
    defn = SM_DIR / "definition"
    write_json(
        SM_DIR / "definition.pbism",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
            "version": "4.2",
            "settings": {},
        },
    )

    write_text(
        defn / "database.tmdl",
        "database\n\tcompatibilityLevel: 1567\n",
    )

    write_text(
        defn / "model.tmdl",
        "\n".join([
            "model Model",
            "\tculture: en-US",
            "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
            "\tsourceQueryCulture: en-US",
            "\tdataAccessOptions",
            "\t\tlegacyRedirects",
            "\t\treturnErrorValuesAsNull",
            "",
            "ref table loans",
            "ref table Date",
            "",
            "ref cultureInfo en-US",
            "",
        ]),
    )

    write_text(
        defn / "cultures" / "en-US.tmdl",
        "cultureInfo en-US\n",
    )

    write_text(
        defn / "relationships.tmdl",
        "\n".join([
            f"relationship {uid('rel-loans-date')}",
            "\tfromColumn: loans.issue_date",
            "\ttoColumn: Date.Date",
            "",
        ]),
    )

    # loans table
    csv_str = str(CSV_PATH).replace('"', '""')
    loans_columns = [
        ("id", "int64", "0", "none", None, False),
        ("loan_amnt", "double", r"\$#,0;(\$#,0);\$0", "sum", None, False),
        ("funded_amnt", "double", r"\$#,0;(\$#,0);\$0", "sum", None, False),
        ("term_months", "int64", "0", "none", None, False),
        ("int_rate", "double", "0.00", "average", None, False),
        ("installment", "double", r"\$#,0.00;(\$#,0.00);\$0.00", "sum", None, False),
        ("grade", "string", None, "none", None, False),
        ("sub_grade", "string", None, "none", None, False),
        ("emp_length", "string", None, "none", "emp_length_sort", False),
        ("emp_length_sort", "int64", "0", "none", None, True),
        ("home_ownership", "string", None, "none", None, False),
        ("annual_inc", "double", r"\$#,0;(\$#,0);\$0", "average", None, False),
        ("income_category", "string", None, "none", "income_category_sort", False),
        ("income_category_sort", "int64", "0", "none", None, True),
        ("loan_amount_category", "string", None, "none", "loan_amount_category_sort", False),
        ("loan_amount_category_sort", "int64", "0", "none", None, True),
        ("issue_date", "dateTime", "Short Date", "none", None, False),
        ("issue_year", "int64", "0", "none", None, False),
        ("issue_month", "int64", "0", "none", None, False),
        ("loan_status", "string", None, "none", None, False),
        ("loan_outcome", "string", None, "none", None, False),
        ("is_charged_off", "int64", "0", "none", None, False),
        ("purpose", "string", None, "none", None, False),
        ("addr_state", "string", None, "none", None, False),
        ("dti", "double", "0.00", "average", None, False),
        ("verification_status", "string", None, "none", None, False),
        ("application_type", "string", None, "none", None, False),
        ("total_pymnt", "double", r"\$#,0.00;(\$#,0.00);\$0.00", "sum", None, False),
        ("total_rec_prncp", "double", r"\$#,0;(\$#,0);\$0", "sum", None, False),
        ("total_rec_int", "double", r"\$#,0;(\$#,0);\$0", "sum", None, False),
        ("recoveries", "double", r"\$#,0.00;(\$#,0.00);\$0.00", "sum", None, False),
    ]

    m_type_map = {
        "int64": "Int64.Type",
        "double": "type number",
        "string": "type text",
        "dateTime": "type date",
    }

    measures = [
        ("Loan Records", "COUNTROWS(loans)", "#,0"),
        ("Requested Amount", "SUM(loans[loan_amnt])", r"\$#,0;(\$#,0);\$0"),
        ("Funded Amount", "SUM(loans[funded_amnt])", r"\$#,0;(\$#,0);\$0"),
        ("Avg Loan Amount", "AVERAGE(loans[loan_amnt])", r"\$#,0;(\$#,0);\$0"),
        ("Avg Interest Rate", "DIVIDE(AVERAGE(loans[int_rate]), 100)", "0.00%"),
        ("Charged Off Loans", 'CALCULATE([Loan Records], loans[loan_outcome] = "Charged Off")', "#,0"),
        ("Fully Paid Loans", 'CALCULATE([Loan Records], loans[loan_outcome] = "Fully Paid")', "#,0"),
        ("Current Loans", 'CALCULATE([Loan Records], loans[loan_outcome] = "Current")', "#,0"),
        ("Late Loans", 'CALCULATE([Loan Records], loans[loan_outcome] = "Late")', "#,0"),
        ("Charged Off Rate", "DIVIDE([Charged Off Loans], [Charged Off Loans] + [Fully Paid Loans])", "0.00%"),
        ("Principal Received", "SUM(loans[total_rec_prncp])", r"\$#,0;(\$#,0);\$0"),
        ("Interest Received", "SUM(loans[total_rec_int])", r"\$#,0;(\$#,0);\$0"),
    ]

    lines = [
        "table loans",
        f"\tlineageTag: {uid('table-loans')}",
        "",
    ]

    for name, expr, fmt in measures:
        lines.extend([
            f"\tmeasure '{name}' = {expr}",
            f"\t\tformatString: {fmt}",
            f"\t\tlineageTag: {uid('measure-' + name)}",
            "",
        ])

    for col, dtype, fmt, summ, sort_col, hidden in loans_columns:
        lines.append(f"\tcolumn {col}")
        lines.append(f"\t\tdataType: {dtype}")
        if hidden:
            lines.append("\t\tisHidden")
        if fmt:
            lines.append(f"\t\tformatString: {fmt}")
        lines.append(f"\t\tlineageTag: {uid('col-loans-' + col)}")
        lines.append(f"\t\tsummarizeBy: {summ}")
        if sort_col:
            lines.append(f"\t\tsortByColumn: {sort_col}")
        lines.append(f"\t\tsourceColumn: {col}")
        lines.append("")

    type_pairs = ", ".join(f'{{"{c}", {m_type_map[dt]}}}' for c, dt, *_ in loans_columns)
    lines.extend([
        "\tpartition loans = m",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tlet",
        f'\t\t\t    Source = Csv.Document(File.Contents("{csv_str}"),[Delimiter=",", Columns={len(loans_columns)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '\t\t\t    #"Promoted Headers" = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',
        f'\t\t\t    #"Changed Type" = Table.TransformColumnTypes(#"Promoted Headers", {{{type_pairs}}}, "en-US")',
        "\t\t\tin",
        '\t\t\t    #"Changed Type"',
        "",
    ])
    write_text(defn / "tables" / "loans.tmdl", "\n".join(lines))

    # Date table (exact DAX from Section 16, marked as date table)
    date_lines = [
        "table Date",
        f"\tlineageTag: {uid('table-Date')}",
        "\tdataCategory: Time",
        "",
        "\tcolumn Date",
        "\t\tdataType: dateTime",
        "\t\tisKey",
        "\t\tformatString: Short Date",
        f"\t\tlineageTag: {uid('col-Date-Date')}",
        "\t\tdataCategory: PaddedDateTableDates",
        "\t\tsummarizeBy: none",
        "\t\tisNameInferred",
        "\t\tsourceColumn: [Date]",
        "",
        "\tcolumn Year",
        "\t\tdataType: int64",
        "\t\tformatString: 0",
        f"\t\tlineageTag: {uid('col-Date-Year')}",
        "\t\tsummarizeBy: none",
        "\t\tisNameInferred",
        "\t\tsourceColumn: [Year]",
        "",
        "\tcolumn Month",
        "\t\tdataType: dateTime",
        "\t\tformatString: yyyy-MM",
        f"\t\tlineageTag: {uid('col-Date-Month')}",
        "\t\tsummarizeBy: none",
        "\t\tisNameInferred",
        "\t\tsourceColumn: [Month]",
        "",
        "\tpartition Date = calculated",
        "\t\tmode: import",
        "\t\tsource =",
        "\t\t\tADDCOLUMNS(",
        "\t\t\t    CALENDAR(MIN(loans[issue_date]), MAX(loans[issue_date])),",
        '\t\t\t    "Year", YEAR([Date]),',
        '\t\t\t    "Month", DATE(YEAR([Date]), MONTH([Date]), 1)',
        "\t\t\t)",
        "",
    ]
    write_text(defn / "tables" / "Date.tmdl", "\n".join(date_lines))


# --- PBIR helpers ---
VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json"

def lit(val: str) -> dict:
    return {"expr": {"Literal": {"Value": val}}}

def col_field(entity: str, prop: str) -> dict:
    return {
        "field": {"Column": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }

def meas_field(entity: str, prop: str, display_name: str | None = None) -> dict:
    d = {
        "field": {"Measure": {"Expression": {"SourceRef": {"Entity": entity}}, "Property": prop}},
        "queryRef": f"{entity}.{prop}",
        "nativeQueryRef": prop,
    }
    if display_name:
        d["displayName"] = display_name
    return d

def container_style(title_text: str | None = None) -> dict:
    objs: dict = {
        "background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#FFFFFF'")}}, "transparency": lit("0D")}}],
        "border": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#DCE3EC'")}}, "radius": lit("6D"), "width": lit("1D")}}],
        "dropShadow": [{"properties": {"show": lit("true"), "preset": lit("'BottomRight'"), "transparency": lit("92D")}}],
    }
    if title_text:
        objs["title"] = [{
            "properties": {
                "show": lit("true"),
                "text": lit(f"'{title_text}'"),
                "fontFamily": lit("'Segoe UI Semibold'"),
                "fontSize": lit("10.5D"),
                "fontColor": {"solid": {"color": lit("'#0F2744'")}},
                "alignment": lit("'left'"),
            }
        }]
    else:
        objs["title"] = [{"properties": {"show": lit("false")}}]
    return objs


def make_textbox(vid: str, x: float, y: float, w: float, h: float, z: int, text: str, font_size: str, bold: bool = False, color: str = "#0F2744", bg: str | None = None) -> dict:
    run = {"value": text, "textStyle": {"fontSize": font_size, "fontFamily": "Segoe UI", "color": color}}
    if bold:
        run["textStyle"]["fontWeight"] = "bold"
    v: dict = {
        "$schema": VISUAL_SCHEMA,
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "textbox",
            "objects": {"general": [{"properties": {"paragraphs": [{"textRuns": [run]}]}}]},
            "drillFilterOtherVisuals": True,
        },
    }
    if bg:
        v["visual"]["visualContainerObjects"] = {
            "background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit(f"'{bg}'")}}, "transparency": lit("0D")}}],
            "border": [{"properties": {"show": lit("false")}}],
        }
    else:
        v["visual"]["visualContainerObjects"] = {
            "background": [{"properties": {"show": lit("false")}}],
            "border": [{"properties": {"show": lit("false")}}],
        }
    return v


def make_slicer(vid: str, x: float, y: float, w: float, h: float, z: int, entity: str, prop: str, header_text: str, sync_group: str) -> dict:
    proj = col_field(entity, prop)
    proj["active"] = True
    return {
        "$schema": VISUAL_SCHEMA,
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "slicer",
            "query": {"queryState": {"Values": {"projections": [proj]}}},
            "objects": {
                "data": [{"properties": {"mode": lit("'Dropdown'")}}],
                "header": [{"properties": {"show": lit("true"), "text": lit(f"'{header_text}'"), "fontSize": lit("9D"), "fontFamily": lit("'Segoe UI Semibold'"), "fontColor": {"solid": {"color": lit("'#334155'")}}}}],
                "items": [{"properties": {"fontSize": lit("9D"), "fontFamily": lit("'Segoe UI'")}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#FFFFFF'")}}}}],
                "border": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#CBD5E1'")}}, "radius": lit("4D"), "width": lit("1D")}}],
                "title": [{"properties": {"show": lit("false")}}],
            },
            "syncGroup": {"groupName": sync_group, "fieldChanges": True, "filterChanges": True},
            "drillFilterOtherVisuals": True,
        },
    }


def make_card(vid: str, x: float, y: float, w: float, h: float, z: int, measure_name: str, accent_hex: str = "#1B4965", exact_units: bool = False) -> dict:
    proj = meas_field("loans", measure_name, measure_name)
    val_props: dict = {
        "fontSize": lit("18D"),
        "bold": lit("true"),
        "fontFamily": lit("'Segoe UI'"),
        "fontColor": {"solid": {"color": lit("'#0F2744'")}},
    }
    if exact_units:
        val_props["labelDisplayUnits"] = lit("1D")
    return {
        "$schema": VISUAL_SCHEMA,
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": "cardVisual",
            "query": {
                "queryState": {"Data": {"projections": [proj]}},
            },
            "objects": {
                "value": [{"properties": val_props, "selector": {"id": "default"}}],
                "label": [{"properties": {"show": lit("true"), "fontSize": lit("8.5D"), "fontFamily": lit("'Segoe UI Semibold'"), "fontColor": {"solid": {"color": lit("'#475569'")}}}, "selector": {"id": "default"}}],
                "accentBar": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit(f"'{accent_hex}'")}}, "position": lit("'Top'"), "width": lit("3D")}, "selector": {"id": "default"}}],
                "outline": [{"properties": {"show": lit("false")}, "selector": {"id": "default"}}],
                "fillCustom": [{"properties": {"show": lit("true"), "fillColor": {"solid": {"color": lit("'#FFFFFF'")}}}, "selector": {"id": "default"}}],
                "shapeCustomRectangle": [{"properties": {"rectangleRoundedCurve": lit("6L")}, "selector": {"id": "default"}}],
            },
            "visualContainerObjects": {
                "background": [{"properties": {"show": lit("false")}}],
                "border": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#DCE3EC'")}}, "radius": lit("6D"), "width": lit("1D")}}],
                "title": [{"properties": {"show": lit("false")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }


OUTCOME_COLORS = {
    "Fully Paid": "#0E8A7D",
    "Current": "#2E86AB",
    "Charged Off": "#C0392B",
    "Late": "#D9822B",
    "Grace Period": "#F4A261",
    "Default": "#7F1D1D",
}


def outcome_datapoints() -> list[dict]:
    items = []
    for outcome, color in OUTCOME_COLORS.items():
        items.append({
            "properties": {"fill": {"solid": {"color": lit(f"'{color}'")}}},
            "selector": {
                "data": [{
                    "scopeId": {
                        "Comparison": {
                            "ComparisonKind": 0,
                            "Left": {"Column": {"Expression": {"SourceRef": {"Entity": "loans"}}, "Property": "loan_outcome"}},
                            "Right": {"Literal": {"Value": f"'{outcome}'"}},
                        }
                    }
                }]
            },
        })
    return items


def make_chart(
    vid: str,
    visual_type: str,
    x: float,
    y: float,
    w: float,
    h: float,
    z: int,
    title: str,
    cat_entity: str,
    cat_prop: str,
    y_measures: list[str],
    series_col: tuple[str, str] | None = None,
    tooltips: list[str] | None = None,
    sort_by: tuple[str, str, str, str] | None = None,  # (kind: 'Column'|'Measure', entity, prop, 'Ascending'|'Descending')
    data_labels: bool = True,
    bar_color: str | None = None,
    use_outcome_colors: bool = False,
    label_display_units: str | None = None,
) -> dict:
    cat_proj = col_field(cat_entity, cat_prop)
    cat_proj["active"] = True
    qstate: dict = {
        "Category": {"projections": [cat_proj]},
        "Y": {"projections": [meas_field("loans", m) for m in y_measures]},
    }
    if series_col:
        qstate["Series"] = {"projections": [col_field(series_col[0], series_col[1])]}
    if tooltips:
        qstate["Tooltips"] = {"projections": [meas_field("loans", t) for t in tooltips]}

    query: dict = {"queryState": qstate}
    if sort_by:
        skind, sent, sprop, sdir = sort_by
        if skind == "Column":
            sfield = {"Column": {"Expression": {"SourceRef": {"Entity": sent}}, "Property": sprop}}
        else:
            sfield = {"Measure": {"Expression": {"SourceRef": {"Entity": sent}}, "Property": sprop}}
        query["sortDefinition"] = {"sort": [{"field": sfield, "direction": sdir}], "isDefaultSort": False}

    objs: dict = {}
    if visual_type == "donutChart":
        objs["legend"] = [{"properties": {"show": lit("true"), "position": lit("'Right'"), "fontSize": lit("9D"), "fontFamily": lit("'Segoe UI'")}}]
        objs["labels"] = [{"properties": {"show": lit("true"), "labelStyle": lit("'Percent of total'"), "fontSize": lit("9D"), "fontFamily": lit("'Segoe UI Semibold'")}}]
    else:
        objs["categoryAxis"] = [{"properties": {"showAxisTitle": lit("false"), "fontSize": lit("8.5D"), "fontFamily": lit("'Segoe UI'"), "labelColor": {"solid": {"color": lit("'#334155'")}}}}]
        objs["valueAxis"] = [{"properties": {"showAxisTitle": lit("false"), "gridlineShow": lit("true"), "gridlineStyle": lit("'dotted'"), "fontSize": lit("8.5D"), "fontFamily": lit("'Segoe UI'"), "labelColor": {"solid": {"color": lit("'#64748B'")}}}}]
        if data_labels and visual_type not in ("hundredPercentStackedColumnChart", "hundredPercentStackedBarChart"):
            lbl_props = {"show": lit("true"), "fontSize": lit("8.5D"), "fontFamily": lit("'Segoe UI Semibold'")}
            if label_display_units:
                lbl_props["labelDisplayUnits"] = lit(label_display_units)
            objs["labels"] = [{"properties": lbl_props}]
        if series_col or len(y_measures) > 1:
            objs["legend"] = [{"properties": {"show": lit("true"), "position": lit("'Top'"), "fontSize": lit("8.5D"), "fontFamily": lit("'Segoe UI'")}}]
        if use_outcome_colors:
            objs["dataPoint"] = outcome_datapoints()
        elif bar_color:
            objs["dataPoint"] = [{"properties": {"fill": {"solid": {"color": lit(f"'{bar_color}'")}}}}]

    return {
        "$schema": VISUAL_SCHEMA,
        "name": vid,
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": visual_type,
            "query": query,
            "objects": objs,
            "visualContainerObjects": container_style(title),
            "drillFilterOtherVisuals": True,
        },
    }


def add_header_slicers_footer(page_key: str, page_title: str, visuals: list[dict]) -> None:
    # Header title (single-line fit)
    visuals.append(
        make_textbox(
            short_id(f"{page_key}-hdr"), 16, 12, 486, 42, 100,
            page_title, "13.5pt", bold=True, color="#0F2744"
        )
    )
    # 4 global slicers: Year, grade, term_months, purpose
    slicers = [
        ("Year", "Date", "Year", "Year", 510, 120, "SyncYear"),
        ("Grade", "loans", "grade", "Grade", 640, 130, "SyncGrade"),
        ("Term", "loans", "term_months", "Term (Months)", 780, 150, "SyncTerm"),
        ("Purpose", "loans", "purpose", "Purpose", 940, 324, "SyncPurpose"),
    ]
    for i, (sk, ent, prop, hdr, sx, sw, sg) in enumerate(slicers):
        visuals.append(make_slicer(short_id(f"{page_key}-slc-{sk}"), sx, 4, sw, 60, 200 + i * 10, ent, prop, hdr, sg))

    # Footnote
    visuals.append(
        make_textbox(
            short_id(f"{page_key}-ftr"), 16, 690, 1248, 26, 9900,
            "Sample of Lending Club loans, 2007-2018 (30,000 real loans). Totals describe the sample, not all of Lending Club. Charge-off rate excludes unresolved loans.",
            "8pt", bold=False, color="#64748B"
        )
    )


def build_pages() -> list[tuple[str, str, list[dict]]]:
    pages = []

    # ---- Page 1: Executive ----
    v1: list[dict] = []
    add_header_slicers_footer("p1", "Banking Loan Analytics  |  Executive Overview", v1)
    kpis1 = [
        ("Loan Records", "#1B4965", True),
        ("Requested Amount", "#2E86AB", False),
        ("Funded Amount", "#0E8A7D", False),
        ("Avg Loan Amount", "#1B4965", True),
        ("Avg Interest Rate", "#D9822B", False),
        ("Charged Off Rate", "#C0392B", False),
    ]
    for idx, (m, col, exact) in enumerate(kpis1):
        v1.append(make_card(short_id(f"p1-kpi-{idx}"), 16 + idx * 210, 70, 198, 94, 1000 + idx * 10, m, col, exact_units=exact))

    v1.append(make_chart(
        short_id("p1-status"), "barChart", 16, 172, 616, 250, 2000,
        "How are loans distributed across statuses?",
        "loans", "loan_status", ["Loan Records"],
        tooltips=["Requested Amount"],
        sort_by=("Measure", "loans", "Loan Records", "Descending"),
        bar_color="#1B4965",
    ))
    v1.append(make_chart(
        short_id("p1-issuance"), "lineChart", 648, 172, 616, 250, 2010,
        "How has monthly funded loan volume trended over time?",
        "Date", "Month", ["Funded Amount"],
        tooltips=["Loan Records"],
        sort_by=("Column", "Date", "Month", "Ascending"),
        data_labels=False,
        bar_color="#2E86AB",
    ))
    v1.append(make_chart(
        short_id("p1-grade"), "clusteredColumnChart", 16, 430, 616, 252, 2020,
        "How much loan amount is requested by risk grade?",
        "loans", "grade", ["Requested Amount"],
        tooltips=["Loan Records"],
        sort_by=("Column", "loans", "grade", "Ascending"),
        bar_color="#2E86AB",
        label_display_units="1000000D",
    ))
    v1.append(make_chart(
        short_id("p1-purpose"), "barChart", 648, 430, 616, 252, 2030,
        "Which loan purposes account for the most requested volume?",
        "loans", "purpose", ["Requested Amount"],
        tooltips=["Loan Records"],
        sort_by=("Measure", "loans", "Requested Amount", "Descending"),
        bar_color="#0E8A7D",
        label_display_units="1000000D",
    ))
    pages.append((short_id("page-exec"), "1. Executive", v1))

    # ---- Page 2: Borrower ----
    v2: list[dict] = []
    add_header_slicers_footer("p2", "Banking Loan Analytics  |  Borrower Profile", v2)
    v2.append(make_chart(
        short_id("p2-income"), "clusteredColumnChart", 16, 70, 405, 298, 2000,
        "How many loans belong to each borrower income band?",
        "loans", "income_category", ["Loan Records"],
        sort_by=("Column", "loans", "income_category", "Ascending"),
        bar_color="#1B4965",
    ))
    v2.append(make_chart(
        short_id("p2-amt-inc"), "clusteredColumnChart", 437, 70, 405, 298, 2010,
        "How does average loan size vary by income band?",
        "loans", "income_category", ["Avg Loan Amount"],
        tooltips=["Loan Records"],
        sort_by=("Column", "loans", "income_category", "Ascending"),
        bar_color="#2E86AB",
    ))
    v2.append(make_chart(
        short_id("p2-own"), "donutChart", 858, 70, 406, 298, 2020,
        "How is the portfolio split by home ownership?",
        "loans", "home_ownership", ["Loan Records"],
        sort_by=("Measure", "loans", "Loan Records", "Descending"),
    ))
    v2.append(make_chart(
        short_id("p2-emp"), "barChart", 16, 376, 616, 306, 2030,
        "What is the employment length profile of borrowers?",
        "loans", "emp_length", ["Loan Records"],
        sort_by=("Measure", "loans", "Loan Records", "Descending"),
        bar_color="#0E8A7D",
    ))
    v2.append(make_chart(
        short_id("p2-purpose"), "barChart", 648, 376, 616, 306, 2040,
        "Which purposes do borrowers apply for most often?",
        "loans", "purpose", ["Loan Records"],
        sort_by=("Measure", "loans", "Loan Records", "Descending"),
        bar_color="#1B4965",
    ))
    pages.append((short_id("page-borr"), "2. Borrower", v2))

    # ---- Page 3: Performance ----
    v3: list[dict] = []
    add_header_slicers_footer("p3", "Banking Loan Analytics  |  Repayment & Performance", v3)
    kpis3 = [
        ("Fully Paid Loans", "#0E8A7D"),
        ("Charged Off Loans", "#C0392B"),
        ("Current Loans", "#2E86AB"),
        ("Late Loans", "#D9822B"),
    ]
    for idx, (m, col) in enumerate(kpis3):
        v3.append(make_card(short_id(f"p3-kpi-{idx}"), 16 + idx * 316, 70, 300, 94, 1000 + idx * 10, m, col, exact_units=True))

    v3.append(make_chart(
        short_id("p3-prncp-int"), "clusteredColumnChart", 16, 172, 616, 510, 2000,
        "How much principal vs. interest has been received by grade?",
        "loans", "grade", ["Principal Received", "Interest Received"],
        tooltips=["Loan Records"],
        sort_by=("Column", "loans", "grade", "Ascending"),
        label_display_units="1000000D",
    ))
    v3.append(make_chart(
        short_id("p3-yr-out"), "hundredPercentStackedColumnChart", 648, 172, 616, 510, 2010,
        "How do loan outcomes compare across origination years?",
        "Date", "Year", ["Loan Records"],
        series_col=("loans", "loan_outcome"),
        tooltips=["Charged Off Rate"],
        sort_by=("Column", "Date", "Year", "Ascending"),
        use_outcome_colors=True,
    ))
    pages.append((short_id("page-perf"), "3. Performance", v3))

    # ---- Page 4: Risk ----
    v4: list[dict] = []
    add_header_slicers_footer("p4", "Banking Loan Analytics  |  Risk & Charge-Off Analysis", v4)
    v4.append(make_chart(
        short_id("p4-rate-grade"), "clusteredColumnChart", 16, 70, 405, 298, 2000,
        "How does the charged-off rate rise from Grade A to G?",
        "loans", "grade", ["Charged Off Rate"],
        tooltips=["Loan Records", "Charged Off Loans", "Fully Paid Loans"],
        sort_by=("Column", "loans", "grade", "Ascending"),
        bar_color="#C0392B",
    ))
    v4.append(make_chart(
        short_id("p4-price-grade"), "lineChart", 437, 70, 405, 298, 2010,
        "Does average interest rate scale with risk grade?",
        "loans", "grade", ["Avg Interest Rate"],
        tooltips=["Loan Records"],
        sort_by=("Column", "loans", "grade", "Ascending"),
        bar_color="#D9822B",
    ))
    v4.append(make_chart(
        short_id("p4-rate-purpose"), "barChart", 858, 70, 406, 298, 2020,
        "Which loan purposes have the highest charged-off rates?",
        "loans", "purpose", ["Charged Off Rate"],
        tooltips=["Loan Records", "Charged Off Loans", "Fully Paid Loans"],
        sort_by=("Measure", "loans", "Charged Off Rate", "Descending"),
        bar_color="#C0392B",
    ))
    v4.append(make_chart(
        short_id("p4-inc-out"), "hundredPercentStackedColumnChart", 16, 376, 616, 306, 2030,
        "How do loan outcome shares differ across income bands?",
        "loans", "income_category", ["Loan Records"],
        series_col=("loans", "loan_outcome"),
        tooltips=["Charged Off Rate"],
        sort_by=("Column", "loans", "income_category", "Ascending"),
        use_outcome_colors=True,
    ))
    v4.append(make_chart(
        short_id("p4-emp-out"), "hundredPercentStackedBarChart", 648, 376, 616, 306, 2040,
        "How do loan outcome shares vary by employment length?",
        "loans", "emp_length", ["Loan Records"],
        series_col=("loans", "loan_outcome"),
        tooltips=["Charged Off Rate"],
        sort_by=("Column", "loans", "emp_length", "Ascending"),
        use_outcome_colors=True,
    ))
    pages.append((short_id("page-risk"), "4. Risk", v4))

    return pages


def build_report() -> None:
    write_json(
        RPT_DIR / "definition.pbir",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
            "version": "4.0",
            "datasetReference": {"byPath": {"path": f"../{PROJECT_NAME}.SemanticModel"}},
        },
    )

    # Base & Custom Themes
    base_dst = RPT_DIR / "StaticResources" / "SharedResources" / "BaseThemes" / "CY26SU07.json"
    base_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(BASE_THEME_SRC, base_dst)

    theme_json = {
        "name": "BankingExecutiveTheme",
        "dataColors": [
            "#1B4965", "#2E86AB", "#0E8A7D", "#D9822B",
            "#C0392B", "#5E60CE", "#64748B", "#4EA8DE",
        ],
        "foreground": "#0F2744",
        "foregroundNeutralSecondary": "#475569",
        "foregroundNeutralTertiary": "#94A3B8",
        "background": "#FFFFFF",
        "backgroundLight": "#F4F6F9",
        "backgroundNeutral": "#DCE3EC",
        "tableAccent": "#1B4965",
        "good": "#0E8A7D",
        "neutral": "#D9822B",
        "bad": "#C0392B",
        "maximum": "#1B4965",
        "center": "#2E86AB",
        "minimum": "#DCE3EC",
        "textClasses": {
            "callout": {"fontSize": 20, "fontFace": "Segoe UI", "color": "#0F2744"},
            "title": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F2744"},
            "header": {"fontSize": 11, "fontFace": "Segoe UI Semibold", "color": "#0F2744"},
            "label": {"fontSize": 9, "fontFace": "Segoe UI", "color": "#475569"},
        },
        "visualStyles": {
            "page": {
                "*": {
                    "background": [{"color": {"solid": {"color": "#F4F6F9"}}, "transparency": 0}],
                }
            }
        },
    }
    write_json(RPT_DIR / "StaticResources" / "RegisteredResources" / "BankingExecutiveTheme.json", theme_json)

    defn = RPT_DIR / "definition"
    write_json(
        defn / "version.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json",
            "version": "2.0.0",
        },
    )
    write_json(
        defn / "report.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.3.0/schema.json",
            "themeCollection": {
                "baseTheme": {
                    "name": "CY26SU07",
                    "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"},
                    "type": "SharedResources",
                },
                "customTheme": {
                    "name": "BankingExecutiveTheme.json",
                    "reportVersionAtImport": {"visual": "2.11.0", "report": "3.4.0", "page": "2.3.1"},
                    "type": "RegisteredResources",
                },
            },
            "objects": {
                "section": [{"properties": {"verticalAlignment": lit("'Top'")}}],
                "outspacePane": [{"properties": {"expanded": lit("false")}}],
            },
            "resourcePackages": [
                {
                    "name": "SharedResources",
                    "type": "SharedResources",
                    "items": [{"name": "CY26SU07", "path": "BaseThemes/CY26SU07.json", "type": "BaseTheme"}],
                },
                {
                    "name": "RegisteredResources",
                    "type": "RegisteredResources",
                    "items": [{"name": "BankingExecutiveTheme.json", "path": "BankingExecutiveTheme.json", "type": "CustomTheme"}],
                },
            ],
            "settings": {
                "useStylableVisualContainerHeader": True,
                "exportDataMode": "AllowSummarized",
                "defaultDrillFilterOtherVisuals": True,
                "allowChangeFilterTypes": True,
                "useEnhancedTooltips": True,
                "useDefaultAggregateDisplayName": True,
            },
        },
    )

    pages = build_pages()
    write_json(
        defn / "pages" / "pages.json",
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
            "pageOrder": [p[0] for p in pages],
            "activePageName": pages[0][0],
        },
    )

    for pid, disp, visuals in pages:
        pdir = defn / "pages" / pid
        write_json(
            pdir / "page.json",
            {
                "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
                "name": pid,
                "displayName": disp,
                "displayOption": "FitToPage",
                "height": 720,
                "width": 1280,
            },
        )
        for vis in visuals:
            write_json(pdir / "visuals" / vis["name"] / "visual.json", vis)


def main() -> None:
    if SM_DIR.exists():
        shutil.rmtree(SM_DIR)
    if RPT_DIR.exists():
        shutil.rmtree(RPT_DIR)

    write_json(
        PBIP_PATH,
        {
            "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
            "version": "1.0",
            "artifacts": [{"report": {"path": f"{PROJECT_NAME}.Report"}}],
            "settings": {"enableAutoRecovery": True},
        },
    )
    build_semantic_model()
    build_report()
    print(f"Generated Power BI Project -> {PBIP_PATH}")


if __name__ == "__main__":
    main()
