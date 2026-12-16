#!/usr/bin/env python3
"""Build a useful, independently indexable landing page for every public POMP NET repository."""
import html, json, os, re, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

OWNER = "PompNetMohammadOfficial"
BASE = "https://pompnet.paroond.ir"
ROOT = Path(".")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
headers = {"Accept": "application/vnd.github+json", "User-Agent": "POMP-NET-project-sync"}
if TOKEN:
    headers["Authorization"] = "Bearer " + TOKEN

repos = []
for page in range(1, 6):
    req = urllib.request.Request(
        f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}&sort=updated",
        headers=headers,
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        batch = json.load(response)
    repos.extend(r for r in batch if not r.get("private"))
    if len(batch) < 100:
        break

def esc(value):
    return html.escape(str(value or ""), quote=True)

def slugify(name):
    slug = re.sub(r"[^a-z0-9]+", "", name.lower())
    return slug or "project"


def public_name(repo):
    if repo.get("name") == "sog_v2ryng":
        return "POMP NET MOHAMMAD"
    return repo["name"]

def public_description(repo):
    if repo.get("name") == "sog_v2ryng":
        return "سامانه مدیریت پنل X-UI، پراکسی معکوس Nginx و صفحه اختصاصی اشتراک با هویت بصری POMP NET MOHAMMAD."
    return (repo.get("description") or
        f'معرفی یکی از پروژه‌های مستقل مجموعه POMP NET MOHAMMAD؛ همراه با دسترسی مستقیم به مخزن اصلی و اطلاعات فنی.')

def date_only(value):
    if not value:
        return datetime.now(timezone.utc).date().isoformat()
    return value[:10]

