# Retail Pulse â€” Interactive Business Intelligence App

An interactive Streamlit dashboard for exploring cleaned UK online retail transactions from 2010â€“2011. The app includes date, country, and product filters; four KPI cards; interactive trend, comparison, and product-mix charts; an automated insight; and a filtered CSV download.

## Dataset and cleaning

This project uses the real [UCI Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail), collected from a UK-based online retailer. See [UCI's dataset page](https://archive.ics.uci.edu/dataset/352/online+retail) for details and the CC BY 4.0 license. Citation: Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33.

The cleaned app dataset is in `data/online_retail_clean.csv`. `clean_data.py` downloads the source workbook into `data/` and cleans it by removing missing required fields, cancellations, nonpositive quantities/prices, and whitespace inconsistencies. The source workbook is ignored by Git; the cleaned CSV is included so Streamlit can load it immediately.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python clean_data.py  # optional if the cleaned CSV is already present
streamlit run app.py
```

The app loads the relative `data/online_retail_clean.csv` path with `st.cache_data`.

## Deploy

Push this repository to GitHub, then create a Streamlit Community Cloud app using `app.py` as the entry point. The cleaned CSV is committed so deployment does not need to download the 22 MB source workbook.

