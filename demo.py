"""
demo.py

Quick demo — pulls Cost, Impressions, and CTR for a single campaign
for a given date range using the Google Ads API.
"""

import os
from dotenv import load_dotenv
from google.ads.googleads.client import GoogleAdsClient

load_dotenv()

# --- Config ---
CUSTOMER_ID = os.getenv("GOOGLE_ADS_CUSTOMER_ID").replace("-", "")  # Strip dashes

# --- Build the client from .env credentials ---
client = GoogleAdsClient.load_from_dict({
    "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN"),
    "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID"),
    "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET"),
    "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN"),
    "use_proto_plus": True,
})

# --- GAQL Query ---
query = """
    SELECT
        campaign.id,
        campaign.name,
        metrics.cost_micros,
        metrics.impressions,
        metrics.ctr
    FROM campaign
    WHERE campaign.id = 23497770436
      AND segments.date BETWEEN '2026-02-01' AND '2026-02-28'
"""

# --- Run the query ---
ga_service = client.get_service("GoogleAdsService")
response = ga_service.search(customer_id=CUSTOMER_ID, query=query)

# --- Print results ---
print(f"\n{'Campaign':<30} {'Impressions':>12} {'Cost':>10} {'CTR':>8}")
print("-" * 65)

for row in response:
    campaign_name = row.campaign.name
    impressions = row.metrics.impressions
    cost = row.metrics.cost_micros / 1_000_000  # Convert micros to dollars
    ctr = row.metrics.ctr * 100  # Convert to percentage

    print(f"{campaign_name:<30} {impressions:>12,} ${cost:>9,.2f} {ctr:>7.2f}%")
