"""
google_ads.py — Google Ads reporting tools for the MCP server.

Registers the following tools:
  1. gads_search_terms — pulls search term performance for a campaign and date range

All tools are read-only. No data is created or modified.
"""
import os
import csv
import re
from typing import Optional

from mcp.server.fastmcp import FastMCP

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "search_terms_data")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _init_client():
    """
    Builds and returns a GoogleAdsClient using credentials from environment variables.
    """
    from google.ads.googleads.client import GoogleAdsClient

    customer_id = os.getenv("GOOGLE_ADS_CUSTOMER_ID", "").replace("-", "")

    return GoogleAdsClient.load_from_dict({
        "developer_token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN"),
        "client_id": os.getenv("GOOGLE_ADS_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_ADS_CLIENT_SECRET"),
        "refresh_token": os.getenv("GOOGLE_ADS_REFRESH_TOKEN"),
        "login_customer_id": customer_id,
        "use_proto_plus": True,
    })


def _customer_id():
    """Returns the customer ID with dashes stripped."""
    return os.getenv("GOOGLE_ADS_CUSTOMER_ID", "").replace("-", "")


def _save_csv(rows: list[dict], campaign_name: str, start_date: str, end_date: str) -> str:
    """
    Saves rows to a CSV file in the search_terms_data/ folder.
    Returns the file path.
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    safe_name = re.sub(r"[^\w\-]", "-", campaign_name).strip("-")
    filename = f"{safe_name}_{start_date}_{end_date}.csv"
    filepath = os.path.join(OUTPUT_DIR, filename)

    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

    return filepath


# ---------------------------------------------------------------------------
# Tool registration
# ---------------------------------------------------------------------------

def register_tools(mcp: FastMCP):

    @mcp.tool()
    def gads_search_terms(
        campaign: str,
        start_date: str,
        end_date: str,
    ) -> str:
        """
        Pull search term performance data for a Google Search campaign.

        Saves results to a CSV and returns the data for analysis.

        Args:
            campaign:   Campaign ID (numeric) or campaign name (string)
            start_date: Start of date range in YYYY-MM-DD format
            end_date:   End of date range in YYYY-MM-DD format
        """
        client = _init_client()
        cid = _customer_id()

        # Determine whether the input is an ID or a name
        if campaign.strip().isdigit():
            campaign_filter = f"AND campaign.id = {campaign.strip()}"
        else:
            campaign_filter = f"AND campaign.name = '{campaign.strip()}'"

        query = f"""
            SELECT
                search_term_view.search_term,
                campaign.name,
                ad_group.name,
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

        ga_service = client.get_service("GoogleAdsService")
        response = ga_service.search(customer_id=cid, query=query)

        rows = []
        campaign_name = ""

        for row in response:
            campaign_name = row.campaign.name
            cost = row.metrics.cost_micros / 1_000_000
            ctr = row.metrics.ctr * 100
            avg_cpc = row.metrics.average_cpc / 1_000_000

            rows.append({
                "Search Term": row.search_term_view.search_term,
                "Campaign": campaign_name,
                "Ad Group": row.ad_group.name,
                "Impressions": row.metrics.impressions,
                "Clicks": row.metrics.clicks,
                "Cost": round(cost, 2),
                "CTR (%)": round(ctr, 2),
                "Avg CPC": round(avg_cpc, 2),
            })

        if not rows:
            return "No data returned. Check your campaign name/ID and date range."

        # Save CSV
        filepath = _save_csv(rows, campaign_name, start_date, end_date)

        # Build summary
        total_impressions = sum(r["Impressions"] for r in rows)
        total_clicks = sum(r["Clicks"] for r in rows)
        total_cost = sum(r["Cost"] for r in rows)
        unique_terms = len(set(r["Search Term"] for r in rows))

        # Format rows as a readable table for Claude to analyze
        header = " | ".join(rows[0].keys())
        divider = "-" * len(header)
        table_rows = "\n".join(" | ".join(str(v) for v in r.values()) for r in rows)

        return f"""
Campaign: {campaign_name}
Date Range: {start_date} to {end_date}
Unique Search Terms: {unique_terms:,}
Total Impressions: {total_impressions:,}
Total Clicks: {total_clicks:,}
Total Cost: ${total_cost:,.2f}
CSV saved to: {filepath}

--- Search Term Data ---
{header}
{divider}
{table_rows}
"""
