import pandas as pd
import time
from datetime import datetime
from scholarly import scholarly

# =========================
# FILE PATHS (DO NOT CHANGE)
# =========================
INPUT_CSV = "Scientist Google Scholar and H-index Data Submission (Responses) - Form responses .csv"
OUTPUT_CSV = "scholar_metrics_fetched.csv"

# =========================
# LOAD INPUT SCIENTISTS
# =========================
print("📄 Loading input CSV...")
scientists_df = pd.read_csv(INPUT_CSV)

# Normalize column names (safety)
scientists_df.columns = scientists_df.columns.str.strip()

# Required column
SCHOLAR_COL = "Google Scholar Profile Link"
NAME_COL = "Full Name of Scientist"
DESIG_COL = "Designation"
DIV_COL = "Station / Division / Section"

# Drop rows without Scholar link
scientists_df = scientists_df.dropna(subset=[SCHOLAR_COL])

# =========================
# LOAD EXISTING FETCHED DATA (if exists)
# =========================
if pd.io.common.file_exists(OUTPUT_CSV):
    fetched_df = pd.read_csv(OUTPUT_CSV)
else:
    fetched_df = pd.DataFrame()

# Ensure required columns exist
required_cols = [
    NAME_COL, DESIG_COL, DIV_COL,
    SCHOLAR_COL,
    "Fetched H-index",
    "Fetched i10-index",
    "Fetched Citations",
    "Last Updated"
]

for col in required_cols:
    if col not in fetched_df.columns:
        fetched_df[col] = None

# =========================
# HELPER FUNCTION
# =========================
def fetch_scholar_metrics(profile_url):
    author = scholarly.search_author_id(profile_url.split("user=")[-1].split("&")[0])
    author = scholarly.fill(author, sections=["basics", "indices"])
    return {
        "hindex": author.get("hindex", None),
        "i10index": author.get("i10index", None),
        "citations": author.get("citedby", None)
    }

# =========================
# MAIN FETCH LOOP (UPSERT)
# =========================
print("🔍 Starting Google Scholar metric extraction...\n")

for _, row in scientists_df.iterrows():
    name = row.get(NAME_COL, "").strip()
    scholar_link = row[SCHOLAR_COL].strip()

    print(f"➡️ Processing: {name}")

    try:
        metrics = fetch_scholar_metrics(scholar_link)

        # Check if scholar already exists
        existing_idx = fetched_df[fetched_df[SCHOLAR_COL] == scholar_link].index

        if len(existing_idx) > 0:
            # UPDATE existing row
            idx = existing_idx[0]
            fetched_df.loc[idx, NAME_COL] = name
            fetched_df.loc[idx, DESIG_COL] = row.get(DESIG_COL, "")
            fetched_df.loc[idx, DIV_COL] = row.get(DIV_COL, "")
            fetched_df.loc[idx, "Fetched H-index"] = metrics["hindex"]
            fetched_df.loc[idx, "Fetched i10-index"] = metrics["i10index"]
            fetched_df.loc[idx, "Fetched Citations"] = metrics["citations"]
            fetched_df.loc[idx, "Last Updated"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
        else:
            # INSERT new row
            new_row = {
                NAME_COL: name,
                DESIG_COL: row.get(DESIG_COL, ""),
                DIV_COL: row.get(DIV_COL, ""),
                SCHOLAR_COL: scholar_link,
                "Fetched H-index": metrics["hindex"],
                "Fetched i10-index": metrics["i10index"],
                "Fetched Citations": metrics["citations"],
                "Last Updated": datetime.now().strftime("%d %b %Y, %I:%M %p")
            }
            fetched_df = pd.concat([fetched_df, pd.DataFrame([new_row])], ignore_index=True)

        print("   ✅ Updated")

        # Polite delay (VERY IMPORTANT for Google Scholar)
        time.sleep(8)

    except Exception as e:
        print(f"   ⚠️ Failed for {name}: {e}")
        time.sleep(5)

# =========================
# FINAL CLEANUP & SAVE
# =========================
# Remove duplicates defensively
fetched_df = fetched_df.drop_duplicates(subset=[SCHOLAR_COL], keep="last")

# Sort alphabetically
fetched_df = fetched_df.sort_values(by=NAME_COL)

fetched_df.to_csv(OUTPUT_CSV, index=False)

print("\n✅ DONE!")
print(f"📁 Saved clean data to: {OUTPUT_CSV}")
print(f"📊 Total unique scientists: {len(fetched_df)}")