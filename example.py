"""Build a BBB lead list: trades x cities -> bbb_leads.csv plus a short summary.

Usage: python example.py "Denver, CO" "Austin, TX" -- plumber electrician
"""
import csv
import os
import sys
from collections import Counter

from apify_client import ApifyClient

FIELDS = ["name", "category", "rating", "accredited", "phone", "address", "city",
          "state", "postalCode", "country", "profileUrl", "sourceQuery", "sourceLocation"]


def main() -> None:
    args = sys.argv[1:]
    if "--" in args:
        i = args.index("--")
        locations, queries = args[:i], args[i + 1:]
    else:
        locations, queries = ["Denver, CO"], ["plumber"]

    client = ApifyClient(os.environ["APIFY_TOKEN"])
    run = client.actor("rel8ble/bbb-business-scraper").call(run_input={
        "searchQueries": queries,
        "locations": locations,
        "maxItems": 200,
    })
    rows = list(client.dataset(run["defaultDatasetId"]).iterate_items())

    with open("bbb_leads.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"{len(rows)} businesses -> bbb_leads.csv")
    per_search = Counter((r["sourceQuery"], r["sourceLocation"]) for r in rows)
    for (q, loc), n in per_search.most_common():
        print(f"  {q} in {loc}: {n}")
    if rows:
        accredited = sum(1 for r in rows if r.get("accredited"))
        print(f"Accredited: {accredited} of {len(rows)} ({accredited * 100 // len(rows)}%)")
        grades = Counter(r.get("rating") or "none" for r in rows)
        print("Grades:", ", ".join(f"{g} {n}" for g, n in grades.most_common()))


if __name__ == "__main__":
    main()
