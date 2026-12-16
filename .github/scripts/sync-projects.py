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
