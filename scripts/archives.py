"""Search open archives and download only rights-free items, each with a .json sidecar (source, license, credit).
Usage:
  python3 scripts/archives.py search <source|all> "<query>" [--limit 10] [--download DIR]   # all = every source in parallel
  python3 scripts/archives.py harvest-shi      # Science History OAI-PMH -> work/research/archives/shi.jsonl (their search is bot-walled)
Sources: wellcome, met, cleveland, rijks, nga, nasa, ia (Internet Archive texts before 1930), iav (IA films: Prelinger, FedFlix), shi (Science History, local index), sourcelibrary,
commons (Wikimedia Commons), si (Smithsonian), europeana, bhl. Keys in .env. All via API (loc.gov API sits behind a Cloudflare challenge, 2026-12-01); open a browser only for sites without one, and close the tab after.
sourcelibrary: originals are public domain, but its translations are CC BY-NC-SA -> quotes only (docs/guides/archive-sources.md)."""
import csv, json, os, re, sys, urllib.parse, urllib.request

UA = {"User-Agent": "clip-factory-research/1.0"}
SOURCES = ("wellcome", "met", "cleveland", "rijks", "nga", "nasa", "ia", "iav", "shi", "sourcelibrary", "commons", "si", "europeana", "bhl")
SHI = "work/research/archives/shi.jsonl"
NGA_DIR = "work/research/archives/nga"
# Usable on a monetized channel. Anything else (NC, ND, in copyright, unknown) is skipped.
FREE = ("pdm", "cc-0", "cc-by", "publicdomain", "/noc-us/", "/nkc/", "/licenses/by/")


def is_free(lic):
    lic = (lic or "").lower()
    return any(k in lic for k in FREE) and not any(k in lic for k in ("-nc", "/by-nc", "-nd", "/by-nd"))


def get(url, raw=False):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read() if raw else json.load(r)


def q(base, **params):
    return base + "?" + urllib.parse.urlencode(params, doseq=True)


def wellcome(query, n):
    d = get(q("https://api.wellcomecollection.org/catalogue/v2/images", query=query, pageSize=n,
              **{"locations.license": "pdm,cc-0,cc-by", "include": "source.contributors"}))
    for r in d["results"]:
        loc = r["locations"][0]
        yield dict(id=r["id"], title=r["source"].get("title", ""), license=loc["license"]["id"],
                   image=loc["url"].replace("/info.json", "/full/max/0/default.jpg"),
                   page=f"https://wellcomecollection.org/works/{r['source']['id']}", credit="Wellcome Collection")


def met(query, n):
    ids = get(q("https://collectionapi.metmuseum.org/public/collection/v1.1/search",
                q=query, isPublicDomain="true", hasImages="true", limit=n)).get("objectIDs") or []
    for i in ids[:n]:
        try:
            o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}")
        except urllib.error.HTTPError:  # the search index lists some withdrawn objects (404)
            continue
        if o.get("primaryImage"):
            yield dict(id=str(i), title=f"{o['title']} ({o.get('objectDate', '')})", license="cc-0" if o["isPublicDomain"] else "",
                       image=o["primaryImage"], page=o["objectURL"], credit="The Metropolitan Museum of Art")


def nasa(query, n):
    for it in get(q("https://images-api.nasa.gov/search", q=query, page_size=n))["collection"]["items"][:n]:
        m = it["data"][0]
        # NASA media is generally not copyrighted, but some items are third-party: check page_url credit.
        yield dict(id=m["nasa_id"], title=m.get("title", ""), license="publicdomain-nasa (check credit)",
                   image=next((l["href"] for l in it.get("links", []) if l.get("render") == "image"), ""),
                   page=f"https://images.nasa.gov/details/{m['nasa_id']}", credit=m.get("center", "NASA"), media=m["media_type"])


def ia(query, n):
    d = get(q("https://archive.org/advancedsearch.php", q=f"({query}) AND mediatype:texts AND year:[1400 TO 1929]",
              **{"fl[]": ["identifier", "title", "year"]}, rows=n, output="json"))
    for r in d["response"]["docs"]:
        # US public domain by publication date (before 1930); the scan itself adds no new copyright in the US.
        yield dict(id=r["identifier"], title=f"{r.get('title', '')} ({r.get('year', '')})", license="publicdomain-us-pre1930",
                   image="", page=f"https://archive.org/details/{r['identifier']}", credit="Internet Archive")


