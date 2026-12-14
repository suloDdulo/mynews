"""Reads every source in config.py and builds a static site in ./site"""
import hashlib
import html
import re
import shutil
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import feedparser

import config

ROOT = Path(__file__).parent
OUT = ROOT / "site"
NOW = datetime.now(timezone.utc)
UA = "Mozilla/5.0 (compatible; MyNewsReader/1.0)"

# ---------------------------------------------------------------- fetching

def fetch(url, headers=None):
    if not url.startswith("http"):  # local file (used for testing)
        return Path(url).read_bytes()
    h = {"User-Agent": UA, "Accept-Language": "en"}
    h.update(headers or {})
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=25) as r:
        return r.read()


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
            text = (title + " " + e.get("summary", "")).lower()
            if not any(k.lower() in text for k in src["keywords"]):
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
                      "youtube": kind == "youtube"})
    return items

# ---------------------------------------------------------------- grouping

STOP = set("""the and for with from that this have has had was were are been will would could should about after
before over into out new says said say its their his her she they you your not but all can more than also
amid what who how why when where which while just now news live video watch update updates
ile ve bir bu için gibi daha çok kadar sonra önce ama veya olan oldu oldu. dedi son dakika haberi haber
haberleri video canlı izle nin nın nun nün den dan ten tan de da""".split())


def tokens(title):
    t = title.replace("İ", "i").replace("I", "ı").casefold()
    out = set()
    for w in re.findall(r"\w+", t):
        if len(w) < 3 or w in STOP:
            continue
        out.add(w[:6])  # crude stemming that works for English and Turkish
    return out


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

def collect(section, pool_results):
    hours = section.get("hours", 168)
    items, seen = [], set()
    for src, res in pool_results:
        if isinstance(res, Exception):
            continue
        for it in res:
            key = re.sub(r"\W+", "", it["title"].casefold())
            if key in seen or it["link"] in seen:
                continue
            seen.update([key, it["link"]])
            items.append(it)
    clusters = [c for c in cluster(items) if len(c) >= section.get("min_sources", 1)]
    if section.get("min_sources", 1) > 1:
        clusters.sort(key=lambda c: (len(c), c[0]["dt"]), reverse=True)
    else:
        clusters.sort(key=lambda c: c[0]["dt"], reverse=True)
    return clusters[: section.get("max_items", 50)]


def esc(s):
    return html.escape(s, quote=True)


def render_cluster(c):
    top = c[0]
    cid = hashlib.sha1(top["link"].encode()).hexdigest()[:10]
    ts = int(top["dt"].timestamp())
    meta = esc(top["outlet"]) + (' <span class="yt">video</span>' if top["youtube"] else "")
    more = ""
    if len(c) > 1:
        rows = "".join(
            f'<li><a href="{esc(i["link"])}" target="_blank" rel="noopener noreferrer">{esc(i["outlet"])}</a>'
            f'<span>{esc(i["title"])}</span></li>' for i in c[1:])
        more = (f'<details><summary>+{len(c) - 1} more source{"s" if len(c) > 2 else ""}'
                f'</summary><ul>{rows}</ul></details>')
    return (f'<li class="item" data-id="{cid}"><time data-ts="{ts}"></time><div>'
            f'<a class="hl" href="{esc(top["link"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(top["title"])}</a><div class="meta">{meta}{more}</div></div></li>')


def main():
    sections = [config.BIG_STORIES] + config.TOPICS
    jobs = [(s, src) for s in sections for src in s["sources"]]

    def run(job):
        sec, src = job
        try:
            return load_source(src, sec.get("hours", 168))
        except Exception as ex:  # one broken source must never break the site
            return ex

    with ThreadPoolExecutor(max_workers=12) as pool:
        results = list(pool.map(run, jobs))

    nav, body, health = [], [], []
    for s in sections:
        mine = [(src, res) for (sec, src), res in zip(jobs, results) if sec is s]
        for src, res in mine:
            ok = not isinstance(res, Exception)
            health.append((s["name"], label(src), ok, len(res) if ok else str(res)))
        clusters = collect(s, mine)
        lis = "".join(render_cluster(c) for c in clusters) or \
            '<li class="empty">Nothing in this time window yet. Check "Source health" at the bottom.</li>'
        nav.append(f'<a href="#{s["id"]}" style="--c:{s["color"]}"><i></i>{esc(s["name"])}'
                   f'<span class="n"></span></a>')
        body.append(f'<section class="topic" id="{s["id"]}" style="--c:{s["color"]}" hidden>'
                    f'<h2>{esc(s["name"])}</h2><ol>{lis}</ol></section>')
        print(f'{s["name"]}: {len(clusters)} stories')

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
    failed = sum(1 for h in health if not h[2])
    print(f"Done. {len(health) - failed} sources OK, {failed} failed. Open site/index.html")


if __name__ == "__main__":
    main()
