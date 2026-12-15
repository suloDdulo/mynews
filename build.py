"""Reads every source in config.py and builds a static site in ./site"""
import hashlib
import html
import json
import re
import shutil
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

import feedparser

import config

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


def cluster(items):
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


def collect(section, pool_results):
    """All stories of a section, grouped by event, best first (no length limit yet)."""
    items, seen = [], set()
    exclude = section.get("exclude", [])
    for src, res in pool_results:
        if isinstance(res, Exception):
            continue
        for it in res:
            if exclude:
                t = norm(it["title"])
                if any(match(x, t) for x in exclude):
                    continue
            key = re.sub(r"\W+", "", it["title"].casefold())
            if key in seen or it["link"] in seen:
                continue
            seen.update([key, it["link"]])
            items.append(it)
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


# ---------------------------------------------------------------- rendering

def esc(s):
    return html.escape(s, quote=True)


BOOKMARK = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h12a1 1 0 0 1 1 1v17l-7-4-7 4V4a1 1 0 0 1 1-1z"/></svg>')


def render_item(c, mode, topic):
    items = c["items"]
    top = items[0]
    cid = hashlib.sha1(top["link"].encode()).hexdigest()[:10]
    ts = int(top["dt"].timestamp())
    data = {"id": cid, "title": top["title"], "link": top["link"], "outlet": top["outlet"],
            "img": c["img"], "ts": ts, "topic": topic}
    img = ""
    if c["img"]:
        img = (f'<a class="media" href="{esc(top["link"])}" target="_blank" rel="noopener noreferrer" tabindex="-1">'
               f'<img src="{esc(c["img"])}" alt="" loading="lazy" referrerpolicy="no-referrer"></a>')
    kick = esc(top["outlet"])
    if top["youtube"]:
        kick += ' <span class="yt">video</span>'
    kick += '<time data-ts="%d"></time>' % ts
    if len(items) > 1:
        kick += f'<span class="cnt">{len(items)} outlets</span>'
    more = ""
    if len(items) > 1:
        rows = "".join(
            f'<li><a href="{esc(i["link"])}" target="_blank" rel="noopener noreferrer">{esc(i["outlet"])}</a>'
            f'<span>{esc(i["title"])}</span></li>' for i in items[1:])
        more = f'<details><summary>Also covered by</summary><ul>{rows}</ul></details>'
    return (f'<article class="it {mode}{"" if c["img"] else " noimg"}" data-id="{cid}" '
            f'data-item="{esc(json.dumps(data, ensure_ascii=False))}">{img}'
            f'<div class="txt"><div class="kick">{kick}</div>'
            f'<h3><a href="{esc(top["link"])}" target="_blank" rel="noopener noreferrer">{esc(top["title"])}</a></h3>'
            f'{more}</div>'
            f'<button type="button" class="save" aria-label="Save to a collection" aria-pressed="false">{BOOKMARK}</button>'
            f'</article>')


def render_block(clusters, topic):
    inner = render_item(clusters[0], "hero", topic)
    if clusters[1:5]:
        inner += '<div class="grid">' + "".join(render_item(c, "card", topic) for c in clusters[1:5]) + "</div>"
    if clusters[5:]:
        inner += '<div class="list">' + "".join(render_item(c, "row", topic) for c in clusters[5:]) + "</div>"
    return inner


def render_section(s, blocks):
    name = s["name"]
    if not blocks[0][2]:
        inner = '<p class="empty">Nothing from the last 3 days yet. Check "Source health" at the bottom.</p>'
    else:
        chips = ""
        if len(blocks) > 1:
            chips = '<div class="subs">' + "".join(
                f'<button type="button" class="chip" data-sub="{k}" aria-pressed="{"true" if i == 0 else "false"}">'
                f'{esc(label)} <span>{len(cl)}</span></button>' for i, (k, label, cl) in enumerate(blocks)) + "</div>"
        inner = chips + "".join(
            f'<div class="sub" data-sub="{k}"{"" if i == 0 else " hidden"}>{render_block(cl, name)}</div>'
            for i, (k, label, cl) in enumerate(blocks))
    bg = s.get("background") or f"backgrounds/{s['id']}.svg"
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
    body = [render_section(s, b) for s, b in zip(sections, all_blocks)]
    for s, blocks in zip(sections, all_blocks):
        print(f'{s["name"]}: ' + ", ".join(f"{label} {len(cl)}" for _, label, cl in blocks))

    rows = "".join(
        f'<tr class="{"ok" if ok else "bad"}"><td>{esc(sec)}</td><td>{esc(name)}</td>'
        f'<td>{"%d items" % info if ok else esc(info)}</td></tr>' for sec, name, ok, info in health)
    page = (Path(ROOT / "template.html").read_text(encoding="utf-8")
            .replace("{{TITLE}}", esc(config.SITE_TITLE))
            .replace("{{NAV}}", "".join(nav))
            .replace("{{SECTIONS}}", "".join(body))
            .replace("{{HEALTH}}", rows)
            .replace("{{UPDATED}}", NOW.isoformat()))
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(page, encoding="utf-8")
    for f in ("manifest.webmanifest", "icon.svg"):
        shutil.copy(ROOT / f, OUT / f)
    if (ROOT / "backgrounds").is_dir():
        shutil.copytree(ROOT / "backgrounds", OUT / "backgrounds", dirs_exist_ok=True)
    failed = sum(1 for h in health if not h[2])
    print(f"Done. {len(health) - failed} sources OK, {failed} failed. Open site/index.html")


if __name__ == "__main__":
    main()
