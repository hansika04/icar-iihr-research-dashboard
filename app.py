import streamlit as st
import pandas as pd
import requests
from datetime import datetime
import os

# ------------------ PAGE CONFIG ------------------
st.set_page_config(
    page_title="ICAR-IIHR Research Publications Dashboard",
    layout="wide"
)

st.title("🌱 ICAR-IIHR Research Publications Dashboard")

# ------------------ LOAD DATA ------------------
@st.cache_data
def load_data():
    df = pd.read_csv("scholar_metrics_fetched.csv")

    numeric_cols = ["Fetched H-index", "Fetched Citations"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df

df = load_data()

# ------------------ HEADER METRICS ------------------
total_citations = int(df["Fetched Citations"].sum())
avg_hindex = round(df["Fetched H-index"].mean(), 2)

col1, col2 = st.columns(2)
col1.metric("📊 Total Citations (Institute)", total_citations)
col2.metric("📈 Average H-index", avg_hindex)

# ------------------ SEARCH ------------------
st.subheader("🔍 Search Scientist")
search_name = st.text_input("Enter scientist name")

if search_name:
    search_df = df[
        df["Full Name of Scientist"]
        .astype(str)
        .str.contains(search_name, case=False, na=False)
    ]
else:
    search_df = df

st.dataframe(
    search_df[
        [
            "Full Name of Scientist",
            "Designation",
            "Station / Division / Section",
            "Fetched H-index",
            "Fetched Citations",
            "Google Scholar Profile Link",
        ]
    ],
    use_container_width=True,
)

# ------------------ ADD SCIENTIST ------------------
st.subheader("➕ Add New Scientist")

with st.form("add_scientist"):
    name = st.text_input("Full Name")
    designation = st.text_input("Designation")
    station = st.text_input("Station / Division")
    scholar = st.text_input("Google Scholar Profile Link")

    submit = st.form_submit_button("Add Scientist")

    if submit and name:
        new_row = {
            "Full Name of Scientist": name,
            "Designation": designation,
            "Station / Division / Section": station,
            "Google Scholar Profile Link": scholar,
            "Fetched H-index": 0,
            "Fetched Citations": 0,
        }
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        df.to_csv("scholar_metrics_fetched.csv", index=False)
        st.success("Scientist added successfully. Refresh dashboard.")

# ------------------ EDIT / DELETE ------------------
st.subheader("✏️ Edit / Delete Scientist")

selected = st.selectbox(
    "Select Scientist",
    df["Full Name of Scientist"].dropna().unique()
)

edit_df = df[df["Full Name of Scientist"] == selected].iloc[0]

new_name = st.text_input("Edit Name", edit_df["Full Name of Scientist"])
new_email = st.text_input("Edit Scholar Link", edit_df["Google Scholar Profile Link"])

col_a, col_b = st.columns(2)

if col_a.button("💾 Save Changes"):
    df.loc[df["Full Name of Scientist"] == selected, "Full Name of Scientist"] = new_name
    df.loc[df["Full Name of Scientist"] == new_name, "Google Scholar Profile Link"] = new_email
    df.to_csv("scholar_metrics_fetched.csv", index=False)
    st.success("Updated successfully. Refresh dashboard.")

if col_b.button("🗑️ Delete Scientist"):
    df = df[df["Full Name of Scientist"] != selected]
    df.to_csv("scholar_metrics_fetched.csv", index=False)
    st.warning("Scientist deleted. Refresh dashboard.")

# ------------------ REFRESH BUTTON ------------------
st.divider()
if st.button("🔄 Refresh Dashboard"):
    st.cache_data.clear()
    st.success("Dashboard refreshed.")

# ------------------ INSTITUTE PUBLICATIONS ------------------
st.divider()
st.subheader("📚 Latest ICAR-IIHR Publications")

with st.spinner("Fetching latest publications..."):
    url = "https://api.openalex.org/works"
    params = {
        "search": "ICAR IIHR",
        "per-page": 10
    }
    response = requests.get(url, params=params)
    data = response.json()

    publications = []
    for work in data.get("results", []):
        publications.append({
            "Title": work.get("title"),
            "Year": work.get("publication_year"),
            "Journal": work.get("host_venue", {}).get("display_name"),
            "Authors": ", ".join(
                [a["author"]["display_name"] for a in work.get("authorships", [])]
            )
        })

    pub_df = pd.DataFrame(publications)

st.dataframe(pub_df, use_container_width=True)

# ------------------ FOOTER ------------------
st.caption(
    f"Last CSV update: {datetime.fromtimestamp(os.path.getmtime('scholar_metrics_fetched.csv'))}"
)