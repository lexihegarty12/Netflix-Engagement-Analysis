import json
from pathlib import Path


path = Path("Notebooks/Model Building/Turnin_Modeling-2.ipynb")
notebook = json.loads(path.read_text(encoding="utf-8"))

replacements = {
    "total Netflix hours viewed during the average report":
        "average Netflix views across available reports",
    "Average hours across all available reports.":
        "Average views across all available reports.",
    'average_hours_viewed=("hours_viewed", "mean")':
        'average_views=("views", "mean")',
    'report_count=("hours_viewed", "count")':
        'report_count=("views", "count")',
    "log of average hours viewed per report":
        "log of average views per report",
    'target_log_average_hours':
        'target_log_average_views',
    'average_hours_viewed':
        'average_views',
    "average-report cumulative-hours target":
        "average-report views target",
    'actual_hours':
        'actual_views',
    'predicted_hours':
        'predicted_views',
    "average hours viewed per report":
        "average views per report",
    "average hours viewed":
        "average views",
}

for cell in notebook["cells"]:
    source = "".join(cell.get("source", []))
    for old, new in replacements.items():
        source = source.replace(old, new)
    cell["source"] = source.splitlines(True)

path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
print(f"Updated target in {path}")
