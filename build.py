"""Reads every source in config.py and builds a static site in ./site"""
import hashlib
import html
import json
import re
import shutil
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import feedparser

import config
import sources

ROOT = Path(__file__).parent
OUT = ROOT / "site"
NOW = datetime.now(timezone.utc)
UA = "Mozilla/5.0 (compatible; MyNewsReader/1.0)"

# ---------------------------------------------------------------- fetching

def fetch(url, headers=None, limit=None):
    if not url.startswith("http"):  # local file (used for testing)
        return Path(url).read_bytes()
    h = {"User-Agent": UA, "Accept-Language": "en"}
    h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=25) as r:
        return r.read(limit) if limit else r.read()


def gnews_url(q, lang, hours):
    hl, gl, ceid = {"tr": ("tr", "TR", "TR:tr"), "en": ("en-US", "US", "US:en")}[lang]
    qs = urllib.parse.urlencode({"q": f"{q} when:{hours}h", "hl": hl, "gl": gl, "ceid": ceid})
    return "https://news.google.com/rss/search?" + qs


def youtube_feed_url(src):
    cid = src.get("channel_id")
    if not cid:
        page = fetch("https://www.youtube.com/" + src["handle"],
                     {"Cookie": "CONSENT=YES+1"}).decode("utf-8", "ignore")
        m = (re.search(r'rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', page)
             or re.search(r'"externalId":"(UC[\w-]{22})"', page)
             or re.search(r'"channelId":"(UC[\w-]{22})"', page))
        if not m:
            raise RuntimeError("could not find the channel id for " + src["handle"])
        cid = m.group(1)
    return "https://www.youtube.com/feeds/videos.xml?channel_id=" + cid


def label(src):
    return src.get("name") or src.get("q") or src.get("handle") or src.get("url") or "?"


def pick_image(e):
    cands = []
    for k in ("media_content", "media_thumbnail"):
        for m in e.get(k, []) or []:
            typ, med = m.get("type") or "", m.get("medium") or ""
            if k == "media_content" and not (med == "image" or typ.startswith("image") or (not typ and not med)):
                continue
            try:
                w = int(m.get("width") or 0)
            except ValueError:
                w = 0
            cands.append((w, m.get("url")))
    for l in e.get("enclosures", []) or []:
        if "image" in (l.get("type") or ""):
            cands.append((0, l.get("href")))
    blob = (e.get("summary", "") or "") + " ".join(c.get("value", "") for c in e.get("content", []) or [])
    m = re.search(r'<img[^>]+src=["\']([^"\']+)', blob)
    if m:
        cands.append((0, m.group(1)))
    cands = [c for c in cands if c[1] and c[1].startswith("http") and not c[1].lower().endswith(".gif")]
    if not cands:
        return ""
    url = max(cands, key=lambda c: c[0])[1]
    return url.replace("/standard/240/", "/standard/976/")  # BBC: ask for the bigger picture


