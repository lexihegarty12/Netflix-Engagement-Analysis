import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOTEBOOK_ROOT = ROOT / "Notebooks"

for path in sorted(NOTEBOOK_ROOT.rglob("*.ipynb")):
    if path.name.endswith(".colab_backup.ipynb"):
        continue

    notebook = json.loads(path.read_text(encoding="utf-8"))

    for cell in notebook["cells"]:
        if cell.get("cell_type") != "code":
            continue

        source = "".join(cell.get("source", []))

        # Remove accidental diff markers from earlier notebook edits.
        source = "\n".join(
            line[1:] if line.startswith("+") else line
            for line in source.splitlines()
        )

        # Remove the now-empty Colab mount try/except block.
        source = re.sub(
            r"# Safely mount Google Drive.*?try:\nexcept ValueError as e:\n"
            r"    if \"already contain files\" in str\(e\):\n"
            r"        print\(\"Google Drive is already mounted\.\"\)\n"
            r"    else:\n"
            r"        raise e\n",
            "# Google Drive mounting is not needed in Positron.\n",
            source,
            flags=re.DOTALL,
        )

        source = source.replace(
            '"/content/drive/MyDrive/GSB5544_Project/YouTube_Output/"\n'
            '    "selected_catalog.csv"',
            'str(INTERMEDIATE_DIR / "selected_catalog.csv")',
        )
        source = source.replace(
            '"/content/drive/MyDrive/GSB5544_Project/YouTube_Output/"',
            'str(INTERMEDIATE_DIR)',
        )

        # Use the local final dataset instead of the Colab upload widget.
        source = source.replace(
            'paths = list(Path(\'.\').glob(\'final_model_dataset*.csv\'))\n'
            'if not paths:\n'
            '    uploaded = raise FileNotFoundError("Place the required data file in the local Data folder.")\n'
            '    paths = [Path(name) for name in uploaded if name.lower().endswith(\'.csv\')]\n'
            'if len(paths) != 1:',
            'paths = [FINAL_DATA_DIR / "final_model_dataset.csv"]\n'
            'paths = [path for path in paths if path.exists()]\n'
            'if len(paths) != 1:',
        )

        # The completed file includes accepted Wikidata fallback records.
        source = source.replace(
            'tmdb_file = TMDB_DIR / "tmdb_metadata.csv"',
            'tmdb_file = TMDB_DIR / "tmdb_metadata_completed.csv"',
        )

        source = re.sub(
            r"# Mount Drive only when it is not already visible\.\n"
            r"if not PROJECT_ROOT\.exists\(\):\n"
            r"else:\n"
            r"    print\('Google Drive is already mounted\.'\)\n",
            "# Google Drive mounting is not needed in Positron.\n",
            source,
        )

        source = source.replace(
            'Path(\n    str(PROJECT_ROOT)\n    "feature_engineered_titles.csv"\n)',
            'FINAL_DATA_DIR / "feature_engineered_titles.csv"',
        )

        # Remove the obsolete Colab fallback from the rebuilt feature notebook.
        source = source.replace(
            '    Path("/content/final_model_dataset.csv"),\n',
            '',
        )

        # Remove any remaining Colab-only imports and mount calls.
        source = re.sub(
            r"^\s*from google\.colab import .*\n", "", source, flags=re.MULTILINE
        )
        source = re.sub(
            r"^\s*drive\.mount\([^\n]*\)\n", "", source, flags=re.MULTILINE
        )

        cell["source"] = source.splitlines(True)

    if path.name == "WikiData_Collection.ipynb":
        for cell in notebook["cells"]:
            if cell.get("cell_type") != "code":
                continue
            source = "".join(cell.get("source", []))
            source = source.replace(
                "tmdb_file = TMDB_DIR / 'tmdb_metadata_completed.csv'",
                "tmdb_file = TMDB_DIR / 'tmdb_metadata.csv'",
            )
            cell["source"] = source.splitlines(True)

    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"Repaired: {path.relative_to(ROOT)}")