def iav(query, n):  # Internet Archive films: Prelinger (public domain) and FedFlix (US government works)
    d = get(q("https://archive.org/advancedsearch.php", q=f"({query}) AND mediatype:movies AND collection:(prelinger OR fedflix)",
              **{"fl[]": ["identifier", "title", "year", "licenseurl"]}, rows=n, output="json"))
    for r in d["response"]["docs"]:
        yield dict(id=r["identifier"], title=f"{r.get('title', '')} ({r.get('year', '')})",
                   license=r.get("licenseurl") or "publicdomain-us-gov (check credits)", image="", media="video",
                   page=f"https://archive.org/details/{r['identifier']}", credit="Internet Archive")


def cleveland(query, n):  # Cleveland Museum of Art Open Access, no key
    for r in get(q("https://openaccess-api.clevelandart.org/api/artworks/", q=query, cc0=1, has_image=1, limit=n))["data"]:
        yield dict(id=str(r["id"]), title=f"{r['title']} ({r.get('creation_date', '')})", license="cc-0",
                   image=r["images"]["web"]["url"], page=r["url"], credit="Cleveland Museum of Art")


def rijks(query, n):  # Rijksmuseum Linked Art Search, no key; only explicitly marked PD/CC0 images
    # object -> shows[VisualItem] (licence in subject_to) -> digitally_shown_by[DigitalObject] (image in access_point)
    ld = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={**UA, "Accept": "application/ld+json"}), timeout=60))
    d = get(q("https://data.rijksmuseum.nl/search/collection", title=query, imageAvailable="true"))
    hits = 0
    for ref in d.get("orderedItems", [])[:3 * n]:  # 3 requests per item: keep the scan short
        try:
            o = ld(ref["id"])
            visual = ld(o["shows"][0]["id"])
            lictext = " ".join(c.get("id", "") for r in visual.get("subject_to", []) for c in r.get("classified_as", [])).lower()
            image = ld(visual["digitally_shown_by"][0]["id"])["access_point"][0]["id"]
        except (KeyError, IndexError, urllib.error.HTTPError):
            continue
        title = next((x.get("content", "") for x in o.get("identified_by", []) if x.get("type") == "Name"), "")
        if not any(x in lictext for x in ("creativecommons.org/publicdomain/zero", "creativecommons.org/publicdomain/mark", "rightsstatements.org/vocab/noc/")):
            continue
        yield dict(id=ref["id"].rsplit("/", 1)[-1], title=title,
                   license="cc-0" if "zero" in lictext.lower() else "publicdomain", image=image,
                   page=ref["id"], credit="Rijksmuseum")
        hits += 1
        if hits >= n: return


def nga(query, n):  # NGA published CSVs cached locally; openaccess=1 images only
    os.makedirs(NGA_DIR, exist_ok=True)
    base = "https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/main/data/"
    files = {"objects.csv": "objects.csv", "published_images.csv": "published_images.csv"}
    for name, filename in files.items():
        path = os.path.join(NGA_DIR, name)
        if not os.path.exists(path):
            with urllib.request.urlopen(urllib.request.Request(base + filename, headers=UA), timeout=120) as r:
                with open(path, "wb") as out: out.write(r.read())
    objects = {}
    with open(os.path.join(NGA_DIR, "objects.csv"), encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f): objects[row.get("objectid", "")] = row
    words = query.lower().split()
    hits = 0
    with open(os.path.join(NGA_DIR, "published_images.csv"), encoding="utf-8-sig", newline="") as f:
        for image in csv.DictReader(f):
            if image.get("openaccess") != "1": continue
            obj = objects.get(image.get("depictstmsobjectid", ""), {})
            title = obj.get("title", "")
            if not title or not set(words) <= set(re.findall(r"\w+", title.lower())): continue  # whole words: "fan" must not match "enfant"
            base_iiif = image.get("iiifurl", "").rstrip("/")
            if not base_iiif: continue
            image_url = base_iiif + "/full/!2400,2400/0/default.jpg"
            oid = image.get("depictstmsobjectid", "")
            yield dict(id=oid, title=title, license="cc-0", image=image_url,
                       page=f"https://www.nga.gov/artworks/{oid}", credit="National Gallery of Art")
            hits += 1
            if hits >= n: return


