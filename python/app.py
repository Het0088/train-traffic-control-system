# app.py
import streamlit as st
import pandas as pd
import joblib
from conflict_resolution import predict_risk_for_df, suggest_resolution

st.set_page_config(layout="wide")
st.title("Train Traffic — Risk Dashboard (Demo)")
  
# load data
df = pd.read_csv("train_traffic_dataset.csv")
art = joblib.load("model_artifacts.joblib")
threshold = art["threshold"]

df2 = predict_risk_for_df(df)

st.sidebar.markdown("### Filters")
station = st.sidebar.selectbox("Station", options=["All"] + sorted(df2["Station"].unique().tolist()))
if station != "All":
    df2 = df2[df2["Station"] == station]

st.sidebar.markdown("### Risk threshold")
t = st.sidebar.slider("Threshold", 0.0, 1.0, float(threshold), 0.01)
df2["risk_pred_slider"] = (df2["risk_prob"] >= t).astype(int)

st.subheader("Train stops (showing risk probability)")
st.dataframe(df2[["Train_ID","Station","Arrival_Minutes","Departure_Minutes","Track_No","Priority","Delay_Minutes","risk_prob","risk_pred_slider"]].sort_values(["risk_prob"], ascending=False), height=400)

st.markdown("### Select a row index to get suggested resolution")
idx = st.number_input("DataFrame index", min_value=int(df2.index.min()), max_value=int(df2.index.max()), value=int(df2.index.min()))
if st.button("Suggest action"):
    row = df2.loc[idx]
    res = suggest_resolution(df2, idx)
    st.write("### Conflicts found")
    st.json(res["conflicts"])
    st.write("### Suggested Actions")
    for s in res["suggestions"]:
        st.write("- " + s)
