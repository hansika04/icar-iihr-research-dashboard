import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from datetime import datetime

# ---------------- CONFIG ----------------
st.set_page_config(
    page_title="ICAR–IIHR Research Publications Dashboard",
    layout="wide"
)

CSV_FILE = "scholar_metrics_fetched.csv"
LOGO_FILE = "iihr_logo.png"

# ---------------- STYLES ----------------
st.markdown("""
<style>
body { background-color: #f5f7fb; }
.metric-card {
    padding: 25px;
    border-radius: 15px;
    color: white;
    text-align: center;
}
.metric-title {
    font-size: 20px;
    font-weight: 600;
}
.metric-value {
    font-size: 38px;
    font-weight: 800;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
@st.cache_data
def load_data():
    if not os.path.exists(CSV_FILE):
        return pd.DataFrame()
    df = pd.read_csv(CSV_FILE)

    # Ensure required columns exist
    for col in ["Fetched Citations", "Fetched H-index", "Fetched i10-index"]:
        if col not in df.columns:
            df[col] = None

    df = df.drop_duplicates(subset=["Full Name of Scientist"], keep="last")
    df = df.sort_values("Full Name of Scientist")
    return df

df = load_data()

# ---------------- HEADER ----------------
col1, col2 = st.columns([1, 8])
with col1:
    if os.path.exists(LOGO_FILE):
        st.image(LOGO_FILE, width=80)

with col2:
    st.markdown(
        "<h1 style='color:#1f4fd8;'>ICAR–IIHR Research Publications Dashboard</h1>",
        unsafe_allow_html=True
    )
    st.markdown(
        "<p style='color:#444;'>Live Google Scholar–based citation performance overview</p>",
        unsafe_allow_html=True
    )

st.markdown("---")

# ---------------- METRICS ----------------
if not df.empty:
    total_citations = int(df["Fetched Citations"].fillna(0).sum())
    avg_h = round(df["Fetched H-index"].dropna().mean(), 2)
    avg_i10 = round(df["Fetched i10-index"].dropna().mean(), 2)
else:
    total_citations = avg_h = avg_i10 = 0

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown(
        f"""
        <div class="metric-card" style="background:#1f4fd8;">
            <div class="metric-title">Total Citations</div>
            <div class="metric-value">{total_citations}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with c2:
    st.markdown(
        f"""
        <div class="metric-card" style="background:#2e7d32;">
            <div class="metric-title">Average H-index</div>
            <div class="metric-value">{avg_h}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with c3:
    st.markdown(
        f"""
        <div class="metric-card" style="background:#ef6c00;">
            <div class="metric-title">Average i10-index</div>
            <div class="metric-value">{avg_i10}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")

# ---------------- HISTOGRAMS ----------------
st.markdown("Citation & H-index Frequency Distributions")

# Create two columns
col_left, col_right = st.columns(2)

# -----------------------------
# LEFT: CITATION HISTOGRAM
# -----------------------------
with col_left:
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    ax1.hist(
        df["Fetched Citations"].dropna(),
        bins=range(0, 8000, 300),
        edgecolor="black",
        linewidth=1.2,
        color="#4e79a7"
    )
    ax1.set_title("Citation Frequency Distribution", fontsize=14, fontweight="bold")
    ax1.set_xlabel("Citations (bin = 300)")
    ax1.set_ylabel("Number of Scientists")
    ax1.grid(axis="y", linestyle="--", alpha=0.6)

    for spine in ax1.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.2)

    st.pyplot(fig1)

# -----------------------------
# RIGHT: H-INDEX HISTOGRAM
# -----------------------------
with col_right:
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    ax2.hist(
        df["Fetched H-index"].dropna(),
        bins=range(0, 50, 4),
        edgecolor="black",
        linewidth=1.2,
        color="#59a14f"
    )
    ax2.set_title("H-index Frequency Distribution", fontsize=14, fontweight="bold")
    ax2.set_xlabel("H-index (bin = 4)")
    ax2.set_ylabel("Number of Scientists")
    ax2.grid(axis="y", linestyle="--", alpha=0.6)

    for spine in ax2.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(1.2)

    st.pyplot(fig2)

# ---------------- SEARCH ----------------
st.markdown("Search Scientist")
search = st.text_input("Search by name (case-insensitive)")

if search:
    view_df = df[df["Full Name of Scientist"].str.contains(search, case=False, na=False)]
else:
    view_df = df

st.dataframe(
    view_df[
        [
            "Full Name of Scientist",
            "Google Scholar Profile Link",
            "Fetched H-index",
            "Fetched i10-index",
            "Fetched Citations",
            "Fetch Status",
        ]
    ],
    use_container_width=True
)

st.markdown("---")

# ---------------- ADD / EDIT / DELETE ----------------
st.markdown("Manage Scientists")

tab1, tab2, tab3 = st.tabs(["➕ Add", "✏️ Edit", "🗑 Delete"])

# ---- ADD ----
with tab1:
    with st.form("add_form"):
        name = st.text_input("Full Name")
        scholar = st.text_input("Google Scholar Profile Link")
        submit = st.form_submit_button("Add Scientist")

        if submit and name:
            new_row = {
                "Full Name of Scientist": name,
                "Google Scholar Profile Link": scholar,
                "Fetched Citations": None,
                "Fetched H-index": None,
                "Fetched i10-index": None,
                "Fetch Status": "Pending"
            }
            df = pd.concat([df, pd.DataFrame([new_row])])
            df.to_csv(CSV_FILE, index=False)
            st.success("Scientist added. Run fetch script to update metrics.")
            st.cache_data.clear()

# ---- EDIT ----
with tab2:
    scientist = st.selectbox("Select Scientist", df["Full Name of Scientist"])
    row = df[df["Full Name of Scientist"] == scientist].iloc[0]

    with st.form("edit_form"):
        new_name = st.text_input("Full Name", row["Full Name of Scientist"])
        new_link = st.text_input("Scholar Link", row["Google Scholar Profile Link"])
        submit = st.form_submit_button("Update")

        if submit:
            df.loc[df["Full Name of Scientist"] == scientist, "Full Name of Scientist"] = new_name
            df.loc[df["Full Name of Scientist"] == new_name, "Google Scholar Profile Link"] = new_link
            df.to_csv(CSV_FILE, index=False)
            st.success("Updated successfully.")
            st.cache_data.clear()

# ---- DELETE ----
with tab3:
    scientist = st.selectbox("Select Scientist to Delete", df["Full Name of Scientist"])
    if st.button("Delete Scientist"):
        df = df[df["Full Name of Scientist"] != scientist]
        df.to_csv(CSV_FILE, index=False)
        st.warning("Scientist deleted.")
        st.cache_data.clear()

# ---------------- FOOTER ----------------
st.markdown(
    f"<small>Last updated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}</small>",
    unsafe_allow_html=True
)