def sourcelibrary(query, n):
    d = get(q("https://sourcelibrary.org/api/search", q=query, limit=n))
    for r in d["results"]:
        yield dict(id=r["book_id"], title=f"{r.get('display_title', r['title'])} ({r.get('published', '')})",
                   license="original publicdomain; translation CC BY-NC-SA (quotes only)", image="",
                   page=f"https://sourcelibrary.org/book/{r['slug']}", credit="Source Library", summary=r.get("summary", ""))


def commons(query, n):
    d = get(q("https://commons.wikimedia.org/w/api.php", action="query", format="json", generator="search",
              gsrsearch=f"filetype:bitmap {query}", gsrnamespace=6, gsrlimit=n, prop="imageinfo",
              iiprop="url|extmetadata", iiurlwidth=2400))
    for p in d.get("query", {}).get("pages", {}).values():
        ii = p["imageinfo"][0]
        meta = {k: re.sub(r"<[^>]+>", "", str(v.get("value", ""))) for k, v in ii.get("extmetadata", {}).items()}
        lic = meta.get("License", "").lower()
        # Commons codes: pd / pd-* -> public domain, cc0 -> cc-0; cc-by(-sa)-x.y pass as is
        lic = "publicdomain" if lic == "pd" or lic.startswith("pd-") else "cc-0" if lic == "cc0" else lic
        yield dict(id=p["pageid"], title=p["title"], license=lic, image=ii.get("thumburl") or ii["url"],
                   page=ii["descriptionurl"], credit=meta.get("Artist", "Wikimedia Commons")[:200])


def si(query, n):  # Smithsonian Open Access, key from api.data.gov (DATAGOV_API_KEY in .env)
    d = get(q("https://api.si.edu/openaccess/api/v1.0/search", q=f"{query} AND online_media_type:Images", rows=min(100, n * 5),
              api_key=os.environ["DATAGOV_API_KEY"]))
    for r in d["response"]["rows"]:
        dnr = r["content"].get("descriptiveNonRepeating", {})
        m = next((m for m in dnr.get("online_media", {}).get("media", []) if m.get("type") == "Images"), None)
        if not m: continue
        n -= 1
        if n < 0: return
        acc = (m.get("usage") or {}).get("access", "")
        yield dict(id=r["id"], title=r["title"], license="cc-0" if acc == "CC0" else acc, image=m.get("content", ""),
                   page=dnr.get("record_link") or dnr.get("guid", ""), credit=f"Smithsonian {r.get('unitCode', '')}")


def europeana(query, n):  # key EUROPEANA_API_KEY; reusability=open = PD / CC0 / CC BY / CC BY-SA
    d = get(q("https://api.europeana.eu/record/v2/search.json", wskey=os.environ["EUROPEANA_API_KEY"], query=query, rows=n,
              reusability="open", media="true"))
    for i in d.get("items", []):
        yield dict(id=i["id"].strip("/").replace("/", "_"), title=" / ".join(i.get("title", [])[:1]), license=(i.get("rights") or [""])[0],
                   image=(i.get("edmIsShownBy") or [""])[0], page=i["guid"].split("?")[0], credit=(i.get("dataProvider") or ["Europeana"])[0])


def bhl(query, n):  # Biodiversity Heritage Library, key BHL_API_KEY; books, US public domain before 1930
    d = get(q("https://www.biodiversitylibrary.org/api3", op="PublicationSearch", searchterm=query, format="json",
              apikey=os.environ["BHL_API_KEY"]))
    for r in (d.get("Result") or [])[:n]:
        year = re.search(r"\d{4}", r.get("PublicationDate", "") or "")
        old = year and int(year.group()) < 1930
        yield dict(id=r.get("ItemID") or r.get("TitleID"), title=f"{r.get('Title', '')} ({r.get('PublicationDate', '')})",
                   license="publicdomain-us-pre1930" if old else "check", image="", page=r.get("ItemUrl") or r.get("TitleUrl", ""),
                   credit="Biodiversity Heritage Library")