used = set()
repo_slugs = {}
for repo in repos:
    slug = "pomp-net-mohammad" if repo.get("name") == "sog_v2ryng" else slugify(repo["name"])
    if slug in used:
        slug += "-" + str(repo["id"])[-6:]
    used.add(slug)
    repo_slugs[repo["id"]] = slug

    page_url = f"{BASE}/projects/{slug}/"
    repo_url = repo["html_url"]
    name = esc(public_name(repo))
    description_raw = public_description(repo)
    title = f'POMP NET MOHAMMAD | {description_raw[:90]}'
    description_raw = description_raw.strip()[:300]
    description = esc(description_raw)
    language = esc(repo.get("language") or "در اطلاعات مخزن مشخص نشده")
    topics = repo.get("topics") or []
    topics_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in topics[:12])
    topics_json = json.dumps(topics, ensure_ascii=False)
    created = date_only(repo.get("created_at"))
    updated = date_only(repo.get("updated_at"))
    stars = int(repo.get("stargazers_count") or 0)
    forks = int(repo.get("forks_count") or 0)
    open_issues = int(repo.get("open_issues_count") or 0)
    default_branch = esc(repo.get("default_branch") or "main")
    license_name = esc((repo.get("license") or {}).get("spdx_id") or "در مخزن مشخص نشده")
    visibility = "عمومی"
    structured = {
        "@context": "https://schema.org",
        "@type": "SoftwareSourceCode",
        "name": public_name(repo),
        "description": description_raw,
        "codeRepository": repo_url,
        "programmingLanguage": repo.get("language"),
        "dateCreated": created,
        "dateModified": updated,
        "url": page_url,
        "isPartOf": {"@type": "WebSite", "name": "POMP NET MOHAMMAD", "url": BASE + "/"},
    }
    schema = json.dumps(structured, ensure_ascii=False).replace("</", "<\\/")
    page = f'''<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{page_url}">
<link rel="alternate" hreflang="fa" href="{page_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="POMP NET MOHAMMAD">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{page_url}">
<meta name="twitter:card" content="summary">
<script type="application/ld+json">{schema}</script>
<style>
*{{box-sizing:border-box}}:root{{color-scheme:dark}}body{{margin:0;min-height:100vh;background:radial-gradient(ellipse at 12% 8%,#49307888,transparent 34%),radial-gradient(ellipse at 88% 0%,#8a5a1680,transparent 34%),radial-gradient(ellipse at 55% 100%,#176b4d66,transparent 42%),#08090d;color:#f8f5ff;font-family:Tahoma,Arial,sans-serif;line-height:2}}
main{{width:min(920px,calc(100% - 30px));margin:6vh auto;padding:clamp(22px,5vw,52px);border:1px solid #e6c87855;border-radius:26px;background:linear-gradient(145deg,#191526f2,#10131bf2 55%,#111b19f2);box-shadow:0 25px 90px #000b,0 0 55px #8755c522}}
.brand{{display:inline-block;color:#f6d58b;font-size:12px;letter-spacing:1.5px;font-weight:bold;background:linear-gradient(90deg,#f6d58b,#c7a6ff,#8ce5c0);-webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent}}.crumb{{font-size:12px;color:#b8aecb;margin:18px 0}}.crumb a{{color:#d5b7ff}}
h1{{font-size:clamp(27px,6vw,46px);line-height:1.5;margin:12px 0;background:linear-gradient(95deg,#ffe09a 0%,#d4a9ff 48%,#8de6c1 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}h2{{font-size:20px;margin:28px 0 8px;color:#e9d8ff}}p{{color:#c9c1d5}}
.description{{font-size:17px;color:#f1e9fa}}.meta{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:24px 0}}
.item{{padding:13px;border:1px solid #d5b7ff2b;border-radius:14px;background:linear-gradient(145deg,#ffffff0d,#b38aff0a)}}.item b{{display:block;color:#f3cf86;font-size:12px}}.item span{{font-size:14px;overflow-wrap:anywhere}}
.tags{{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}}.tag{{border:1px solid #8ce5c055;background:#8ce5c011;border-radius:30px;padding:3px 11px;font-size:12px;color:#baf3da}}
.actions{{display:flex;flex-wrap:wrap;gap:12px;margin:28px 0}}.btn{{display:inline-flex;align-items:center;justify-content:center;padding:12px 18px;border-radius:12px;background:linear-gradient(105deg,#f6d58b,#d7b4ff 55%,#8ce5c0);color:#17111f;font-weight:bold;text-decoration:none;box-shadow:0 8px 26px #c19aff2c}}.secondary{{background:#242032;color:#f0e9fa;border:1px solid #d5b7ff55;box-shadow:none}}
a{{color:inherit}}footer{{border-top:1px solid #d5b7ff2b;padding-top:20px;margin-top:30px;color:#a99dbb;font-size:12px}}
</style>
</head>
<body><main>
<div class="brand">POMP NET MOHAMMAD · OFFICIAL PROJECT DIRECTORY</div>
<div class="crumb"><a href="/">خانه</a> ← <a href="/projects/">همه پروژه‌ها</a> ← پروژه‌های رسمی</div>
<h1>POMP NET MOHAMMAD</h1>
<p class="description">{description}</p>
<h2>درباره این مخزن</h2>
<p>این صفحه، معرفی یکی از پروژه‌های مستقل مجموعه POMP NET MOHAMMAD است. برای بررسی سورس‌کد، فایل‌ها، مستندات، نسخه‌ها، تاریخچه تغییرات و گزارش مسائل، از پیوند مستقیم مخزن اصلی GitHub استفاده کنید. این صفحه جایگزین مخزن یا ادعای میزبانی کد نیست.</p>
{('<div class="tags" aria-label="موضوعات مخزن">'+topics_html+'</div>') if topics_html else ''}
<div class="meta">
<div class="item"><b>زبان اصلی ثبت‌شده</b><span>{language}</span></div>
<div class="item"><b>شاخه پیش‌فرض</b><span>{default_branch}</span></div>
<div class="item"><b>ستاره‌های GitHub</b><span>{stars}</span></div>
<div class="item"><b>Forkها</b><span>{forks}</span></div>
<div class="item"><b>مسائل باز</b><span>{open_issues}</span></div>
<div class="item"><b>مجوز</b><span>{license_name}</span></div>
<div class="item"><b>تاریخ ایجاد مخزن</b><span>{created}</span></div>
<div class="item"><b>آخرین به‌روزرسانی ثبت‌شده</b><span>{updated}</span></div>
</div>
<div class="actions">
<a class="btn" href="{repo_url}" target="_blank" rel="noopener noreferrer">ورود به مخزن اصلی همین پروژه در GitHub ↗</a>
<a class="btn secondary" href="/projects/">بازگشت به نمایشگاه پروژه‌ها</a>
</div>
<p><small>نشانی اصلی مخزن: <a href="{repo_url}" target="_blank" rel="noopener noreferrer">مشاهده مخزن اصلی در GitHub ↗</a></small></p>
<footer>© POMP NET MOHAMMAD · اطلاعات فنی و آمار بالا از داده‌های عمومی مخزن GitHub در زمان همگام‌سازی استخراج شده‌اند. آخرین همگام‌سازی: {datetime.now(timezone.utc).date().isoformat()}.</footer>
</main></body></html>'''

    if repo.get("name") == "sog_v2ryng":
        signature_css = "\n/* POMP NET signature edition */\n:root{color-scheme:dark;--ink:#080b09;--panel:#101612;--line:rgba(207,229,190,.14);--ivory:#f4f1e7;--muted:#a9b5a5;--acid:#c8f477;--gold:#e4c78c;--mint:#83d9b0}\n*{box-sizing:border-box}\nhtml{scroll-behavior:smooth}\nbody{margin:0;min-height:100vh;overflow-x:hidden;background:radial-gradient(ellipse at 82% 4%,rgba(144,191,91,.18),transparent 30%),radial-gradient(ellipse at 7% 42%,rgba(196,166,99,.09),transparent 28%),linear-gradient(180deg,#090d0a,#070907 72%);color:var(--ivory);font-family:Vazirmatn,Tahoma,Arial,sans-serif;line-height:1.9;padding:34px 0}\nbody:before{content:\"\";position:fixed;inset:0;pointer-events:none;opacity:.22;background-image:linear-gradient(rgba(255,255,255,.025) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.025) 1px,transparent 1px);background-size:54px 54px;mask-image:linear-gradient(to bottom,black,transparent 82%)}\nmain{position:relative;width:min(1040px,calc(100% - 28px));margin:0 auto;padding:clamp(22px,5vw,58px);border:1px solid rgba(200,244,119,.18);border-radius:30px;background:linear-gradient(145deg,rgba(19,27,21,.96),rgba(10,14,11,.98) 62%,rgba(19,24,17,.96));box-shadow:0 32px 100px #000b,0 0 0 7px rgba(200,244,119,.018),0 0 70px rgba(146,183,92,.07);overflow:hidden}\nmain:before{content:\"\";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,transparent,var(--gold),var(--acid),var(--mint),transparent)}\nmain:after{content:\"POMP / NET\";position:absolute;left:-18px;top:270px;transform:rotate(-90deg);font-size:10px;letter-spacing:5px;color:#d4e4c31a;font-weight:800;pointer-events:none}\n.brand{display:inline-flex;align-items:center;gap:10px;color:var(--acid);font-size:11px;letter-spacing:2px;font-weight:900}\n.brand:before{content:\"PN\";display:grid;place-items:center;width:34px;height:34px;border:1px solid #c8f47770;border-radius:11px;background:linear-gradient(145deg,#c8f47722,#e4c78c10);color:var(--gold);letter-spacing:0;font-size:12px;box-shadow:0 0 24px #c8f47718}\n.crumb{font-size:12px;color:#9da99a;margin:22px 0 28px}.crumb a{color:var(--mint);text-decoration:none}\n.hero{position:relative;display:grid;grid-template-columns:1fr 190px;gap:24px;align-items:center;padding:clamp(24px,5vw,44px);margin:0 -4px 34px;border:1px solid var(--line);border-radius:24px;background:radial-gradient(circle at 88% 50%,rgba(200,244,119,.10),transparent 26%),linear-gradient(120deg,#172119,#101610 62%,#151b13);overflow:hidden}\n.hero:after{content:\"\";position:absolute;right:11%;top:-90px;width:300px;height:300px;border:1px solid #c8f4771c;border-radius:50%;box-shadow:0 0 0 24px #c8f47708,0 0 0 55px #c8f47705}\n.hero-copy{position:relative;z-index:1}.hero-kicker,.section-label{font-size:10px;letter-spacing:2px;color:var(--acid);font-weight:800;text-transform:uppercase}\nh1{font-size:clamp(32px,6.6vw,58px);line-height:1.25;margin:14px 0;background:linear-gradient(100deg,#fff3d4 5%,#d8e6bf 50%,#c8f477 100%);-webkit-background-clip:text;background-clip:text;color:transparent;letter-spacing:-1px}\n.description{font-size:16px;max-width:660px;color:#d4ddce;margin:0}\n.hero-mark{position:relative;z-index:1;width:150px;height:150px;justify-self:center;display:grid;place-items:center;border:1px solid #c8f47755;border-radius:42px;transform:rotate(45deg);background:linear-gradient(145deg,#c8f47717,#e4c78c0a);box-shadow:0 0 55px #c8f47714,inset 0 0 28px #c8f4770b}\n.hero-mark:before,.hero-mark:after{content:\"\";position:absolute;inset:13px;border:1px solid #e4c78c55;border-radius:32px}.hero-mark:after{inset:-14px;border-color:#83d9b044;border-radius:52px}\n.hero-mark span{transform:rotate(-45deg);font-size:37px;font-weight:900;letter-spacing:-4px;color:var(--gold);text-shadow:0 0 28px #e4c78c55}\nh2{font-size:20px;margin:12px 0;color:#e8efdf}\np{color:var(--muted)}\nmain>h2{margin-top:30px}\nmain>h2:before{content:\"\";display:inline-block;width:20px;height:2px;background:var(--acid);vertical-align:middle;margin-left:10px}\n.meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin:20px 0 30px}\n.item{position:relative;padding:16px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(145deg,#ffffff08,#c8f47705);min-height:88px;transition:transform .2s,border-color .2s}\n.item:hover{transform:translateY(-3px);border-color:#c8f47755}\n.item b{display:block;color:var(--gold);font-size:11px;margin-bottom:5px}.item span{font-size:14px;color:#edf2e8;overflow-wrap:anywhere}\n.tags{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}.tag{border:1px solid #c8f47744;background:#c8f4770d;border-radius:30px;padding:4px 12px;font-size:12px;color:#d6efad}\n.actions{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}\n.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 22px;border-radius:13px;background:linear-gradient(105deg,#d9f69b,#b6dc79 58%,#e4c78c);color:#10170d;font-weight:900;text-decoration:none;box-shadow:0 10px 32px #9ac75a24;transition:transform .2s,filter .2s}\n.btn:hover{transform:translateY(-2px);filter:brightness(1.08)}\n.secondary{background:#151e17;color:#e8efdf;border:1px solid #83d9b055;box-shadow:none}\na{color:var(--mint)}\nsmall{color:#aeb9a7}\nfooter{border-top:1px solid var(--line);padding-top:20px;margin-top:30px;color:#879384;font-size:11px}\n@media(max-width:680px){body{padding:14px 0}main{border-radius:22px}.hero{grid-template-columns:1fr;padding:24px}.hero-mark{grid-row:1;width:96px;height:96px;border-radius:30px;margin:6px auto 10px}.hero-mark:before{inset:9px;border-radius:23px}.hero-mark:after{inset:-9px}.hero-mark span{font-size:27px}.meta{grid-template-columns:repeat(2,minmax(0,1fr))}.description{font-size:14px}}\n@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;transition:none!important}}\n"
        page = re.sub(r"<style>.*?</style>", "<style>\\n" + signature_css + "\\n</style>", page, count=1, flags=re.S)
        page = page.replace("<body><main>", '<body><main class="signature-shell">')
        page = page.replace(
            '<h1>POMP NET MOHAMMAD</h1>\\n<p class="description">',
            '<section class="hero"><div class="hero-copy"><div class="hero-kicker">NETWORK SYSTEMS · DIGITAL ENGINEERING</div>\\n<h1>POMP NET MOHAMMAD</h1>\\n<p class="description">'
        )
        page = page.replace(
            '</p>\\n<h2>درباره این مخزن</h2>',
            '</p></div><div class="hero-mark" aria-hidden="true"><span>PN</span></div></section>\\n<div class="section-label">01 / PROJECT OVERVIEW</div>\\n<h2>درباره این مخزن</h2>'
        )
        page = page.replace('<div class="meta">', '<div class="section-label">02 / REPOSITORY METRICS</div>\\n<div class="meta">')
        page = page.replace('<div class="actions">', '<div class="section-label">03 / SOURCE ACCESS</div>\\n<div class="actions">')

    path = ROOT / "projects" / slug / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(page, encoding="utf-8")

