# AcciTrend: Data-Driven Road Accident Hotspot and Safety Risk Analysis

A historical analytics dashboard for road-safety decision support in Bengaluru.
It is not a navigation app and does not replace an official black-spot assessment.

Live app: <paste your .streamlit.app link here>

## Features
- Overview: yearly totals, busiest stations, top 10 hotspots
- Hotspot map: heat map and risk forecast, with a place and station dropdown
- Station profile: compare two stations side by side
- Risk forecast: next-year risk class (Low / Medium / High) per station, searchable, CSV download
- Model evaluation: Decision Tree and Random Forest against two baselines
- Road reports: citizen reports stay Pending until an admin verifies them

## Data
Bengaluru Traffic Police station-wise accident and fatality counts, 2018 to 2024,
published through OpenCity: https://data.opencity.in/dataset/bengaluru-road-crashes-data

- The 2024 file gives fatal crashes, not deaths. It is labelled this way in the app.
- Station names changed across files, so 16 name variants were merged in `prepare.py`.
- Station boundaries changed in 2023, so compare single stations with care.
- Map points are approximate station-area locations from OpenStreetMap.
- No personal data is used.

## Method
- Risk score = accidents + 3 x fatalities. Stations are split into thirds each year.
  The weight of 3 is a project choice.
- The models use a station's earlier figures to predict its class the next year.
  The latest labelled year (2024) is the test set.
- Result: "same as last year" scored highest on this small dataset, ahead of
  Random Forest and Decision Tree. This is a prototype-level evaluation.

## Run locally
```
python -m pip install -r requirements.txt
python -m streamlit run app.py
```
To rebuild the data, put the OpenCity CSVs in `data/raw/`, then run
`python prepare.py` and `python geocode.py` (check the map points afterwards).

Optional: set the `ADMIN_PASSWORD` environment variable to enable report verification.

## Team
BG Harsha, Pranav P Bhardwaj, Swaraj S Naik, Prakhar Choudhary
Guide: Dr. Monnie Parida, Dept. of CSE (Data Science), DSCE