def shi(query, n):
    if not os.path.exists(SHI):
        sys.exit(f"no {SHI}: run harvest-shi first")
    words = query.lower().split()
    hits = 0
    for line in open(SHI):
        r = json.loads(line)
        if all(w in r["text"] for w in words):
            yield {k: v for k, v in r.items() if k != "text"}
            hits += 1
            if hits >= n: return


def harvest_shi():
    os.makedirs(os.path.dirname(SHI), exist_ok=True)
    url, count = q("https://digital.sciencehistory.org/oai", verb="ListRecords", metadataPrefix="oai_dc"), 0
    with open(SHI, "w") as out:
        while url:
            x = get(url, raw=True).decode()
            for rec in x.split("<record>")[1:]:
                f = lambda tag: [re.sub(r"<[^>]+>", "", m).strip() for m in re.findall(rf"<{tag}>(.*?)</{tag}>", rec, re.S)]
                page, title = (f("dc:identifier") or [""])[0], (f("dc:title") or [""])[0]
                r = dict(id=page.rsplit("/", 1)[-1], title=f"{title} ({', '.join(f('dc:date'))})", license=(f("dc:rights") or [""])[0],
                         image=(f("edm:object") or [""])[0], page=page, credit="Science History Institute")
                r["text"] = " ".join([title] + f("dc:subject") + f("dc:description")).lower()
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
                count += 1
            tok = re.search(r"<resumptionToken[^>]*>([^<]+)</resumptionToken>", x)
            url = q("https://digital.sciencehistory.org/oai", verb="ListRecords", resumptionToken=tok.group(1)) if tok else None
            print(count, end="\r", file=sys.stderr, flush=True)
    print(f"{count} records -> {SHI}")


def download(r, d):
    os.makedirs(d, exist_ok=True)
    base = os.path.join(d, re.sub(r"\W+", "_", f"{r['source']}_{r['id']}"))
    with urllib.request.urlopen(urllib.request.Request(r["image"], headers=UA), timeout=120) as resp:
        if not resp.headers.get_content_type().startswith("image/"):  # e.g. Met images sit behind a bot wall
            return f"not downloaded ({resp.headers.get_content_type()}), open the page"
        data = resp.read()
    with open(base + ".jpg", "wb") as f:
        f.write(data)
    json.dump(r, open(base + ".json", "w"), ensure_ascii=False, indent=1)
    return base + ".jpg"


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["harvest-shi"]:
        harvest_shi(); sys.exit()
    src, query = a[1], a[2]
    n = int(a[a.index("--limit") + 1]) if "--limit" in a else 10
    dest = a[a.index("--download") + 1] if "--download" in a else None
    def run(s):  # one source -> list of output lines; a dead source or missing key never stops the others
        try:
            out = []
            for r in globals()[s](query, n):
                r["source"] = s
                ok = is_free(r["license"])
                line = f"{s:13} {'FREE' if ok else 'skip'} | {r['license']} | {r['title'][:90]} | {r['page']}"
                if dest and ok and r.get("image") and r.get("media", "image") == "image":
                    line += " -> " + download(r, dest)
                out.append(line)
            return out
        except KeyError as e:
            return [f"{s:13} no key {e} in .env"]
        except Exception as e:
            return [f"{s:13} error: {type(e).__name__}: {e}"]

    if src == "all":
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(len(SOURCES)) as pool:
            for lines in pool.map(run, SOURCES):
                if lines:
                    print("\n".join(lines))
    else:
        print("\n".join(run(src)))


def _selftest():
    assert is_free("pdm") and is_free("cc-by") and is_free("http://creativecommons.org/publicdomain/mark/1.0/")
    assert is_free("http://rightsstatements.org/vocab/NoC-US/1.0/") and is_free("publicdomain-us-pre1930")
    assert not is_free("cc-by-nc") and not is_free("http://rightsstatements.org/vocab/InC/1.0/") and not is_free("")
    assert not is_free("original publicdomain; translation CC BY-NC-SA (quotes only)")
