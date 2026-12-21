# AcciTrend
1. Install Python 3.10+.
2. `pip install -r requirements.txt`
3. Download the station-wise CSVs (2018-20, 2020-22, 2023, 2024) from
   https://data.opencity.in/dataset/bengaluru-road-crashes-data into `data/raw/`.
4. `python prepare.py` and check the yearly totals against the source files.
5. `streamlit run app.py`

Admin verification: set the ADMIN_PASSWORD environment variable before step 5.
Optional: `data/coords.csv` (station,lat,lon; names as in accidents.csv) adds a map.
Optional: `data/causes.csv` (year,cause,accidents) adds the cause chart.

Method: risk classes are yearly thirds of (accidents + 3 x fatalities). The models use a
station's earlier figures to predict its class the next year; the latest labelled year is the test set.
The weight 3 is a project choice. The 2024 file gives fatal crashes, not deaths.
