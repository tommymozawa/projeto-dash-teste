"""Re-export the 3 sheet tabs to data/*.csv when the source spreadsheet changes.

The spreadsheet requires Google auth (not publicly link-shared), so this can't run
unattended end-to-end. Steps:

1. For each tab, open in a browser (logged into the owning Google account) and navigate to:
   https://docs.google.com/spreadsheets/d/1PbS-Xc9BBVHVVwa7QY49PC1xTqJOzy2Pz_4Jq8n8vys/export?format=csv&gid=<gid>
   gid=0 -> pedidos.csv | gid=1068539591 -> prazos_cd.csv | gid=217384261 -> prazos_transporte.csv
   This downloads a correctly-quoted CSV (handles "R$ 1,033.66"-style commas in currency fields).
2. Move each download into data/ with the matching filename above.
3. Run `python scripts/fetch_data.py` to strip the trailing blank rows/columns Google Sheets
   pads exports with (every sheet has a 1000-row default grid).
"""
import csv
import pathlib

DATA_DIR = pathlib.Path(__file__).resolve().parent.parent / "data"
FILES = ["pedidos.csv", "prazos_cd.csv", "prazos_transporte.csv"]


def clean_csv(path: pathlib.Path) -> int:
    """Drop fully-blank rows and truncate to the header's column count. Returns row count."""
    with open(path, encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return 0
    header_len = len(rows[0])
    clean = [r[:header_len] for r in rows if any(c.strip() for c in r)]
    with open(path, "w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows(clean)
    return len(clean)


if __name__ == "__main__":
    for name in FILES:
        path = DATA_DIR / name
        if not path.exists():
            print(f"skip (not found): {path}")
            continue
        n = clean_csv(path)
        print(f"cleaned {name}: {n} rows (incl. header)")
