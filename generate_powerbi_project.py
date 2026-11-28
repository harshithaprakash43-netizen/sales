"""Generate a Power BI Desktop project for the sales analysis dataset."""

from __future__ import annotations

import json
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parent
REPORT_DIR = ROOT / "SalesDashboard.Report"
MODEL_DIR = ROOT / "SalesDashboard.SemanticModel"
TABLE_DIR = MODEL_DIR / "definition" / "tables"


def new_id() -> str:
    return str(uuid.uuid4())


def measure_query(measure_name: str) -> dict[str, object]:
    return {
        "Measure": {
            "Expression": {"SourceRef": {"Source": "s"}},
            "Property": measure_name,
        },
        "Name": f"Sales.{measure_name}",
    }


def column_query(column_name: str) -> dict[str, object]:
    return {
        "Column": {
            "Expression": {"SourceRef": {"Source": "s"}},
            "Property": column_name,
        },
        "Name": f"Sales.{column_name}",
    }


def make_visual(
    visual_type: str,
    x: float,
    y: float,
    width: float,
    height: float,
    projections: dict[str, list[dict[str, object]]],
    selected_items: list[dict[str, object]],
) -> dict[str, object]:
    source = {"Name": "s", "Entity": "Sales", "Type": 0}
    config = {
        "name": uuid.uuid4().hex[:20],
        "layouts": [
            {
                "id": 0,
                "position": {
                    "x": x,
                    "y": y,
                    "z": 0,
                    "width": width,
                    "height": height,
                    "tabOrder": int(y * 10 + x),
                },
            }
        ],
        "singleVisual": {
            "visualType": visual_type,
            "projections": projections,
            "prototypeQuery": {
                "Version": 2,
                "From": [source],
                "Select": selected_items,
            },
            "queryOptions": {"keepProjectionOrder": True},
            "drillFilterOtherVisuals": True,
            "hasDefaultSort": True,
            "objects": {},
            "vcObjects": {},
        },
    }
    return {
        "config": json.dumps(config, separators=(",", ":")),
        "filters": "[]",
        "height": height,
        "width": width,
        "x": x,
        "y": y,
        "z": 0,
    }


def build_report() -> dict[str, object]:
    revenue = measure_query("Total Revenue")
    profit = measure_query("Total Profit")
    margin = measure_query("Profit Margin")
    orders = measure_query("Orders")
    units = measure_query("Units Sold")
    region = column_query("Region")
    category = column_query("Category")
    product = column_query("Product")
    month = column_query("Year Month")
    visuals = [
        make_visual("card", 20, 20, 230, 105, {"Values": [revenue]}, [revenue]),
        make_visual("card", 270, 20, 230, 105, {"Values": [profit]}, [profit]),
        make_visual("card", 520, 20, 230, 105, {"Values": [margin]}, [margin]),
        make_visual("card", 770, 20, 230, 105, {"Values": [orders]}, [orders]),
        make_visual("card", 1020, 20, 230, 105, {"Values": [units]}, [units]),
        make_visual(
            "lineChart",
            20,
            150,
            610,
            250,
            {"Category": [month], "Y": [revenue]},
            [month, revenue],
        ),
        make_visual(
            "clusteredBarChart",
            650,
            150,
            610,
            250,
            {"Category": [region], "Y": [revenue, profit]},
            [region, revenue, profit],
        ),
        make_visual(
            "clusteredColumnChart",
            20,
            420,
            610,
            260,
            {"Category": [category], "Y": [revenue]},
            [category, revenue],
        ),
        make_visual(
            "clusteredBarChart",
            650,
            420,
            610,
            260,
            {"Category": [product], "Y": [units]},
            [product, units],
        ),
    ]
    return {
        "config": json.dumps(
            {"version": "5.43", "activeSectionIndex": 0},
            separators=(",", ":"),
        ),
        "filters": "[]",
        "layoutOptimization": 1,
        "sections": [
            {
                "config": "{}",
                "displayName": "Sales Dashboard",
                "displayOption": 1,
                "filters": "[]",
                "height": 720,
                "name": "ReportSectionSalesOverview",
                "ordinal": 0,
                "visualContainers": visuals,
                "width": 1280,
            }
        ],
    }