def og_image(url):
    """Look inside an article page for its main picture (og:image)."""
    try:
        page = fetch(url, limit=300000).decode("utf-8", "ignore")
    except Exception:
        return ""
    for pat in (r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*content=["\']([^"\']+)',
                r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)["\']'):
        m = re.search(pat, page)
        if m:
            return urllib.parse.urljoin(url, html.unescape(m.group(1)))
    return ""


def load_source(src, hours):
    kind = src["type"]
    if kind == "gnews":
        url = gnews_url(src["q"], src.get("lang", "en"), hours)
    elif kind == "youtube":
        url = youtube_feed_url(src)
    else:
        url = src["url"]
    feed = feedparser.parse(fetch(url))
    if not feed.entries and feed.bozo:
        raise RuntimeError("not a readable feed")
    cutoff = NOW - timedelta(hours=hours)
    items = []
    for e in feed.entries:
        title = html.unescape(re.sub(r"\s+", " ", e.get("title", ""))).strip()
        link = e.get("link")
        if not title or not link:
            continue
        stamp = e.get("published_parsed") or e.get("updated_parsed")
        dt = datetime(*stamp[:6], tzinfo=timezone.utc) if stamp else NOW
        if dt < cutoff or dt > NOW + timedelta(hours=2):
            continue
        if src.get("keywords"):
            text = norm(title + " " + e.get("summary", ""))
            if not any(match(k, text) for k in src["keywords"]):
                continue
        if kind == "gnews":
            outlet = (e.get("source") or {}).get("title") or "Google News"
            if title.endswith(" - " + outlet):
                title = title[: -len(outlet) - 3]
        elif kind == "youtube":
            outlet = src.get("name") or feed.feed.get("title") or "YouTube"
        else:
            outlet = src.get("name") or feed.feed.get("title") or urllib.parse.urlparse(url).netloc
        items.append({"title": title, "link": link, "outlet": outlet, "dt": dt,
                      "youtube": kind == "youtube", "img": pick_image(e),
                      "text": re.sub(r"<[^>]+>", " ", e.get("summary", "") or "")[:400]})
    return items

# ---------------------------------------------------------------- grouping

STOP = set("""the and for with from that this have has had was were are been will would could should about after
before over into out new says said say its their his her she they you your not but all can more than also
amid what who how why when where which while just now news live video watch update updates
ile ve bir bu için gibi daha çok kadar sonra önce ama veya olan oldu oldu. dedi son dakika haberi haber
haberleri video canlı izle nin nın nun nün den dan ten tan de da""".split())


def norm(s):
    """Lower-case and strip accents so Turkish and English text match either way (ç=c, ş=s, ı=i...)."""
    s = s.replace("İ", "i").replace("I", "i").replace("ı", "i")
    s = unicodedata.normalize("NFKD", s.casefold())
    return "".join(ch for ch in s if not unicodedata.combining(ch))


def tokens(title):
    out = set()
    for w in re.findall(r"\w+", norm(title)):
        if len(w) < 3 or w in STOP:
            continue
        out.add(w[:6])  # crude stemming that works for English and Turkish
    return out


@lru_cache(maxsize=None)
def _pattern(kw):
    whole = kw.startswith("=")
    k = norm(kw.lstrip("="))
    return re.compile(r"(?<!\w)" + re.escape(k) + (r"(?!\w)" if whole else ""))


def match(kw, text):
    """True if keyword appears at the start of a word in (already normalised) text."""
    return _pattern(kw).search(text) is not None


def similar(a, b):
    inter = len(a & b)
    return inter >= 3 or (inter >= 2 and inter / len(a | b) >= 0.4)


def cluster(items, dedupe=True):
    """Group articles about the same story. Returns a list of clusters (newest first)."""
    toks = [tokens(i["title"]) for i in items]
    parent = list(range(len(items)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if abs((items[i]["dt"] - items[j]["dt"]).total_seconds()) < 3 * 86400 \
                    and similar(toks[i], toks[j]):
                parent[find(i)] = find(j)
    groups = {}
    for i, it in enumerate(items):
        groups.setdefault(find(i), []).append(it)
    result = []
    for g in groups.values():
        g.sort(key=lambda x: x["dt"], reverse=True)
        if not dedupe:
            result.append(g)
            continue
        seen, uniq = set(), []
        for it in g:  # one entry per outlet
            if it["outlet"] not in seen:
                seen.add(it["outlet"])
                uniq.append(it)
        result.append(uniq)
    return result

# ---------------------------------------------------------------- build

def section_hours(section):
    return min(section.get("hours", config.MAX_AGE_HOURS), config.MAX_AGE_HOURS)


def classify(c, subcats, fallback="Other"):
    """Pick the subcategory whose keywords match the story best."""
    titles = norm(" ".join(i["title"] for i in c["items"]))
    texts = norm(" ".join(i["text"] for i in c["items"]))
    best, top = fallback, 0
    for sc in subcats:
        score = sum(3 for k in sc["keywords"] if match(k, titles)) + sum(1 for k in sc["keywords"] if match(k, texts))
        if score > top:
            best, top = sc["name"], score
    return best


DROPPED = {}  # section id -> [(headline, reason)], shown at the bottom of the page


def raw_items(section, pool_results):
    """Every usable article of a section (after the filters, without duplicates)."""
    items, seen, dropped = [], set(), []
    exclude, require = section.get("exclude", []), section.get("require", [])
    for src, res in pool_results:
        if isinstance(res, Exception):
            continue
        for it in res:
            text = norm(it["title"] + " " + it.get("text", ""))
            if exclude and any(match(x, text) for x in exclude):
                dropped.append((it["title"], "other sport or team"))
                continue
            if require and not any(match(x, text) for x in require):
                dropped.append((it["title"], "no football or club words"))
                continue
            key = re.sub(r"\W+", "", it["title"].casefold())
            if key in seen or it["link"] in seen:
                continue
            seen.update([key, it["link"]])
            items.append(it)
    if exclude or require:
        DROPPED[section["id"]] = dropped
    return items


def collect(section, pool_results):
    """All stories of a section, grouped by event, best first (no length limit yet)."""
    items = raw_items(section, pool_results)
    minimum = section.get("min_sources", 1)
    subcats = section.get("subcategories", [])
    clusters = []
    for c in cluster(items):
        if len(c) < minimum:
            continue
        d = {"items": c, "img": next((i["img"] for i in c if i["img"]), "")}
        d["sub"] = classify(d, subcats, section.get("fallback", "Other")) if subcats else None
        clusters.append(d)
    if minimum > 1:
        clusters.sort(key=lambda c: (len(c["items"]), c["items"][0]["dt"]), reverse=True)
    else:
        clusters.sort(key=lambda c: c["items"][0]["dt"], reverse=True)
    return clusters


def lead_first(clusters, ranked):
    """Lead story: among the newest few, prefer one with a picture and many outlets."""
    if ranked or not clusters:
        return clusters
    lead = max(clusters[:8], key=lambda c: (bool(c["img"]), len(c["items"])))
    return [lead] + [c for c in clusters if c is not lead]


def make_blocks(section, pool):
    """[(key, label, clusters)] - the 'All' tab first, then one per subcategory that has stories."""
    ranked = section.get("min_sources", 1) > 1
    n = section.get("max_items", 30)
    blocks = [("all", "All", lead_first(pool, ranked)[:n])]
    if section.get("subcategories"):
        for name in [sc["name"] for sc in section["subcategories"]] + ["Other"]:
            cl = [c for c in pool if c["sub"] == name]
            if cl:
                blocks.append(("s%d" % len(blocks), name, lead_first(cl, ranked)[:n]))
    return blocks


def add_missing_images(cluster_lists):
    """For the top stories without a picture, look inside the article page for one."""
    todo, done = [], set()
    for clusters in cluster_lists:
        for c in clusters[:8]:
            if c["img"] or id(c) in done:
                continue
            done.add(id(c))
            urls = [i["link"] for i in c["items"] if "news.google.com" not in i["link"]][:2]
            if urls:
                todo.append((c, urls))

    def work(job):
        c, urls = job
        for u in urls:
            img = og_image(u)
            if img:
                c["img"] = img
                return

    with ThreadPoolExecutor(max_workers=10) as pool:
        list(pool.map(work, todo))


# ---------------------------------------------------------------- extras: trending, labels, data

TREND_STOP = set("""people world year years first last other could their there while still amid during against between
through under three four five those these being into than just like back make made take need more most many some report
reports reportedly officials official says said will after before about over today latest live video watch update new
news week weeks month months time times says say tells told may might must also very much even only both each every
should would where what when which who whom whose whether here then them they have been were with from this that your""".split())


def flat(s):
    return " " + re.sub(r"[^a-z0-9]+", " ", norm(s)).strip() + " "


def key_of(name):
    return re.sub(r"[^a-z0-9]+", " ", norm(name)).strip()


def compute_trending(articles):
    cutoff = NOW - timedelta(hours=getattr(config, "TRENDING_HOURS", 24))
    need = getattr(config, "TRENDING_MIN_OUTLETS", 3)
    stems = {}
    only = getattr(config, "TRENDING_FROM", [])
    for a in articles:
        if a["dt"] < cutoff or (only and a["sec"] not in only):
            continue
        for w in set(re.findall(r"\w+", a["title"])):
            k = key_of(w)
            if len(k) < 4 or k.isdigit() or k in STOP or k in TREND_STOP:
                continue
            d = stems.setdefault(k[:6], {"out": set(), "forms": Counter()})
            d["out"].add(a["outlet"])
            d["forms"][w] += 1
    ranked = sorted(((len(d["out"]), k) for k, d in stems.items() if len(d["out"]) >= need), reverse=True)
    return [{"w": stems[k]["forms"].most_common(1)[0][0], "n": n} for n, k in ranked[:14]]


def build_label_table():
    return {key_of(name): list(v) for name, v in sources.INFO.items()}


def label_for(table, outlet):
    n, best = key_of(outlet), None
    for k in table:
        if (n == k or n.startswith(k + " ")) and (best is None or len(k) > len(best)):
            best = k
    return best


# ---------------------------------------------------------------- background photos

COMMONS_UA = "MyNewsReader/1.0 (personal news page on GitHub Pages; python-urllib)"


def download_photo(key, candidates):
    """Download the first working photo from Wikimedia Commons into site/backgrounds.
    Returns (web path, credit text, file name) or None."""
    for name, credit in candidates:
        for width in (1920, 1280, 960):  # smaller if the original isn't that wide
            url = ("https://commons.wikimedia.org/wiki/Special:FilePath/"
                   + urllib.parse.quote(name.replace(" ", "_")) + f"?width={width}")
            try:
                data = fetch(url, {"User-Agent": COMMONS_UA}, limit=8_000_000)
            except Exception:
                continue
            is_jpg = data[:3] == b"\xff\xd8\xff"
            is_png = data[:8] == b"\x89PNG\r\n\x1a\n"
            if len(data) < 20000 or len(data) >= 8_000_000 or not (is_jpg or is_png):
                continue
            folder = OUT / "backgrounds"
            folder.mkdir(parents=True, exist_ok=True)
            fname = f"{key}-photo{'.jpg' if is_jpg else '.png'}"
            (folder / fname).write_bytes(data)
            return f"backgrounds/{fname}", credit, name
    return None


def resolve_backgrounds(items):
    """items: [(key, display name, section dict or None, photo candidates)].
    Returns ({key: web path}, [credits], [health rows])."""
    def run(item):
        key, _, sec, photos = item
        own = (sec or {}).get("background")
        if own:
            return item, ("own", own, None, None)
        got = download_photo(key, photos) if photos else None
        return item, ("photo",) + got if got else ("none", None, None, None)

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(run, items))
    paths, credits, health = {}, [], []
    for (key, label_, sec, photos), (kind, path, credit, name) in results:
        if kind == "own":
            paths[key] = path
            health.append((label_, "Background: your own file", True, path))
        elif kind == "photo":
            paths[key] = path
            credits.append((label_, credit, name))
            health.append((label_, "Background photo", True, name))
        else:
            paths[key] = f"backgrounds/{key}.svg"
            health.append((label_, "Background photo", False,
                           "download failed - showing the drawn illustration instead"))
    return paths, credits, health


# ---------------------------------------------------------------- rendering

def esc(s):
    return html.escape(s, quote=True)


BOOKMARK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1z"/></svg>')


def render_item(c, mode, topic, ctx):
    items = c["items"]
    top = items[0]
    cid = hashlib.sha1(top["link"].encode()).hexdigest()[:10]
    ts = int(top["dt"].timestamp())
    gid = ctx["gid"].get(top["link"])
    outlets = sorted({i["outlet"] for i in items})
    data = {"id": cid, "title": top["title"], "link": top["link"], "outlet": top["outlet"],
            "img": c["img"], "ts": ts, "topic": topic, "g": gid}
    img = ""
    if c["img"]:
        img = (f'<a class="media" href="{esc(top["link"])}" target="_blank" rel="noopener noreferrer" tabindex="-1">'
               f'<img src="{esc(c["img"])}" alt="" loading="lazy" referrerpolicy="no-referrer"></a>')
    kick = f'<button type="button" class="src" data-o="{esc(top["outlet"])}">{esc(top["outlet"])}</button>'
    if top["youtube"]:
        kick += '<span class="yt">video</span>'
    kick += '<time data-ts="%d"></time>' % ts
    pills = ""
    n_out = ctx["gsize"].get(gid, 1)
    if n_out >= 2:
        pills += f'<button type="button" class="pill cmp">Compare {n_out}</button>'
    pills += '<button type="button" class="pill fs" aria-pressed="false">Follow story</button>'
    pills += '<button type="button" class="pill sm" hidden>Summarise</button>'
    titles_flat = flat(" ".join(i["title"] for i in items))
    return (f'<article class="it {mode}{"" if c["img"] else " noimg"}" data-id="{cid}" '
            f'data-item="{esc(json.dumps(data, ensure_ascii=False))}" '
            f'data-outlets="{esc(json.dumps(outlets, ensure_ascii=False))}" data-n="{esc(titles_flat)}">{img}'
            f'<div class="txt"><div class="kick">{kick}</div>'
            f'<h3><a href="{esc(top["link"])}" target="_blank" rel="noopener noreferrer">{esc(top["title"])}</a></h3>'
            f'<div class="pills">{pills}</div></div>'
            f'<button type="button" class="save" aria-label="Save to a collection" aria-pressed="false">{BOOKMARK}</button>'
            f'</article>')


def render_block(clusters, topic, ctx):
    inner = render_item(clusters[0], "hero", topic, ctx)
    if clusters[1:5]:
        inner += '<div class="grid">' + "".join(render_item(c, "card", topic, ctx) for c in clusters[1:5]) + "</div>"
    if clusters[5:]:
        inner += '<div class="list">' + "".join(render_item(c, "row", topic, ctx) for c in clusters[5:]) + "</div>"
    return inner


def render_section(s, blocks, bg, ctx):
    name = s["name"]
    if not blocks[0][2]:
        inner = '<p class="empty">Nothing from the last 3 days yet. Check "Source health" at the bottom.</p>'
    else:
        chips = ""
        if len(blocks) > 1:
            chips = '<div class="subs">' + "".join(
                f'<button type="button" class="chip" data-sub="{k}" aria-pressed="{"true" if i == 0 else "false"}">'
                f'{esc(label)} <span>{len(cl)}</span></button>' for i, (k, label, cl) in enumerate(blocks)) + "</div>"
        if s["id"] == "big":
            chips = '<div class="trend"></div>' + chips
        inner = chips + "".join(
            f'<div class="sub" data-sub="{k}"{"" if i == 0 else " hidden"}>{render_block(cl, name, ctx)}</div>'
            for i, (k, label, cl) in enumerate(blocks))
    return (f'<section class="topic" id="{s["id"]}" data-bg="{esc(bg)}" style="--c:{s["color"]}" hidden>'
            f'<h2>{esc(name)}</h2>{inner}</section>')


def main():
    sections = [config.BIG_STORIES] + config.TOPICS
    jobs = [(s, src) for s in sections for src in s["sources"]]

    def run(job):
        sec, src = job
        try:
            return load_source(src, section_hours(sec))
        except Exception as ex:  # one broken source must never break the site
            return ex

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(run, jobs))

    nav, health, all_blocks = [], [], []
    for s in sections:
        mine = [(src, res) for (sec, src), res in zip(jobs, results) if sec is s]
        for src, res in mine:
            ok = not isinstance(res, Exception)
            health.append((s["name"], label(src), ok, len(res) if ok else str(res)))
        all_blocks.append(make_blocks(s, collect(s, mine)))
        nav.append(f'<a href="#{s["id"]}" style="--c:{s["color"]}"><i></i>{esc(s["name"])}'
                   f'<span class="n"></span></a>')

    add_missing_images([cl for blocks in all_blocks for (_, _, cl) in blocks])

    # every usable article on the site (used by search, following, trending, compare coverage)
    articles, seen_links = [], set()
    for s in sections:
        mine = [(src, res) for (sec, src), res in zip(jobs, results) if sec is s]
        for it in raw_items(s, mine):
            if it["link"] in seen_links:
                continue
            seen_links.add(it["link"])
            it["sec"] = s["id"]
            articles.append(it)
    groups = cluster(articles, dedupe=False)
    gid = {it["link"]: gi for gi, g in enumerate(groups) for it in g}
    gsize = {gi: len({i["outlet"] for i in g}) for gi, g in enumerate(groups)}
    ctx = {"gid": gid, "gsize": gsize}

    OUT.mkdir(exist_ok=True)
    if (ROOT / "backgrounds").is_dir():
        shutil.copytree(ROOT / "backgrounds", OUT / "backgrounds", dirs_exist_ok=True)
    bg_items = [(s["id"], s["name"], s, s.get("photo")) for s in sections]
    bg_items.append(("saved", "Saved", None, getattr(config, "SAVED_PHOTO", None)))
    bgs, credits, bg_health = resolve_backgrounds(bg_items)
    health.extend(bg_health)
    body = [render_section(s, b, bgs[s["id"]], ctx) for s, b in zip(sections, all_blocks)]
    for s, blocks in zip(sections, all_blocks):
        print(f'{s["name"]}: ' + ", ".join(f"{label} {len(cl)}" for _, label, cl in blocks))

    label_table = build_label_table()
    seen_outlets = Counter(a["outlet"] for a in articles)
    unlabelled = [o for o, _ in seen_outlets.most_common() if label_for(label_table, o) is None][:40]
    rec = []
    for a in sorted(articles, key=lambda x: x["dt"], reverse=True):
        r = {"id": hashlib.sha1(a["link"].encode()).hexdigest()[:10], "t": a["title"], "l": a["link"],
             "o": a["outlet"], "ts": int(a["dt"].timestamp()), "s": a["sec"], "g": gid[a["link"]]}
        if a["img"]:
            r["i"] = a["img"]
        rec.append(r)
    data = {
        "articles": rec,
        "secs": {s["id"]: {"n": s["name"], "c": s["color"]} for s in sections},
        "trend": compute_trending(articles),
        "sources": label_table,
        "types": sources.TYPES,
        "stop": sorted(STOP | TREND_STOP),
        "related": [{"keys": [key_of(k)], "terms": [key_of(x) for x in v]}
                    for k, v in getattr(config, "RELATED", {}).items()],
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    print(f"{len(articles)} articles, {len(groups)} story groups, trending: "
          + ", ".join(t["w"] for t in data["trend"][:6]))
    unl_html = ", ".join(esc(o) for o in unlabelled) or "none"
    names = {x["id"]: x["name"] for x in sections}
    dropped_html = "".join(
        f'<p><b>{esc(names[sid])}</b> ({len(items)} hidden, newest listed first)</p><ul>'
        + "".join(f'<li>{esc(t)} <i>({esc(why)})</i></li>' for t, why in items[:40]) + "</ul>"
        for sid, items in DROPPED.items() if items) or "<p>Nothing has been hidden by your filters.</p>"

    rows = "".join(
        f'<tr class="{"ok" if ok else "bad"}"><td>{esc(sec)}</td><td>{esc(name)}</td>'
        f'<td>{esc(info) if isinstance(info, str) else "%d items" % info}</td></tr>' for sec, name, ok, info in health)
    page = (Path(ROOT / "template.html").read_text(encoding="utf-8")
            .replace("{{TITLE}}", esc(config.SITE_TITLE))
            .replace("{{NAV}}", "".join(nav))
            .replace("{{SECTIONS}}", "".join(body))
            .replace("{{HEALTH}}", rows)
            .replace("{{UNLABELLED}}", unl_html)
            .replace("{{DROPPED}}", dropped_html)
            .replace("{{DATA}}", data_json)
            .replace("{{SAVED_BG}}", esc(bgs["saved"]))
            .replace("{{CREDITS}}", "".join(
                f'<li>{esc(lbl)}: <a href="https://commons.wikimedia.org/wiki/File:'
                f'{urllib.parse.quote(nm.replace(" ", "_"))}" target="_blank" rel="noopener noreferrer">'
                f'{esc(nm)}</a> &mdash; {esc(cr)}</li>' for lbl, cr, nm in credits))
            .replace("{{UPDATED}}", NOW.isoformat()))
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for f in ("manifest.webmanifest", "icon.svg"):
        shutil.copy(ROOT / f, OUT / f)
    failed = sum(1 for h in health if not h[2])
    print(f"Done. {len(health) - failed} sources OK, {failed} failed. Open site/index.html")


if __name__ == "__main__":
    main()
