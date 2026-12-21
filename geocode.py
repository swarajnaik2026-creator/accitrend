"""Make data/coords.csv from station names using OpenStreetMap (free, no key)."""
import json, time, urllib.parse, urllib.request
import pandas as pd

rows = []
for name in sorted(pd.read_csv("data/accidents.csv").station.unique()):
    q = urllib.parse.urlencode({"q": f"{name.title()}, Bengaluru, India", "format": "json", "limit": 1})
    req = urllib.request.Request("https://nominatim.openstreetmap.org/search?" + q,
                                 headers={"User-Agent": "AcciTrend-student-project"})
    try:
        hit = json.load(urllib.request.urlopen(req, timeout=20))
    except Exception as e:
        print(name, "failed:", e); hit = []
    if hit:
        rows.append((name, hit[0]["lat"], hit[0]["lon"]))
    else:
        print("Not found, add by hand:", name)
    time.sleep(1.1)
pd.DataFrame(rows, columns=["station", "lat", "lon"]).to_csv("data/coords.csv", index=False)
print(len(rows), "stations saved")
