"""
list_accounts.py

Lists all client accounts under your manager (MCC) account.
Run this to find the correct customer ID to use for metric queries.
"""

import os
from dotenv import load_dotenv
from google.ads.googleads.client import GoogleAdsClient

load_dotenv()

MANAGER_CUSTOMER_ID = os.getenv("GOOGLE_ADS_CUSTOMER_ID").replace("-", "")

client = GoogleAdsClient.load_from_dict({
    "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN"),
    "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID"),
    "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET"),
    "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN"),
    "use_proto_plus": True,
    "login_customer_id": MANAGER_CUSTOMER_ID,  # Authenticate as the manager account
})

query = """
    SELECT
        customer_client.id,
        customer_client.descriptive_name,
        customer_client.level,
        customer_client.manager
    FROM customer_client
    WHERE customer_client.level = 1
    ORDER BY customer_client.descriptive_name
"""

ga_service = client.get_service("GoogleAdsService")
response = ga_service.search(customer_id=MANAGER_CUSTOMER_ID, query=query)

print(f"\n{'Account Name':<40} {'Customer ID':>15} {'Manager?':>10}")
print("-" * 70)

for row in response:
    name = row.customer_client.descriptive_name
    cid = row.customer_client.id
    is_manager = row.customer_client.manager
    print(f"{name:<40} {cid:>15} {'Yes' if is_manager else 'No':>10}")
