"""Niche scan over the YouTube Data API: for each query, top videos of the last N days split into Shorts / long,
with channel size, so outliers (small channel, big views) stand out.
Usage: python3 scripts/niche_scan.py queries.json out.json [--days 90]
queries.json: {"niche": ["query", ...], ...}. Cost: ~102 quota units per query (search 100 + videos/channels)."""
import json, re, sys, statistics, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

TOKEN = str(__import__("pathlib").Path.home() / ".youtube-mcp/token.json")
API = "https://www.googleapis.com/youtube/v3/"


def access_token():
    t = json.load(open(TOKEN))
    body = urllib.parse.urlencode({"client_id": t["client_id"], "client_secret": t["client_secret"],
                                   "refresh_token": t["refresh_token"], "grant_type": "refresh_token"}).encode()
    return json.load(urllib.request.urlopen(t["token_uri"], body, timeout=30))["access_token"]


def get(tok, path, **q):
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(q), headers={"Authorization": "Bearer " + tok})
    return json.load(urllib.request.urlopen(req, timeout=30))


def seconds(iso):  # PT1H2M3S
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m: return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def scan(tok, query, after):
    ids = [i["id"]["videoId"] for i in get(tok, "search", part="id", q=query, type="video", order="viewCount",
                                            publishedAfter=after, maxResults=50, regionCode="US",
                                            relevanceLanguage="en").get("items", [])]
    if not ids: return []
    vids = get(tok, "videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]
    chans = {c["id"]: c for c in get(tok, "channels", part="statistics,snippet",
                                     id=",".join({v["snippet"]["channelId"] for v in vids}))["items"]}
    out = []
    for v in vids:
        c = chans.get(v["snippet"]["channelId"], {})
        subs = int(c.get("statistics", {}).get("subscriberCount", 0) or 0)
        views = int(v["statistics"].get("viewCount", 0))
        dur = seconds(v["contentDetails"]["duration"])
        out.append({"id": v["id"], "title": v["snippet"]["title"], "channel": v["snippet"]["channelTitle"],
                    "published": v["snippet"]["publishedAt"][:10], "views": views, "dur": dur,
                    "short": dur <= 180, "subs": subs, "ch_videos": int(c.get("statistics", {}).get("videoCount", 0) or 0),
                    "ch_created": c.get("snippet", {}).get("publishedAt", "")[:10],
                    "ratio": round(views / max(subs, 100), 1)})
    return out


def summary(rows):
    def part(rs):
        if not rs: return {"n": 0}
        v = [r["views"] for r in rs]
        small = [r for r in rs if r["subs"] < 50_000 and r["views"] >= 100_000]
        return {"n": len(rs), "median_views": int(statistics.median(v)), "top": max(v),
                "over_100k": sum(x >= 100_000 for x in v), "small_ch_hits": len(small),
                "small_ch_hit_channels": sorted({r["channel"] for r in small})}
    return {"shorts": part([r for r in rows if r["short"]]), "long": part([r for r in rows if not r["short"]])}


if __name__ == "__main__":
    qfile, out = sys.argv[1], sys.argv[2]
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 90
    after = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    tok, res = access_token(), {}
    for niche, qs in json.load(open(qfile)).items():
        rows = {}
        for q in qs:
            for r in scan(tok, q, after): rows[r["id"]] = r | {"query": q}
        rows = sorted(rows.values(), key=lambda r: -r["views"])
        res[niche] = {"summary": summary(rows), "videos": rows}
        s = res[niche]["summary"]
        print(f"{niche}: shorts {s['shorts']} | long {s['long']}", flush=True)
    json.dump(res, open(out, "w"), ensure_ascii=False, indent=1)