# Rebuild the project directory with independently crawlable links to each page and its true source repository.
directory = ROOT / "projects" / "index.html"
if directory.exists():
    source = directory.read_text(encoding="utf-8")
    cards = []
    for repo in repos:
        slug = repo_slugs[repo["id"]]
        name = esc(public_name(repo))
        cards.append(
            f'<article class="project-entry"><h3><a href="/projects/{slug}/">{name}</a></h3>'
            f'<p>{esc(public_description(repo))}</p>'
            f'<a href="/projects/{slug}/">صفحه اختصاصی پروژه ↗</a> · '
            f'<a href="{esc(repo["html_url"])}" target="_blank" rel="noopener noreferrer">مخزن اصلی GitHub ↗</a></article>'
        )
    block = ('<!-- POMP_PROJECT_LINKS_START -->'
        '<section id="all-repositories" class="projects"><div class="wrap">'
        '<div class="section-head"><div><div class="section-index">83 REPOSITORIES · SEPARATE URLS</div>'
        '<h2>پروژه‌های عمومی POMP NET MOHAMMAD</h2></div>'
        '<p class="section-note">برای هر مخزن، یک صفحه معرفی مستقل و یک پیوند مستقیم به منبع اصلی قرار دارد.</p></div>'
        '<div class="grid">' + "".join(cards) + '</div></div></section>'
        '<!-- POMP_PROJECT_LINKS_END -->')
    if "POMP_PROJECT_LINKS_START" in source:
        source = re.sub(r"<!-- POMP_PROJECT_LINKS_START -->.*?<!-- POMP_PROJECT_LINKS_END -->",
                        block, source, flags=re.S)
    else:
        source = source.replace("</main>", block + "</main>") if "</main>" in source else source + block
    directory.write_text(source, encoding="utf-8")

