"""Predict each station's risk class for the NEXT year from earlier years."""
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix
from sklearn.tree import DecisionTreeClassifier

LEVELS = ["Low", "Medium", "High"]
FEATURES = ["accidents", "fatalities", "fatal_ratio", "change", "average"]

def build(data):
    d = data.sort_values(["station", "year"]).copy()
    d["score"] = d.accidents + 3 * d.fatalities
    pct = d.groupby("year").score.rank(pct=True)
    d["risk"] = pd.cut(pct, [0, 1/3, 2/3, 1], labels=LEVELS).astype(str)
    g = d.groupby("station")
    d["fatal_ratio"] = d.fatalities / d.accidents.clip(lower=1)
    d["change"] = g.accidents.diff().fillna(0)
    d["average"] = g.accidents.transform(lambda s: s.expanding().mean())
    d["next_risk"] = g.risk.shift(-1)
    d.loc[g.year.shift(-1) != d.year + 1, "next_risk"] = None
    return d

def train(data):
    d = build(data)
    known = d.dropna(subset=["next_risk"])
    last = known.year.max()
    tr, te = known[known.year < last], known[known.year == last]
    if tr.empty:
        raise ValueError("Need at least 3 consecutive years of data.")
    models = {
        "Majority baseline": DummyClassifier(),
        "Decision Tree": DecisionTreeClassifier(max_depth=4, random_state=42),
        "Random Forest": RandomForestClassifier(300, max_depth=5, random_state=42),
    }
    scores, matrices = [], {}
    preds = {n: m.fit(tr[FEATURES], tr.next_risk).predict(te[FEATURES]) for n, m in models.items()}
    preds["Same as last year"] = te.risk
    for name, p in preds.items():
        kw = dict(labels=LEVELS, average="macro", zero_division=0)
        scores.append({"Model": name, "Accuracy": accuracy_score(te.next_risk, p),
                       "Precision": precision_score(te.next_risk, p, **kw),
                       "Recall": recall_score(te.next_risk, p, **kw)})
        matrices[name] = confusion_matrix(te.next_risk, p, labels=LEVELS)
    rf = models["Random Forest"].fit(known[FEATURES], known.next_risk)
    latest = d[d.year == d.year.max()].copy()
    latest["predicted"] = rf.predict(latest[FEATURES])
    importance = pd.Series(rf.feature_importances_, FEATURES).sort_values()
    return pd.DataFrame(scores), matrices, latest, importance, int(last + 1)
