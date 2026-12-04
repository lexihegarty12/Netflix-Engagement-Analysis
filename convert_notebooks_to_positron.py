import json
import re
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parent
NOTEBOOK_ROOT = ROOT / "Notebooks"

LOCAL_SETUP = '''# Local Positron configuration\n+import os\n+import sys\n+from pathlib import Path\n+\n+_here = Path.cwd().resolve()\n+PROJECT_ROOT = next(\n+    (p for p in [_here, *_here.parents]\n+     if (p / "Data").exists() and (p / "Notebooks").exists()),\n+    _here,\n+)\n+\n+RAW_DATA_DIR = PROJECT_ROOT / "Data"\n+INTERMEDIATE_DIR = PROJECT_ROOT / "Data" / "Intermediate"\n+FINAL_DATA_DIR = PROJECT_ROOT / "Data" / "Final"\n+OUTPUT_DIR = INTERMEDIATE_DIR\n+\n+try:\n+    from dotenv import load_dotenv\n+    load_dotenv(PROJECT_ROOT / ".env")\n+except ImportError:\n+    pass\n+\n+print(f"Local project root: {PROJECT_ROOT}")\n+'''


def replace_paths(source):
    replacements = {
        '"/content/drive/MyDrive/GSB5544_Project/YouTube_Output"': 'str(INTERMEDIATE_DIR)',
        "'/content/drive/MyDrive/GSB5544_Project/YouTube_Output'": 'str(INTERMEDIATE_DIR)',
        '"/content/drive/MyDrive/GSB5544_Project/TMDB_meta_data_collection"': 'str(INTERMEDIATE_DIR)',
        "'/content/drive/MyDrive/GSB5544_Project/TMDB_meta_data_collection'": 'str(INTERMEDIATE_DIR)',
        '"/content/drive/MyDrive/GSB5544_Project/Tidy Tuesday Data/shows.csv"': 'str(RAW_DATA_DIR / "shows.csv")',
        '"/content/drive/MyDrive/GSB5544_Project/Tidy Tuesday Data/movies.csv"': 'str(RAW_DATA_DIR / "movies.csv")',
        '"/content/drive/MyDrive/GSB5544_Project/feature_engineered_titles.csv"': 'str(FINAL_DATA_DIR / "feature_engineered_titles.csv")',
        '"/content/drive/MyDrive/GSB5544_Project/final_model_dataset.csv"': 'str(FINAL_DATA_DIR / "final_model_dataset.csv")',
        '"/content/drive/MyDrive/GSB5544_Project/YouTube_Output/final_model_dataset.csv"': 'str(FINAL_DATA_DIR / "final_model_dataset.csv")',
        '"/content/drive/MyDrive/GSB5544_Project/"': 'str(PROJECT_ROOT)',
        'Path("/content/drive/MyDrive")': 'PROJECT_ROOT',
        "Path('/content/drive/MyDrive')": 'PROJECT_ROOT',
        'Path("/content")': 'RAW_DATA_DIR',
    }
    for old, new in replacements.items():
        source = source.replace(old, new)
    return source


def clean_source(source):
    source = replace_paths(source)
    source = re.sub(r"^\s*from google\.colab import .*\n", "", source, flags=re.MULTILINE)
    source = re.sub(r"^\s*drive\.mount\([^\n]*\)\n", "", source, flags=re.MULTILINE)
    source = source.replace('userdata.get("YOUTUBE_API_KEY")', 'os.getenv("YOUTUBE_API_KEY")')
    source = source.replace("userdata.get('YOUTUBE_API_KEY')", "os.getenv('YOUTUBE_API_KEY')")
    source = source.replace('userdata.get("TMDB_API_KEY")', 'os.getenv("TMDB_API_KEY")')
    source = source.replace("userdata.get('TMDB_API_KEY')", "os.getenv('TMDB_API_KEY')")
    source = source.replace('files.upload()', 'raise FileNotFoundError("Place the required data file in the local Data folder.")')
    return source


targets = sorted(NOTEBOOK_ROOT.rglob("*.ipynb"))
for path in targets:
    if path.name.endswith(".colab_backup.ipynb"):
        continue

    backup = path.with_name(path.stem + ".colab_backup.ipynb")
    if not backup.exists():
        shutil.copy2(path, backup)

    notebook = json.loads(path.read_text(encoding="utf-8"))
    first_code = next((cell for cell in notebook["cells"] if cell.get("cell_type") == "code"), None)

    if first_code is not None:
        original = "".join(first_code.get("source", []))
        first_code["source"] = (LOCAL_SETUP + "\n" + original).splitlines(True)

    for cell in notebook["cells"]:
        if cell.get("cell_type") == "code":
            source = "".join(cell.get("source", []))
            cell["source"] = clean_source(source).splitlines(True)

    notebook.setdefault("metadata", {})["positron_local"] = True
    path.write_text(json.dumps(notebook, indent=1), encoding="utf-8")
    print(f"Converted: {path.relative_to(ROOT)}")
