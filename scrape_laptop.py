import os
import json
from decimal import Decimal
from pathlib import Path
from apify_client import ApifyClient

client = ApifyClient(os.environ["APIFY_TOKEN"])

run = client.actor("hyperbach/shopee-scraper").call(
    run_input={
        "categoryUrls": ["https://shopee.co.id/laptop-cat.11044364.11044440"],
        "maxItemsPerInput": 50,
        "includeDetails": True,
    },
    max_total_charge_usd=Decimal("0.50"),
    timeout_secs=600,
    logger=None,
)

items = [
    i for i in client.dataset(run["defaultDatasetId"]).iterate_items()
    if i.get("record_type") == "product"
]

Path("data").mkdir(exist_ok=True)
Path("data/laptop_raw.json").write_text(
    json.dumps(items, indent=2, ensure_ascii=False), encoding="utf-8"
)

with_price = sum(1 for i in items if i.get("price"))
print(f"{len(items)} laptop disimpan dengan harga {with_price}.")