"""Turn the OpenCity CSVs in data/raw into data/accidents.csv."""
import re, glob, os
import pandas as pd

def read(path):
    df = pd.read_csv(path)
    cols = {c: str(c).lower() for c in df.columns}
    station = next((c for c, l in cols.items() if re.search(r"station|police|\bps\b", l)), None)
    if station is None:
        raise ValueError(f"{path}: no station column in {list(df.columns)}")
    name_years = re.findall(r"20\d\d", os.path.basename(path))
    found = {}
    for c, l in cols.items():
        if c == station or "injur" in l:
            continue
        y = re.search(r"20\d\d", l)
        year = y.group() if y else (name_years[0] if len(name_years) == 1 else None)
        if not year:
            continue
        if re.search(r"non[\s_-]*fatal", l): kind = "nonfatal"
        elif re.search(r"kill|death|fatalit", l): kind = "killed"
        elif "fatal" in l: kind = "fatal"
        elif re.search(r"total|acc|crash", l): kind = "total"
        else: continue
        found.setdefault(int(year), {})[kind] = pd.to_numeric(
            df[c].astype(str).str.replace(",", ""), errors="coerce")
    out = []
    for year, m in found.items():
        total = m.get("total")
        if total is None and {"fatal", "nonfatal"} <= m.keys():
            total = m["fatal"] + m["nonfatal"]
        deaths = m.get("killed", m.get("fatal"))
        if total is None or deaths is None:
            print(f"Skipped {year} in {path}: check column names")
            continue
        out.append(pd.DataFrame({"station": df[station], "year": year,
                                 "accidents": total, "fatalities": deaths}))
    if not out:
        raise ValueError(f"{path}: could not read columns {list(df.columns)}")
    return pd.concat(out)

if __name__ == "__main__":
    files = sorted(glob.glob("data/raw/*.csv"))
    if not files:
        raise SystemExit("Put the OpenCity CSV files in data/raw first.")
    d = pd.concat([read(f) for f in files]).dropna()
    d["station"] = (d.station.astype(str).str.upper()
                    .str.replace(r"\b(TRAFFIC|POLICE STATION|PS)\b", "", regex=True)
                    .str.replace(r"\s+", " ", regex=True).str.strip())
    d["station"] = d.station.replace({
        "B.PURA": "BYTARAYANAPURA",
        "CHAMARAJAPET": "CHAMARAJPET",
        "CHIKJALA": "CHIKKAJALA",
        "DEVANAHALLI": "INTERNATIONAL AIRPORT",
        "INT. AIPORT": "INTERNATIONAL AIRPORT",
        "F.TOWN": "PULIKESHINAGAR",
        "K.R.PURA": "K R PURAM",
        "K.SWAMY LYT.": "KUMARASWAMY LAYOUT",
        "K S LAYOUT": "KUMARASWAMY LAYOUT",
        "MALLESWARAM": "MALLESHWARAM",
        "MICOLAYOUT": "MICO LAYOUT",
        "RT NAGAR": "R T NAGAR",
        "HALASOORU": "ULSOOR",
        "WHITE FIELD": "WHITEFIELD",
        "Y.PURA": "YASHAWANTHAPURA",
        "YALAHANKA": "YELAHANKA",
    })
    d = d[~d.station.str.contains("TOTAL") & (d.station != "")]
    d = d.drop_duplicates(["station", "year"], keep="last").sort_values(["station", "year"])
    d.to_csv("data/accidents.csv", index=False)
    print(d.groupby("year")[["accidents", "fatalities"]].sum())
    print("Stations per year:\n", d.groupby("year").station.count())
