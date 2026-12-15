# Data

The datasets are **not stored in this repository** (the cleaned file alone is ~900 MB, above GitHub's 100 MB limit).

| File (local) | Size | What it is |
|---|---|---|
| `cicids_clean.csv` | ~900 MB | Cleaned CICIDS2017: 2,520,691 flows × 81 columns (snake_case, no Inf/NaN/duplicates, plus `is_attack` and 6-class `attack_category`). Input of both notebooks. |
| `cicids_powerbi_sample.csv` | ~108 MB | Flow-level sample used as the fact table of the Power BI dashboard. |
| `raw/Friday-WorkingHours-Morning.pcap_ISCX.csv` | ~58 MB | One original CICIDS2017 daily file, kept as a raw-format reference. |

## Getting the data

1. Download **CICIDS2017** (MachineLearningCSV) from the Canadian Institute for Cybersecurity: <https://www.unb.ca/cic/datasets/ids-2017.html>.
2. Clean it into `data/cicids_clean.csv` with the column conventions above (merge the 8 daily files, strip and snake_case the headers, drop Inf/NaN and duplicates, derive `is_attack` and `attack_category`).
3. In Google Colab, place the file at `MyDrive/Data Analytics/cicids_project/Copy of cicids_clean.csv` (the path the notebooks expect), or run locally with `python scripts/run_notebooks_locally.py --data data/cicids_clean.csv`.