def write_project() -> None:
    if not (ROOT / "sales_data.csv").is_file():
        raise FileNotFoundError(f"Dataset not found: {ROOT / 'sales_data.csv'}")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    report_definition = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../SalesDashboard.SemanticModel"}},
    }
    semantic_model_definition = {"version": "4.0", "settings": {"qnaEnabled": False}}
    project_definition = {
        "version": "1.0",
        "artifacts": [{"report": {"path": "SalesDashboard.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (ROOT / "SalesDashboard.pbip").write_text(
        json.dumps(project_definition, indent=2) + "\n", encoding="utf-8"
    )
    (ROOT / ".gitignore").write_text(
        "**/.pbi/localSettings.json\n**/.pbi/cache.abf\n__pycache__/\n",
        encoding="utf-8",
    )
    (REPORT_DIR / "definition.pbir").write_text(
        json.dumps(report_definition, indent=2) + "\n", encoding="utf-8"
    )
    (REPORT_DIR / "report.json").write_text(
        json.dumps(build_report(), indent=2) + "\n", encoding="utf-8"
    )
    (MODEL_DIR / "definition.pbism").write_text(
        json.dumps(semantic_model_definition, indent=2) + "\n", encoding="utf-8"
    )
    (MODEL_DIR / "definition" / "model.tmdl").write_text(
        "\n".join(
            [
                "model Model",
                "\tculture: en-US",
                "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
                "\tref table Sales",
                "",
            ]
        ),
        encoding="utf-8",
    )

    csv_path = str(ROOT / "sales_data.csv").replace('"', '""')
    m_query = "\n".join(
        [
            "let",
            f'    Source = Csv.Document(File.Contents("{csv_path}"), [Delimiter=",", Columns=14, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
            "    PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),",
            "    ChangedTypes = Table.TransformColumnTypes(PromotedHeaders, {",
            '        {"Order_ID", type text}, {"Order_Date", type date},',
            '        {"Customer_ID", type text}, {"Customer_Name", type text},',
            '        {"Product", type text}, {"Category", type text},',
            '        {"Region", type text}, {"City", type text},',
            '        {"Quantity", Int64.Type}, {"Unit_Price", Currency.Type},',
            '        {"Sales", Currency.Type}, {"Cost", Currency.Type},',
            '        {"Profit", Currency.Type}, {"Payment_Mode", type text}',
            "    }),",
            '    AddedYearMonth = Table.AddColumn(ChangedTypes, "Year Month", each Date.ToText([Order_Date], "yyyy-MM"), type text)',
            "in",
            "    AddedYearMonth",
        ]
    )
    columns = [
        ("Order_ID", "string", "none", None),
        ("Order_Date", "dateTime", "none", "Short Date"),
        ("Customer_ID", "string", "none", None),
        ("Customer_Name", "string", "none", None),
        ("Product", "string", "none", None),
        ("Category", "string", "none", None),
        ("Region", "string", "none", None),
        ("City", "string", "none", None),
        ("Quantity", "int64", "sum", "#,##0"),
        ("Unit_Price", "decimal", "sum", "$#,##0.00"),
        ("Sales", "decimal", "sum", "$#,##0.00"),
        ("Cost", "decimal", "sum", "$#,##0.00"),
        ("Profit", "decimal", "sum", "$#,##0.00"),
        ("Payment_Mode", "string", "none", None),
        ("Year Month", "string", "none", None),
    ]
    table_lines = [
        "table Sales",
        f"\tlineageTag: {new_id()}",
        "",
        "\tmeasure 'Total Revenue' = SUM(Sales[Sales])",
        '\t\tformatString: $#,##0.00',
        f"\t\tlineageTag: {new_id()}",
        "",
        "\tmeasure 'Total Profit' = SUM(Sales[Profit])",
        '\t\tformatString: $#,##0.00',
        f"\t\tlineageTag: {new_id()}",
        "",
        "\tmeasure 'Profit Margin' = DIVIDE([Total Profit], [Total Revenue])",
        '\t\tformatString: 0.00%',
        f"\t\tlineageTag: {new_id()}",
        "",
        "\tmeasure Orders = DISTINCTCOUNT(Sales[Order_ID])",
        '\t\tformatString: #,##0',
        f"\t\tlineageTag: {new_id()}",
        "",
        "\tmeasure 'Average Order Value' = DIVIDE([Total Revenue], [Orders])",
        '\t\tformatString: $#,##0.00',
        f"\t\tlineageTag: {new_id()}",
        "",
        "\tmeasure 'Units Sold' = SUM(Sales[Quantity])",
        '\t\tformatString: #,##0',
        f"\t\tlineageTag: {new_id()}",
        "",
    ]
    for column_name, data_type, summarize_by, format_string in columns:
        table_lines.extend(
            [
                f"\tcolumn '{column_name}'",
                f"\t\tdataType: {data_type}",
                f"\t\tlineageTag: {new_id()}",
                f"\t\tsummarizeBy: {summarize_by}",
                f"\t\tsourceColumn: {column_name}",
            ]
        )
        if format_string is not None:
            table_lines.insert(len(table_lines) - 2, f"\t\tformatString: {format_string}")
        table_lines.extend(["", f"\t\tannotation SummarizationSetBy = Automatic", ""])
    table_lines.extend(
        [
            "\tpartition Sales = m",
            "\t\tmode: import",
            "\t\tsource =",
            *[f"\t\t\t{line}" if line else "" for line in m_query.splitlines()],
            "",
        ]
    )
    (TABLE_DIR / "Sales.tmdl").write_text("\n".join(table_lines), encoding="utf-8")

    print(f"Generated Power BI project: {ROOT / 'SalesDashboard.pbip'}")


if __name__ == "__main__":
    write_project()
