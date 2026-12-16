#!/usr/bin/env python3
"""Sync one SEO landing page per public repository in PompNetMohammadOfficial."""
import json, os, re, urllib.request, xml.etree.ElementTree as ET
from pathlib import Path
OWNER = "PompNetMohammadOfficial"
BASE = "https://pompnet.paroond.ir"
ROOT = Path(".")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
headers = {"Accept":"application/vnd.github+json","User-Agent":"POMP-NET-project-sync"}
if TOKEN: headers["Authorization"] = "Bearer " + TOKEN
repos=[]
for page in range(1, 6):
    req=urllib.request.Request(f"https://api.github.com/users/{OWNER}/repos?type=owner&per_page=100&page={page}&sort=updated",headers=headers)
    with urllib.request.urlopen(req,timeout=30) as response: batch=json.load(response)
    repos.extend([r for r in batch if not r.get("private")])
    if len(batch)<100: break
def slugify(name):
    slug=re.sub(r"[^a-z0-9]+","",name.lower())
    return slug or "project"
used={}
for repo in repos:
    slug=slugify(repo["name"])
    if slug in used: slug += "-" + str(repo["id"])[-6:]
    used[slug]=repo["name"]
    url=f"{BASE}/projects/{slug}/"
    title=f'{repo["name"]} | پروژه‌های POMP NET MOHAMMAD'
    description=(repo.get("description") or f'معرفی مخزن {repo["name"]} در مجموعه POMP NET MOHAMMAD.')[:250]
    description=description.replace("&","&amp;").replace('"',"&quot;").replace("<","&lt;").replace(">","&gt;")
    name=repo["name"].replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    html=f'''<!doctype html>
<html lang="fa" dir="rtl"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{description}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="POMP NET MOHAMMAD">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}"><meta property="og:url" content="{url}">
<meta name="theme-color" content="#080b09">
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"WebPage","name":{json.dumps(title,ensure_ascii=False)},"description":{json.dumps(description,ensure_ascii=False)},"url":{json.dumps(url)},"isPartOf":{{"@type":"WebSite","name":"POMP NET MOHAMMAD","url":"{BASE}/"}}}}</script>
<style>*{{box-sizing:border-box}}body{{margin:0;min-height:100vh;background:radial-gradient(ellipse at 80% 0%,#263c22,transparent 38%),#080b09;color:#f2f5ef;font-family:Tahoma,sans-serif;line-height:2}}main{{width:min(900px,calc(100% - 32px));margin:8vh auto;padding:clamp(22px,5vw,52px);border:1px solid #ffffff20;border-radius:26px;background:linear-gradient(145deg,#141d17ee,#0c110fee);box-shadow:0 25px 90px #0008}}.brand{{color:#c9f28a;font-size:12px;letter-spacing:2px;font-weight:bold}}h1{{font-size:clamp(27px,6vw,48px);line-height:1.4;margin:18px 0}}p{{color:#b8c5b5;font-size:15px}}.actions{{display:flex;flex-wrap:wrap;gap:12px;margin:28px 0}}a.btn{{display:inline-block;text-decoration:none;padding:12px 20px;border-radius:12px;background:#c9f28a;color:#14200e;font-weight:bold}}a.secondary{{background:#202b21;color:#eaf4e5;border:1px solid #ffffff20}}small{{color:#849184}}footer{{border-top:1px solid #ffffff18;padding-top:20px;margin-top:30px}}</style>
</head><body><main><div class="brand">POMP NET MOHAMMAD · OFFICIAL PROJECT</div>
<h1>{name}</h1><p>{description}</p>
<p>این صفحه، نشانی مستقل پروژه در وب‌سایت رسمی POMP NET MOHAMMAD است. برای مشاهده کد منبع، فایل‌ها، نسخه‌ها، مستندات و آخرین تغییرات، مستقیماً وارد مخزن اصلی شوید.</p>
<div class="actions"><a class="btn" href="{repo["html_url"]}" rel="noopener">ورود به مخزن اصلی همین پروژه در GitHub ↗</a><a class="btn secondary" href="{BASE}/projects/">بازگشت به نمایشگاه پروژه‌ها</a></div>
<p><small>مخزن اصلی: {repo["full_name"]} · شاخه پیش‌فرض: {repo.get("default_branch","main")}</small></p>
<footer><small>© POMP NET MOHAMMAD · این صفحه به مخزن اصلی متصل است و جایگزین سرویس یا مستندات خود پروژه نیست.</small></footer></main></body></html>'''
    path=ROOT/"projects"/slug/"index.html"
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(html,encoding="utf-8")
# Refresh the main project directory with two independent links per repository.
directory=ROOT/"projects"/"index.html"
if directory.exists():
    source=directory.read_text(encoding="utf-8")
    cards=[]
    for repo in repos:
        slug=slugify(repo["name"])
        if slug in used: slug += "-" + str(repo["id"])[-6:]
        used[slug]=repo["name"]
        cards.append(f'<div class="project-entry"><a href="/projects/{slug}/">{repo["name"]} · صفحه اختصاصی ↗</a><a href="{repo["html_url"]}" target="_blank" rel="noopener noreferrer">مخزن اصلی GitHub ↗</a></div>')
    block='<!-- POMP_PROJECT_LINKS_START -->\\n<section id="all-repositories" class="projects"><div class="wrap"><div class="section-head"><div><div class="section-index">83 REPOSITORIES · SEPARATE URLS</div><h2>۸۳ پروژه؛ هرکدام با دو لینک مستقل</h2></div><p class="section-note">صفحه معرفی اختصاصی هر پروژه و مخزن اصلی GitHub آن، جداگانه قابل باز شدن هستند.</p></div><div class="grid">'+''.join(cards)+'</div></div></section>\\n<!-- POMP_PROJECT_LINKS_END -->'
    source=re.sub(r'<!-- POMP_PROJECT_LINKS_START -->.*?<!-- POMP_PROJECT_LINKS_END -->',block,source,flags=re.S)
    directory.write_text(source,encoding="utf-8")
# Rebuild sitemap with canonical URLs for all current repositories.
urls=[f"{BASE}/",f"{BASE}/about/",f"{BASE}/projects/",f"{BASE}/github/",f"{BASE}/links/"]
urls += [f"{BASE}/links/telegram-channel/",f"{BASE}/links/telegram-group/",f"{BASE}/links/telegram-proxy/",f"{BASE}/links/telegram-support/",f"{BASE}/links/github/",f"{BASE}/links/instagram/",f"{BASE}/links/youtube/",f"{BASE}/links/whatsapp/"]
urls += [f"{BASE}/projects/{slug}/" for slug in used]
urlset=ET.Element("urlset",{"xmlns":"http://www.sitemaps.org/schemas/sitemap/0.9"})
for url in urls:
    node=ET.SubElement(urlset,"url")
    ET.SubElement(node,"loc").text=url
    ET.SubElement(node,"changefreq").text="weekly"
    ET.SubElement(node,"priority").text="1.0" if url in urls[:4] else "0.8"
ET.indent(urlset,space="  ")
ET.ElementTree(urlset).write(ROOT/"sitemap.xml",encoding="utf-8",xml_declaration=True)
print(f"Synced {len(repos)} public repositories into {len(used)} individual project pages.")
