"""Read public view and like counts for every posted Short (no login needed)."""
import json, re, glob, urllib.request, datetime
out = []
for f in sorted(glob.glob("posted/*.receipt.json")):
    r = json.load(open(f)); vid = r["video_id"]
    row = {"file": f.split("/")[-1], "id": vid, "title": r.get("title", ""), "uploaded_at": r.get("uploaded_at")}
    try:
        req = urllib.request.Request(f"https://www.youtube.com/watch?v={vid}&hl=en",
            headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US"})
        h = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")
        vd = h.find('"videoDetails"'); seg = h[vd:vd+20000] if vd >= 0 else ""
        m = re.search(r'"viewCount":"(\d+)"', seg) or re.search(r'"viewCount":\{"simpleText":"([\d,]+) views?"', h)
        row["views"] = int(m.group(1).replace(",", "")) if m else None
        m = re.search(r'like this video along with ([\d,]+) other', h)
        row["likes"] = int(m.group(1).replace(",", "")) + 1 if m else None
        if row["likes"] is None:
            m = re.search(r'"likeCount":"?(\d+)', h); row["likes_raw"] = int(m.group(1)) if m else None
        pass  # row["debug"] = [h[max(0,i.start()-80):i.start()+60] for i in list(re.finditer(r'viewCount|likeCount|other people', h))[:6]]
        m = re.search(r'"lengthSeconds":"(\d+)"', seg); row["seconds"] = int(m.group(1)) if m else None
    except Exception as e:
        row["error"] = str(e)[:200]
    out.append(row)
json.dump({"checked_at": datetime.datetime.utcnow().isoformat() + "Z", "videos": out}, open("stats.json", "w"), indent=1)
print(json.dumps(out, indent=1))
