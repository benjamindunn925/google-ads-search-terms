"""
search_terms.py

Pulls search term performance data from Google Ads for a given campaign and date range.
Saves results to a CSV in the search_terms_data/ folder.

Usage:
    python3 search_terms.py
    (You will be prompted for start date, end date, and campaign ID or name)
"""

import os
import csv
import re
from dotenv import load_dotenv
from google.ads.googleads.client import GoogleAdsClient

load_dotenv()

# --- Config ---
CUSTOMER_ID = os.getenv("GOOGLE_ADS_CUSTOMER_ID").replace("-", "")
OUTPUT_DIR = "search_terms_data"

# --- Build client ---
client = GoogleAdsClient.load_from_dict({
    "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN"),
    "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID"),
    "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET"),
    "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN"),
    "login_customer_id": CUSTOMER_ID,
    "use_proto_plus": True,
})

# --- Prompt for inputs ---
start_date = input("Start date (YYYY-MM-DD): ").strip()
end_date = input("End date (YYYY-MM-DD): ").strip()
campaign_input = input("Campaign ID or Campaign Name: ").strip()

# --- Determine if input is an ID (numeric) or a name ---
if campaign_input.isdigit():
    campaign_filter = f"AND campaign.id = {campaign_input}"
    print(f"\nFiltering by Campaign ID: {campaign_input}")
else:
    campaign_filter = f"AND campaign.name = '{campaign_input}'"
    print(f"\nFiltering by Campaign Name: {campaign_input}")

# --- GAQL Query ---
query = f"""
    SELECT
        search_term_view.search_term,
        campaign.name,
        ad_group.name,
        ad_group_criterion.keyword.text,
        ad_group_criterion.keyword.match_type,
        metrics.impressions,
        metrics.clicks,
        metrics.cost_micros,
        metrics.ctr,
        metrics.average_cpc
    FROM search_term_view
    WHERE segments.date BETWEEN '{start_date}' AND '{end_date}'
      {campaign_filter}
    ORDER BY metrics.impressions DESC
"""

# --- Run the query ---
print("Fetching data from Google Ads...")
ga_service = client.get_service("GoogleAdsService")
response = ga_service.search(customer_id=CUSTOMER_ID, query=query)

# --- Collect rows ---
rows = []
campaign_name = ""

for row in response:
    campaign_name = row.campaign.name
    cost = row.metrics.cost_micros / 1_000_000
    ctr = row.metrics.ctr * 100
    avg_cpc = row.metrics.average_cpc / 1_000_000
    match_type = row.ad_group_criterion.keyword.match_type.name.title()

    rows.append({
        "Search Term": row.search_term_view.search_term,
        "Campaign": campaign_name,
        "Ad Group": row.ad_group.name,
        "Matched Keyword": row.ad_group_criterion.keyword.text,
        "Match Type": match_type,
        "Impressions": row.metrics.impressions,
        "Clicks": row.metrics.clicks,
        "Cost": round(cost, 2),
        "CTR (%)": round(ctr, 2),
        "Avg CPC": round(avg_cpc, 2),
    })

if not rows:
    print("No data returned. Check your campaign name/ID and date range.")
    exit()

# --- Build filename from campaign name ---
# Sanitize campaign name for use in filename (replace spaces and special chars with hyphens)
safe_campaign_name = re.sub(r"[^\w\-]", "-", campaign_name).strip("-")
filename = f"{safe_campaign_name}_{start_date}_{end_date}.csv"
filepath = os.path.join(OUTPUT_DIR, filename)

# --- Save CSV ---
os.makedirs(OUTPUT_DIR, exist_ok=True)
with open(filepath, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

# --- Print summary ---
total_impressions = sum(r["Impressions"] for r in rows)
total_clicks = sum(r["Clicks"] for r in rows)
total_cost = sum(r["Cost"] for r in rows)
unique_terms = len(set(r["Search Term"] for r in rows))

print(f"\n--- Summary ---")
print(f"Campaign:         {campaign_name}")
print(f"Date Range:       {start_date} to {end_date}")
print(f"Unique Terms:     {unique_terms:,}")
print(f"Total Impressions:{total_impressions:,}")
print(f"Total Clicks:     {total_clicks:,}")
print(f"Total Cost:       ${total_cost:,.2f}")
print(f"\nSaved to: {filepath}")
