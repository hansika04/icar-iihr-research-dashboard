import pandas as pd
import time
from scholarly import scholarly

# ==============================
# FILE PATHS (DO NOT CHANGE)
# ==============================
INPUT_CSV = "Scientist Google Scholar and H-index Data Submission (Responses) - Form responses .csv"
OUTPUT_CSV = "scholar_metrics_fetched.csv"

# ==============================
# LOAD INPUT DATA
# ==============================
print("📄 Loading input CSV...")
df = pd.read_csv(INPUT_CSV)

# Ensure required column exists
if "Google Scholar Profile Link" not in df.columns:
    raise ValueError("❌ Column 'Google Scholar Profile Link' not found in CSV")

results = []

print("🔍 Starting Google Scholar metric extraction...\n")

# ==============================
# LOOP THROUGH SCIENTISTS
# ==============================
for idx, row in df.iterrows():
    name = row.get("Full Name of Scientist", f"Scientist {idx+1}")
    scholar_url = row.get("Google Scholar Profile Link")

    print(f"➡️ Processing: {name}")

    # Default values
    h_index = None
    citations = None
    i10_index = None
    status = "Failed"

    try:
        if pd.isna(scholar_url) or "scholar.google" not in str(scholar_url):
            raise ValueError("Invalid or missing Scholar link")

        # Extract scholar ID
        scholar_id = scholar_url.split("user=")[1].split("&")[0]

        # Fetch author profile
        author = scholarly.search_author_id(scholar_id)
        author = scholarly.fill(author)

        h_index = author.get("hindex", 0)
        citations = author.get("citedby", 0)
        i10_index = author.get("i10index", 0)

        status = "Success"
        print(f"   ✅ h-index: {h_index} | i10-index: {i10_index} | citations: {citations}")

        # Small delay to avoid blocking
        time.sleep(3)

    except Exception as e:
        print(f"   ⚠️ Error fetching data: {e}")

    # ==============================
    # STORE RESULT
    # ==============================
    results.append({
        "Full Name of Scientist": name,
        "Google Scholar Profile Link": scholar_url,
        "Fetched H-index": h_index,
        "Fetched i10-index": i10_index,
        "Fetched Citations": citations,
        "Fetch Status": status
    })

# ==============================
# SAVE OUTPUT
# ==============================
output_df = pd.DataFrame(results)
output_df.to_csv(OUTPUT_CSV, index=False)

print("\n✅ Fetching complete!")
print(f"📁 Output saved as: {OUTPUT_CSV}")
