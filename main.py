from apify_client import ApifyClient
import json
import os
from decimal import Decimal
import pandas as pd

client = ApifyClient(os.environ["APIFY_TOKEN"])

product_urls = [
    "https://shopee.co.id/Lenovo-LOQ-15AHP11-AMD-Ryzen-7-250-RTX-5050-16GB-RAM-512GB-SSD-15.3-WUXGA-165Hz-100-sRGB-G-SYNC-Windows-11-83TN000TID-i.331894459.55218749692?extraParams=%7B%22display_model_id%22%3A386706131429%2C%22model_selection_logic%22%3A3%7D&image_ids=id-11134207-81ztp-mv6wdu90tp1efd", "https://shopee.co.id/Processor-Intel-Core-Ultra-7-270K-PLUS-3.2GHz-Up-To-5.5GHz-Box-LGA-1851-Arrow-Lake-Series-i.59402203.26545000611?extraParams=%7B%22display_model_id%22%3A297679252316%2C%22model_selection_logic%22%3A3%7D&image_ids=id-11134207-822wr-mp99bwf948b235"]

print("Loading for fetch a data...")
run = client.actor("hyperbach/shopee-scraper").call(
    run_input = {"productUrls": product_urls},
    max_total_charge_usd = Decimal("0.10"), # limit cost each running
    timeout_secs = 300, #stop after 5 minutes
    logger = None, #turn off long log
)

print("Status run", run["status"])

# accommodate scraper results
results = []

for item in client.dataset(run["defaultDatasetId"]).iterate_items():
    if item.get("record_type") != "product":
        if item.get("error") or item.get("status") != "ok":
            print("Info:", item.get("note") or item.get("message") or item.get("status"))
        continue
    
    results.append({
        "id_produk": item.get("product_id"),
        "nama_produk": item.get("title"),
        "url": item.get("url"),
        "deskripsi": item.get("description_text"),
        "harga": item.get("price"),
        "harga_terendah": item.get("price_min"),
        "harga_tertinggi": item.get("price_max"),
        "ketersediaan": item.get("availability"),
        "rating": item.get("rating"),
        "total_ulasan": item.get("review_count"),
        "kategori": item.get("category_path"),
        "gambar_produk": item.get("image"),
        "sub_gambar_produk": item.get("images"),
        "lokasi_pengiriman": item.get("ships_from")
    })
    
# print(json.dumps(results, indent=2, ensure_ascii=False))

for row in results:
    row["kategori"] = " > ".join(row["kategori"] or ())
    row["sub_gambar_produk"] = "\n".join(row["sub_gambar_produk"] or ())
    
df = pd.DataFrame(results)
df.to_excel("Shopee_products.xlsx", index=False)
print(f"{len(df)} produk disimpan ke Shopee_products.xlsx")