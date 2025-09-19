# conflict_resolution.py
import pandas as pd
import joblib
import numpy as np

# load model artifacts
art = joblib.load("model_artifacts.joblib")
preprocessor = art["preprocessor"]
clf = art["classifier"]
THRESH = art["threshold"]
FEATURES = art["features"]

# priority mapping (higher number = higher priority)
PRIO_MAP = {"Passenger": 3, "Express": 2, "Goods": 1}

def predict_risk_for_df(df):
    X = df[FEATURES]
    X_t = preprocessor.transform(X)
    probs = clf.predict_proba(X_t)[:, 1]
    df = df.copy()
    df["risk_prob"] = probs
    df["risk_pred"] = (probs >= THRESH).astype(int)
    return df

def find_overlaps(df, station, track, arr_min, dep_min, exclude_index=None):
    """Return indices of rows that overlap in time on the same station+track."""
    cond = (df["Station"] == station) & (df["Track_No"] == track)
    if exclude_index is not None:
        cond = cond & (df.index != exclude_index)
    other = df[cond]
    overlaps = other[(other["Arrival_Minutes"] <= dep_min) & (other["Departure_Minutes"] >= arr_min)]
    return overlaps

def suggest_resolution(df, idx):
    """
    For a row index idx in df, find conflicting entries and suggest actions.
    Returns a dict: { 'conflicts': [..], 'suggestions': [..] }
    """
    r = df.loc[idx]
    station = r["Station"]
    track = r["Track_No"]
    arr = r["Arrival_Minutes"]
    dep = r["Departure_Minutes"]
    prio = PRIO_MAP.get(r["Priority"], 1)
    probs = r.get("risk_prob", None)

    overlaps = find_overlaps(df, station, track, arr, dep, exclude_index=idx)
    suggestions = []
    conflicts = []

    # find free tracks at station during same time window
    tracks_all = sorted(df["Track_No"].unique())
    busy_tracks = overlaps["Track_No"].unique().tolist() + [track]
    free_tracks = [t for t in tracks_all if t not in busy_tracks]

    for i, orow in overlaps.iterrows():
        conflicts.append({
            "index": int(i),
            "Train_ID": orow["Train_ID"],
            "Arrival_Minutes": int(orow["Arrival_Minutes"]),
            "Departure_Minutes": int(orow["Departure_Minutes"]),
            "Track_No": int(orow["Track_No"]),
            "Priority": orow["Priority"],
            "risk_prob": float(orow.get("risk_prob", 0))
        })

        # compare priorities
        other_prio = PRIO_MAP.get(orow["Priority"], 1)
        if prio > other_prio:
            # give priority to current row
            if free_tracks:
                suggestions.append(f"Move current train (idx {idx}) to free track {free_tracks[0]}")
            else:
                suggestions.append(f"Delay conflicting train {orow['Train_ID']} (idx {i}) by 5-10 min")
        elif prio < other_prio:
            # current row should be delayed or moved
            if free_tracks:
                suggestions.append(f"Move current train (idx {idx}) to free track {free_tracks[0]}")
            else:
                suggestions.append(f"Delay current train (idx {idx}) by 5-10 min to avoid conflict with {orow['Train_ID']}")
        else:
            # same priority: try to move lower-risk train or delay whichever reduces overall risk
            if float(orow.get("risk_prob", 0)) > (probs if probs is not None else 0):
                suggestions.append(f"Delay current train (idx {idx}) to reduce collision probability")
            else:
                suggestions.append(f"Delay conflicting train {orow['Train_ID']} (idx {i}) or move it if a free track exists")

    # If no overlaps but model predicts high risk, suggest manual check
    if len(overlaps) == 0 and probs is not None and probs >= THRESH:
        suggestions.append("High risk predicted, perform manual verification: check signaling and track occupancy sensors")

    return {"conflicts": conflicts, "suggestions": suggestions}
