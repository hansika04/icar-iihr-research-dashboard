import requests
import pandas as pd

OUTPUT_CSV = "publications_fetched.csv"

YEARS = [2022, 2023, 2024]
KEYWORDS = ["horticulture", "vegetable", "fruit", "crop", "agriculture"]

print("🔍 Fetching recent agriculture-related publications (OpenAlex)...")

all_pubs = []

for year in YEARS:
    print(f"➡️ Fetching publications for year {year}...")

    url = (
        "https://api.openalex.org/works"
        f"?filter=publication_year:{year}"
        "&per-page=200"
    )

    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        results = r.json().get("results", [])

        for w in results:
            title = (w.get("title") or "").lower()

            if any(k in title for k in KEYWORDS):
                all_pubs.append({
                    "Title": w.get("title"),
                    "Year": year,
                    "Journal": w.get("host_venue", {}).get("display_name"),
                    "Citations": w.get("cited_by_count"),
                    "DOI": w.get("doi"),
                    "URL": w.get("id")
                })

        print(f"   ✅ {len(all_pubs)} total matched so far")

    except Exception as e:
        print(f"   ❌ Error for {year}: {e}")

df = pd.DataFrame(all_pubs)

if df.empty:
    print("⚠️ No publications matched keywords.")
else:
    df.to_csv(OUTPUT_CSV, index=False)
    print("\n✅ Done!")
    print(f"📁 Saved as: {OUTPUT_CSV}")
    print(f"📊 Total publications fetched: {len(df)}")