"""Download all pressed-coin machine locations from the PennyCollector.com public API into build/."""
import json, os, sys, time, urllib.request

API = "https://pennycollector.com/wp-json/wp/v2/"
os.makedirs("build", exist_ok=True)


def get(url):
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (coin-map weekly update)"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r), r.headers
        except Exception as e:  # retry with backoff
            if i == 3:
                raise
            time.sleep(5 * (i + 1))


def main():
    rows, page = [], 1
    while True:
        data, h = get(f"{API}pc_location?per_page=100&page={page}&_fields=id,link,title,acf,pc_area,pc_country")
        rows += data
        total = int(h.get("X-WP-TotalPages", "1"))
        if page >= total or not data:
            break
        page += 1
        time.sleep(0.7)
    if len(rows) < 5000:
        sys.exit(f"only {len(rows)} locations; keeping the old data")
    areas = []
    for p in (1, 2, 3):
        data, h = get(f"{API}pc_area?per_page=100&page={p}&_fields=id,name")
        areas += data
        if p >= int(h.get("X-WP-TotalPages", "1")):
            break
    json.dump(rows, open("build/all.json", "w"))
    json.dump(areas, open("build/areas.json", "w"))
    print(f"world: {len(rows)} locations")


main()
