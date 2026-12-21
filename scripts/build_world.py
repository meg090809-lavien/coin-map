"""Turn build/all.json + build/geo.json into site/world/<code>.json files and site/world/index.json."""
import collections, html, json, re

C = json.load(open("scripts/countries.json"))
L = json.load(open("build/all.json"))
G = json.load(open("build/geo.json"))
AREAS = {a["id"]: a["name"] for a in json.load(open("build/areas.json"))}
ST = {'Alabama':'阿拉巴馬州','Alaska':'阿拉斯加州','Arizona':'亞利桑那州','Arkansas':'阿肯色州','California':'加州','Colorado':'科羅拉多州','Connecticut':'康乃狄克州','Delaware':'德拉瓦州','Florida':'佛羅里達州','Georgia':'喬治亞州','Hawaii':'夏威夷州','Idaho':'愛達荷州','Illinois':'伊利諾州','Indiana':'印第安納州','Iowa':'愛荷華州','Kansas':'堪薩斯州','Kentucky':'肯塔基州','Louisiana':'路易斯安那州','Maine':'緬因州','Maryland':'馬里蘭州','Massachusetts':'麻薩諸塞州','Michigan':'密西根州','Minnesota':'明尼蘇達州','Mississippi':'密西西比州','Missouri':'密蘇里州','Montana':'蒙大拿州','Nebraska':'內布拉斯加州','Nevada':'內華達州','New Hampshire':'新罕布夏州','New Jersey':'紐澤西州','New Mexico':'新墨西哥州','New York':'紐約州','North Carolina':'北卡羅來納州','North Dakota':'北達科他州','Ohio':'俄亥俄州','Oklahoma':'奧克拉荷馬州','Oregon':'奧勒岡州','Pennsylvania':'賓夕法尼亞州','Rhode Island':'羅德島州','South Carolina':'南卡羅來納州','South Dakota':'南達科他州','Tennessee':'田納西州','Texas':'德克薩斯州','Utah':'猶他州','Vermont':'佛蒙特州','Virginia':'維吉尼亞州','Washington':'華盛頓州','Washington DC':'華盛頓特區','West Virginia':'西維吉尼亞州','Wisconsin':'威斯康辛州','Wyoming':'懷俄明州'}
UK = {'England': '英格蘭', 'Scotland': '蘇格蘭', 'Wales': '威爾斯', 'Northern Ireland': '北愛爾蘭'}


def txt(h):
    h = re.sub(r"<br\s*/?>|</p>", "\n", h or "")
    h = html.unescape(re.sub(r"<[^>]+>", "", h))
    h = re.sub(r"\n{3,}", "\n\n", h).strip()
    return h[:500] + ("…" if len(h) > 500 else "")


by = collections.defaultdict(list)
for x in L:
    a = x.get("acf") or {}
    c = a.get("country", "")
    if c not in C or c == "Taiwan":
        continue
    g = G.get(str(x["id"]), {})
    city = a.get("city") or ""
    if c == "United States":
        reg = next((AREAS[i] for i in x.get("pc_area", []) if i in AREAS), a.get("state", ""))
        reg = ST.get(reg, reg)
    elif c in UK:
        reg = UK[c]
    else:
        reg = re.split(r"\s+-\s+|,|\(", city)[0].strip()
    zh = C[c]["zh"]
    addr = ", ".join(v for v in [a.get("address"), city, a.get("state"), a.get("zip"), c] if v)
    zloc = " ".join(v for v in [zh, reg if (c == "United States" or c in UK) else ""] if v)
    by[C[c]["iso"].lower()].append({
        "id": "pc" + str(x["id"]), "n": html.unescape(x["title"]["rendered"]),
        "la": None if g.get("la") is None else round(g["la"], 5),
        "lo": None if g.get("lo") is None else round(g["lo"], 5),
        "q": g.get("q") or "", "r": reg, "s": a.get("status", ""), "a": addr, "z": zloc,
        "m": a.get("designs_summary") or "", "u": a.get("last_updated") or "",
        "d": txt(a.get("machine_notes")), "l": x.get("link", "")})

zhname = {v["iso"].lower(): v["zh"] for v in C.values()}
idx = []
for k, arr in sorted(by.items(), key=lambda kv: -len(kv[1])):
    arr.sort(key=lambda o: o["id"])
    with open(f"site/world/{k}.json", "w") as fh:
        fh.write("[\n" + ",\n".join(json.dumps(o, ensure_ascii=False, separators=(",", ":")) for o in arr) + "\n]\n")
    idx.append({"k": k, "zh": zhname[k], "n": len(arr), "act": sum(o["s"] in ("Active", "Out of Order") for o in arr)})
json.dump(idx, open("site/world/index.json", "w"), ensure_ascii=False)
print(f"world files: {len(idx)} countries, {sum(i['n'] for i in idx)} locations")
