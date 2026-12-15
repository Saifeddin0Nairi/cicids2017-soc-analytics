<div align="center">

# 🛡️ CICIDS2017 SOC Analytics

### Turning 2.5 million network flows into intrusion insight, a detection model and a SOC dashboard

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.2-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6-F7931E?logo=scikitlearn&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.24-3F4F75?logo=plotly&logoColor=white)
![Power BI](https://img.shields.io/badge/Power%20BI-dashboard-F2C811?logo=powerbi&logoColor=black)
![Status](https://img.shields.io/badge/re--run%20verified-Dec%202026-2EB67D)

**[📄 Read the report (PDF, 6 pages)](report/CICIDS2017_SOC_Analytics_Report.pdf)** · **[📊 Live Power BI dashboard](https://app.powerbi.com/view?r=eyJrIjoiYTlkN2EwNTAtMjQzOC00ZDUxLWFkODUtYTc3MGVjZjYzMmMyIiwidCI6IjdhZjM4YmQ0LWRhMDktNGNhZC1iODcwLTA2MTdhMmRmNTRkNCIsImMiOjl9)** · **[📓 Main notebook](notebooks/01_soc_analytics_cicids2017.ipynb)**

<a href="report/CICIDS2017_SOC_Analytics_Report.pdf"><img src="docs/images/report_pages.jpg" width="92%" alt="The six pages of the project report"></a>

</div>

---

## 🎯 The question

Security teams don't lack data. They drown in it. This project asks:

> **Can the statistical behaviour of network flows alone separate normal traffic from attacks, reliably enough to help a Security Operations Centre (SOC)?**

Using the public **CICIDS2017** benchmark (Canadian Institute for Cybersecurity), the project covers the full analytics lifecycle: **clean → explore → explain → predict → present**.

## 📌 Results at a glance

| | |
|---|---|
| **2,520,691** flows analysed | 81 features, 5 days of captured enterprise traffic |
| **6** traffic classes | Benign, DoS/DDoS, Recon, Brute force, Web attack, Botnet |
| **99.5 %** attack F1 score | Random Forest on 75,000 unseen flows (CV F1 0.993 ± 0.0005) |
| **−98.5 %** false alerts | compared with a logistic regression baseline (4,403 → 64) |
| **−86 %** missed attacks | 391 → 54 on the same test set |

## 🏗️ Architecture

<p align="center"><img src="docs/images/architecture.png" width="88%" alt="Isometric data journey: capture, clean, analyse, visualise, decide"></p>

The project is built as a staircase of five stations, each with one responsibility and one artefact: **capture** (CICFlowMeter turns packets into labelled flows) → **clean** (SQL / DuckDB merges 8 daily files into one 2.52 M-row table) → **analyse** (Python notebooks) → **visualise** (Power BI) → **decide** (the SOC analyst). Any station can be re-run without touching the others.

The analysis itself is organised in **three tiers**, each building on the previous one:

| Tier | Question | What was done |
|---|---|---|
| 📊 **Descriptive** | *What happened?* | Data quality checks, class imbalance study, distributions, Plotly bar, histogram, box and scatter charts, correlation heatmap |
| 🔍 **Diagnostic** | *Why does it differ?* | Group-by behavioural profiles per attack family, targeted ports, TCP-flag signatures |
| 🌲 **Predictive** | *Can we detect it?* | Logistic Regression baseline vs Random Forest, stratified split, balanced class weights, overfitting and cross-validation checks, feature importance |

## 🔍 Key insight: every attack leaves a fingerprint

<p align="center"><img src="docs/images/attack_fingerprints.png" width="88%" alt="Radar fingerprints of the six traffic classes against the benign baseline"></p>

- **DoS/DDoS:** the longest flows (~51 s, 4× normal) carrying the largest packets.
- **Port scans:** the mirror image: ~0.15 s, one packet each way, almost no payload.
- **Brute force:** concentrated on FTP/SSH (ports 21/22) with 4× the normal SYN-flag rate.
- **Web attacks:** tiny, slow HTTP requests (~114 B/s), hiding in plain sight.
- **Botnet:** short, symmetric check-ins to a command server on port 8080.

Because classes are separated by *combinations* of features, a non-linear model (Random Forest) beats the linear baseline by a wide margin. That is where the operational gain comes from.

## 📊 Power BI dashboard

<p align="center"><img src="docs/images/dashboard_overview.png" width="90%" alt="SOC Overview page"></p>
<p align="center"><img src="docs/images/dashboard_diagnostics.png" width="90%" alt="Threat Diagnostics page"></p>

Two pages (**SOC Overview** and **Threat Diagnostics**) with KPI cards, DAX measures, slicers and a custom dark SOC theme. Source file: [`dashboard/cicids_dashboard.pbix`](dashboard/cicids_dashboard.pbix). A web showcase page that embeds the published report is in [`dashboard/web_showcase.html`](dashboard/web_showcase.html).

## 💼 Business impact

<p align="center"><img src="docs/images/business_impact.png" width="92%" alt="Impact gauges and false-alert volumes of the two models"></p>

On the same traffic, the selected model raises **one false alert in 200** instead of one in four. Scaled to a million benign flows, that is about **1,030 false alerts instead of 70,600**.

| For… | What changes |
|---|---|
| **SOC analysts** | Fewer false positives, the top detection challenge for 73 % of respondents to the SANS 2025 Detection and Response Survey. In an illustrative month of 10,000 alerts at 15 minutes per false lead, about **650 analyst hours** (four full-time analysts) go back to real incidents and threat hunting |
| **CISO / management** | A live view of attack mix, targeted services and detection quality for risk and budget decisions |
| **IT operations** | Port and protocol profiles show which services (HTTP, FTP, SSH) to harden first |
| **Compliance** | Documented, reproducible detection logic and metrics as ISO 27001 / NIS2 evidence |
| **The business** | Organisations that use security AI and automation extensively cut breach costs by **$1.9 M** and the breach lifecycle by **80 days** on average ([IBM Cost of a Data Breach 2025](https://www.ibm.com/reports/data-breach)) |

<p align="center"><img src="docs/images/impact_sectors.png" width="92%" alt="Six sectors and the attack fingerprints that matter most to each"></p>

The [report](report/CICIDS2017_SOC_Analytics_Report.pdf) adds an adoption roadmap (collect → retrain → shadow-run → operate) and a critical review of the study's limits.

## 📁 Repository structure

```
├── notebooks/
│   ├── 01_soc_analytics_cicids2017.ipynb    # Main analysis (EN): descriptive → diagnostic → predictive → Power BI export
│   └── 02_projet_final_cicids2017_fr.ipynb  # Course final project (FR): balanced-sample variant, extended visual EDA
├── dashboard/
│   ├── cicids_dashboard.pbix                 # Power BI report (2 pages)
│   ├── web_showcase.html                     # Web page embedding the published dashboard
│   └── data/                                 # Aggregates exported by notebook 01
├── report/
│   ├── CICIDS2017_SOC_Analytics_Report.pdf  # 6-page project report
│   └── source/                               # report.html, Python-drawn SVG figures (figures/) and build.py
├── scripts/
│   └── run_notebooks_locally.py              # Re-runs the Colab notebooks locally, without editing them
├── docs/images/                              # Figures used in this README
├── data/README.md                            # How to obtain the dataset (not versioned, ~1 GB)
└── requirements.txt
```

## ▶️ Reproduce it

**Option A: Google Colab (as originally built).** Open a notebook in Colab, place the cleaned dataset at `MyDrive/Data Analytics/cicids_project/Copy of cicids_clean.csv` and run all cells.

**Option B: locally.**
```bash
python -m venv .venv && .venv\Scripts\activate      # Windows (use source .venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python scripts/run_notebooks_locally.py --data data/cicids_clean.csv
```
Executed copies are written to `outputs/`; the committed notebooks are never modified. See [`data/README.md`](data/README.md) for the dataset.

**Rebuild the report (optional).** Every figure is drawn in Python as SVG, then the HTML report is printed to PDF:
```bash
pip install pillow playwright && python -m playwright install chromium
python report/source/build.py
```

> ✅ **Verified:** in December 2026 both notebooks were re-executed end-to-end on the full 2.52 M-row dataset with zero errors. The Random Forest results and all exported aggregates matched the original outputs exactly; logistic regression matched to the third decimal.

## 🧰 Tech stack

**Python** (pandas, NumPy, scikit-learn, Matplotlib, Seaborn, Plotly) · **SQL / DuckDB** (upstream cleaning) · **Power BI** (DAX, custom theme) · **Google Colab** · **Jupyter**

## 👤 Author

**Saif Eddin Nairi**, Cybersecurity Engineer
Built for the *Analyse de Données* course (Prof. Maissa Amless), Cybersecurity Engineering programme, EPI Sousse, 2025/2026.

---
<sub>Dataset: I. Sharafaldin, A. H. Lashkari, A. A. Ghorbani, "Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization", ICISSP 2018. CICIDS2017 © Canadian Institute for Cybersecurity, University of New Brunswick.</sub>