# Sitemap: canonical pages only; project lastmod reflects each repository's updated_at value.
urls = [
    (f"{BASE}/", None), (f"{BASE}/about/", None), (f"{BASE}/projects/", None),
    (f"{BASE}/github/", None), (f"{BASE}/links/", None),
]
for path in [
    "telegram-channel", "telegram-group", "telegram-proxy", "telegram-support",
    "github", "instagram", "youtube", "whatsapp",
]:
    urls.append((f"{BASE}/links/{path}/", None))
for repo in repos:
    slug = repo_slugs[repo["id"]]
    urls.append((f"{BASE}/projects/{slug}/", date_only(repo.get("updated_at"))))

urlset = ET.Element("urlset", {"xmlns": "http://www.sitemaps.org/schemas/sitemap/0.9"})
for url, lastmod in urls:
    node = ET.SubElement(urlset, "url")
    ET.SubElement(node, "loc").text = url
    if lastmod:
        ET.SubElement(node, "lastmod").text = lastmod
    ET.SubElement(node, "changefreq").text = "weekly"
    ET.SubElement(node, "priority").text = "1.0" if url in [u[0] for u in urls[:4]] else "0.8"
ET.indent(urlset, space="  ")
ET.ElementTree(urlset).write(ROOT / "sitemap.xml", encoding="utf-8", xml_declaration=True)
print(f"Synced {len(repos)} public repositories into {len(used)} individual, content-rich project pages; sitemap has {len(urls)} canonical URLs.")
