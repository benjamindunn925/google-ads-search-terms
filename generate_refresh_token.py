"""
generate_refresh_token.py

Run this once to generate your Google Ads API refresh token.
It will open a browser window asking you to authorize access.
After you approve, it will print your refresh token — copy it into .env.
"""

import os
from dotenv import load_dotenv
from google_auth_oauthlib.flow import InstalledAppFlow

load_dotenv()

CLIENT_ID = os.getenv("GOOGLE_ADS_CLIENT_ID")
CLIENT_SECRET = os.getenv("GOOGLE_ADS_CLIENT_SECRET")

# The scope required for Google Ads API access
SCOPES = ["https://www.googleapis.com/auth/adwords"]

# Build the client config from your .env values
client_config = {
    "installed": {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "redirect_uris": ["http://localhost"],
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
    }
}

# Run the OAuth flow — this opens a browser window
flow = InstalledAppFlow.from_client_config(client_config, scopes=SCOPES)
credentials = flow.run_local_server(port=0)

print("\n✅ Success! Copy this refresh token into your .env file:")
print(f"\nGOOGLE_ADS_REFRESH_TOKEN={credentials.refresh_token}\n")
