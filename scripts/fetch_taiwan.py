"""Download the Taiwan pressed-coin Google My Maps (KMZ) and build site/places.json + site/icons.json."""
import base64, collections, html, io, json, re, sys, urllib.request, zipfile
import xml.etree.ElementTree as ET

MID = "1prAPVKpZcauNU7ivlPQTIkTae1w"
URL = f"https://www.google.com/maps/d/kml?mid={MID}"
NS = {"k": "http://www.opengis.net/kml/2.2"}
REG = {"北區": "北部", "中部": "中部", "南部": "南部", "東部": "東部・外島", "已撤": None}
CITY = {"北部": "基隆臺北新北桃園新竹苗栗台北", "中部": "臺中彰化雲林南投台中",
        "南部": "嘉義臺南高雄屏東台南", "東部・外島": "宜蘭花蓮臺東澎湖金門連江馬祖台東"}
RINGS = {10, 11, 12, 16, 17}


def guess(n):
    for r, s in CITY.items():
        if n[:2] in s:
            return r
    return "其他"


def cat(s):
    s = s.lstrip("#")
    fixed = {"icon-1047": "removed", "icon-1125": "unknown", "icon-1197": "flag",
             "icon-1227": "park", "icon-1257": "expo"}
    if s in fixed:
        return fixed[s]
    m = re.match(r"icon-ci-(\d+)", s)
    if m:
        return "ring" if int(m.group(1)) in RINGS else "flower"
    return "other"


def fnv(s):
    x = 2166136261
    for b in s.encode():
        x = ((x ^ b) * 16777619) & 0xFFFFFFFF
    return format(x, "08x")


def clean(d):
    d = re.sub(r"<img[^>]*>", "", d)
    d = re.sub(r"<br\s*/?>", "\n", d)
    d = html.unescape(re.sub(r"<[^>]+>", "", d))
    out, skip = [], False
    for line in d.split("\n"):  # drop 資料來源 lines (and a URL right after one)
        if line.startswith("資料來源"):
            skip = True
            continue
        if skip and re.fullmatch(r"\s*https?://\S+\s*", line):
            continue
        skip = False
        out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=120).read()))
    doc = ET.fromstring(z.read("doc.kml")).find("k:Document", NS)
    out, seen = [], collections.Counter()
    for f in doc.findall("k:Folder", NS):
        reg = REG.get(f.find("k:name", NS).text[:2], "")
        for p in f.findall(".//k:Placemark", NS):
            name = (p.find("k:name", NS).text or "").strip()
            st = p.find("k:styleUrl", NS).text
            coords = p.find(".//k:coordinates", NS)
            if coords is None:
                continue
            lng, lat = [float(v) for v in coords.text.strip().split(",")[:2]]
            de = p.find("k:description", NS)
            d = clean(de.text if de is not None and de.text else "")
            m = re.search(r"機[臺台]型式[：:]\s*([^；;\n]+)", d)
            key = fnv(name)
            seen[key] += 1
            if seen[key] > 1:
                key += f"-{seen[key]}"
            ic = re.match(r"#icon-ci-(\d+)", st)
            out.append({"id": key, "n": name, "la": round(lat, 6), "lo": round(lng, 6),
                        "r": reg or guess(name), "c": cat(st), "i": int(ic.group(1)) if ic else 0,
                        "m": m.group(1).strip() if m else "", "d": d})
    if len(out) < 300:
        sys.exit(f"only {len(out)} places found; keeping the old data")
    with open("site/places.json", "w") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in out) + "\n]\n")
    icons = {}
    for n in z.namelist():
        m = re.match(r"images/icon-(\d+)\.png$", n)
        if m:
            icons[m.group(1)] = "data:image/png;base64," + base64.b64encode(z.read(n)).decode()
    if icons:
        json.dump(icons, open("site/icons.json", "w"))
    print(f"taiwan: {len(out)} places, {len(icons)} icons")


main()
