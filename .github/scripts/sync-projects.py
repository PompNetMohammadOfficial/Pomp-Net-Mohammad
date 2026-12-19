#!/usr/bin/env python3
"""Build a useful, independently indexable landing page for every public POMP NET repository."""
import base64, html, json, os, re, urllib.request, xml.etree.ElementTree as ET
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
    if repo.get("name") == "PompNetMohammadOfficial":
        return "POMP NET MOHAMMAD"
    return repo["name"]

def public_description(repo):
    if repo.get("name") == "PompNetMohammadOfficial":
        return "POMP NET MOHAMMAD یک هویت مستقل در دنیای فناوری و مهندسی دیجیتال است؛ مجموعه‌ای از پروژه‌ها، ابزارها و راهکارهای نرم‌افزاری با تمرکز بر طراحی دقیق، زیرساخت پایدار، تجربه کاربری حرفه‌ای و دسترسی شفاف به کد و مستندات. این صفحه، درگاه رسمی معرفی پروژه و مسیرهای ارتباطی مجموعه."
    return (repo.get("description") or
        f'مخزن عمومی «{repo["name"]}» از مجموعه POMP NET MOHAMMAD؛ شامل کد منبع و فایل‌های ثبت‌شده در GitHub. برای بررسی زبان، شاخه، مجوز و وضعیت نگهداری، اطلاعات واقعی همین مخزن را مشاهده کنید.')

def seo_description(repo):
    """Keep generated project meta descriptions concise and factual."""
    value = re.sub(r"\s+", " ", public_description(repo)).strip()
    if len(value) < 70:
        value += " کد منبع، ساختار فایل‌ها و اطلاعات نگهداری این پروژه در مخزن GitHub قابل بررسی است."
    if len(value) > 155:
        value = value[:152].rsplit(" ", 1)[0].rstrip("،؛: ") + "…"
    return value

def readme_excerpt(repo):
    """Return a short, factual excerpt from the repository's own README."""
    full_name = repo.get("full_name") or f"{OWNER}/{repo['name']}"
    req = urllib.request.Request(
        f"https://api.github.com/repos/{full_name}/readme",
        headers={**headers, "Accept": "application/vnd.github+json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as response:
            payload = json.load(response)
        raw = base64.b64decode(payload.get("content", "")).decode("utf-8", "replace")
    except Exception:
        return ""
    raw = re.sub(r"(?m)^\s*```.*?$", " ", raw)
    raw = re.sub(r"!\[[^]]*\]\([^)]*\)", " ", raw)
    raw = re.sub(r"\[([^]]+)\]\([^)]*\)", r"\1", raw)
    raw = re.sub(r"<[^>]+>", " ", raw)
    raw = re.sub(r"(?m)^\s{0,3}#{1,6}\s*", "", raw)
    raw = re.sub(r"(?m)^\s*[-*_]{3,}\s*$", " ", raw)
    raw = re.sub(r"[`*_>#|]", " ", raw)
    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n", raw)]
    useful = [p for p in paragraphs if len(p) >= 55 and not p.lower().startswith(("![", "badge", "table of contents"))]
    return " ".join(useful[:3])[:1100]

def date_only(value):
    if not value:
        return datetime.now(timezone.utc).date().isoformat()
    return value[:10]

used = set()
repo_slugs = {}
for repo in repos:
    slug = "pomp-net-mohammad" if repo.get("name") == "PompNetMohammadOfficial" else slugify(repo["name"])
    if slug in used:
        slug += "-" + str(repo["id"])[-6:]
    used.add(slug)
    repo_slugs[repo["id"]] = slug

    page_url = f"{BASE}/projects/{slug}/"
    is_profile = repo.get("name") == "PompNetMohammadOfficial"
    repo_url = "https://github.com/PompNetMohammadOfficial" if is_profile else repo["html_url"]
    name = esc(public_name(repo))
    description_raw = public_description(repo)
    readme_summary = "" if is_profile else readme_excerpt(repo)
    title = (f'{public_name(repo)[:48]} · {slug[-6:]} | POMP NET MOHAMMAD' if not is_profile else 'POMP NET MOHAMMAD | پروفایل رسمی')
    page_heading = "POMP NET MOHAMMAD" if is_profile else public_name(repo)
    description_raw = seo_description(repo)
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
    if is_profile:
        metrics_html = """<div class="meta">
<div class="item"><b>نوع صفحه</b><span>پروفایل رسمی GitHub</span></div>
<div class="item"><b>نام حساب</b><span>PompNetMohammadOfficial</span></div>
<div class="item"><b>دسترسی</b><span>مخازن عمومی مجموعه</span></div>
<div class="item"><b>نشانی رسمی</b><span>github.com/PompNetMohammadOfficial</span></div>
</div>"""
        about_text = "این صفحه، ویترین رسمی مجموعه POMP NET MOHAMMAD است و به حساب اصلی GitHub مجموعه متصل می‌شود. از طریق این حساب می‌توانی همه مخازن عمومی، پروژه‌ها، کدها و مستندات رسمی را مشاهده کنی. این نشانی، پروفایل اصلی GitHub است و نه یک مخزن کد مستقل."
        access_label = "ورود به پروفایل اصلی POMP NET MOHAMMAD در GitHub ↗"
        address_label = "نشانی اصلی پروفایل GitHub:"
        address_link_label = "مشاهده پروفایل رسمی در GitHub ↗"
    else:
        metrics_html = (
            '<div class="meta">'
            '<div class="item"><b>زبان اصلی ثبت‌شده</b><span>' + language + '</span></div>'
            '<div class="item"><b>شاخه پیش‌فرض</b><span>' + default_branch + '</span></div>'
            '<div class="item"><b>ستاره‌های GitHub</b><span>' + str(stars) + '</span></div>'
            '<div class="item"><b>Forkها</b><span>' + str(forks) + '</span></div>'
            '<div class="item"><b>مسائل باز</b><span>' + str(open_issues) + '</span></div>'
            '<div class="item"><b>مجوز</b><span>' + license_name + '</span></div>'
            '<div class="item"><b>تاریخ ایجاد مخزن</b><span>' + created + '</span></div>'
            '<div class="item"><b>آخرین به‌روزرسانی ثبت‌شده</b><span>' + updated + '</span></div>'
            '</div>'
        )
        about_text = (f'این صفحه به مخزن عمومی «{public_name(repo)}» در حساب رسمی POMP NET MOHAMMAD اختصاص دارد. ' + (f'توضیح ثبت‌شده در GitHub: {repo.get("description")}. ' if repo.get("description") else 'برای این مخزن توضیح رسمی در GitHub ثبت نشده است؛ بنابراین قابلیت یا کاربردی به‌صورت حدسی به آن نسبت داده نمی‌شود. ') + 'برای بررسی کد، فایل‌ها، شاخه پیش‌فرض، مجوز، تاریخچه تغییرات و وضعیت نگهداری، مستقیماً مخزن اصلی را باز کنید. آمار این صفحه از داده‌های عمومی GitHub خوانده شده و جایگزین مستندات پروژه نیست.')
        access_label = "ورود به مخزن اصلی همین پروژه در GitHub ↗"
        address_label = "نشانی اصلی مخزن:"
        address_link_label = "مشاهده مخزن اصلی در GitHub ↗"
    if is_profile:
        structured = {
            "@context": "https://schema.org",
            "@type": "Organization",
            "name": public_name(repo),
            "description": description_raw,
            "url": page_url,
            "sameAs": ["https://github.com/PompNetMohammadOfficial"],
            "isPartOf": {"@type": "WebSite", "name": "POMP NET MOHAMMAD", "url": BASE + "/"},
        }
    else:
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
    readme_section = (f'<h2>خلاصه مستندات خود مخزن</h2><p>{esc(readme_summary)}</p>' if readme_summary else ('' if is_profile else '<h2>مستندات پروژه</h2><p>برای این مخزن فایل README قابل‌خواندن در GitHub پیدا نشد. برای جلوگیری از اطلاعات ساختگی، جزئیات فنی فقط از فایل‌ها و تاریخچهٔ خود مخزن قابل بررسی است.</p>'))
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
<h1>{esc(page_heading)}</h1>
<p class="description">{description}</p>
<h2>{'درباره پروفایل رسمی مجموعه' if is_profile else 'درباره این مخزن'}</h2>
<p>{about_text}</p>
{readme_section}
{('<div class="tags" aria-label="موضوعات مخزن">'+topics_html+'</div>') if topics_html else ''}
{metrics_html}
<div class="actions">
<a class="btn" href="{repo_url}" target="_blank" rel="noopener noreferrer">{access_label}</a>
<a class="btn secondary" href="/projects/">بازگشت به نمایشگاه پروژه‌ها</a>
</div>
<p><small>{address_label} <a href="{repo_url}" target="_blank" rel="noopener noreferrer">{address_link_label}</a></small></p>
<footer>© POMP NET MOHAMMAD · اطلاعات فنی و آمار بالا از داده‌های عمومی مخزن GitHub در زمان همگام‌سازی استخراج شده‌اند. آخرین همگام‌سازی: {datetime.now(timezone.utc).date().isoformat()}.</footer>
</main></body></html>'''

    if repo.get("name") == "PompNetMohammadOfficial":
        signature_css = "/* POMP NET MOHAMMAD · NEON ORBIT SIGNATURE */\n:root{color-scheme:dark;--bg:#050510;--panel:#0c1024;--panel2:#111630;--line:rgba(116,151,255,.22);--white:#f5f4ff;--muted:#a9aecb;--blue:#1677ff;--violet:#a020f0;--ice:#9bbaff}\n*{box-sizing:border-box}html{scroll-behavior:smooth}\nbody{margin:0;min-height:100vh;overflow-x:hidden;background:radial-gradient(ellipse at 82% 2%,rgba(22,119,255,.23),transparent 31%),radial-gradient(ellipse at 8% 38%,rgba(160,32,240,.20),transparent 29%),radial-gradient(ellipse at 80% 90%,rgba(22,119,255,.10),transparent 30%),linear-gradient(180deg,#080b20 0%,#050510 72%);color:var(--white);font-family:Vazirmatn,Tahoma,Arial,sans-serif;line-height:1.9;padding:34px 0}\nbody:before{content:\"\";position:fixed;inset:0;pointer-events:none;opacity:.20;background-image:linear-gradient(rgba(150,170,255,.045) 1px,transparent 1px),linear-gradient(90deg,rgba(150,170,255,.045) 1px,transparent 1px);background-size:48px 48px;mask-image:linear-gradient(to bottom,black,transparent 85%)}\nbody:after{content:\"\";position:fixed;width:340px;height:340px;border:1px solid rgba(160,32,240,.14);border-radius:50%;right:-210px;top:24%;box-shadow:0 0 0 24px rgba(22,119,255,.025),0 0 0 60px rgba(160,32,240,.02);pointer-events:none}\nmain{position:relative;width:min(1080px,calc(100% - 28px));margin:0 auto;padding:clamp(20px,5vw,58px);border:1px solid rgba(91,128,255,.28);border-radius:32px;background:linear-gradient(145deg,rgba(12,16,36,.97),rgba(7,8,22,.985) 60%,rgba(16,12,39,.97));box-shadow:0 32px 110px #000c,0 0 0 7px rgba(22,119,255,.035),0 0 90px rgba(22,119,255,.11);overflow:hidden}\nmain:before{content:\"\";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,transparent,#1677ff,#a020f0,#8eb6ff,transparent)}\nmain:after{content:\"POMP / NET\";position:absolute;left:-18px;top:300px;transform:rotate(-90deg);font-size:10px;letter-spacing:5px;color:#aab8ff18;font-weight:900;pointer-events:none}\n.brand{display:inline-flex;align-items:center;gap:11px;color:#9bbaff;font-size:11px;letter-spacing:2px;font-weight:900}\n.brand:before{content:\"PN\";display:grid;place-items:center;width:38px;height:38px;border:1px solid #438dff88;border-radius:13px;background:linear-gradient(145deg,#1677ff38,#a020f028);color:#fff;letter-spacing:0;font-size:13px;box-shadow:0 0 28px #1677ff35,inset 0 0 15px #a020f022}\n.crumb{font-size:12px;color:#a9aecb;margin:22px 0 28px}.crumb a{color:#9bbaff;text-decoration:none}\n.hero{position:relative;display:grid;grid-template-columns:1fr 190px;gap:24px;align-items:center;padding:clamp(24px,5vw,48px);margin:0 -4px 38px;border:1px solid rgba(105,143,255,.3);border-radius:28px;background:radial-gradient(circle at 87% 45%,rgba(160,32,240,.22),transparent 28%),radial-gradient(circle at 12% 90%,rgba(22,119,255,.17),transparent 36%),linear-gradient(125deg,#111a3b,#0c1027 58%,#17102d);overflow:hidden;isolation:isolate}\n.hero:before{content:\"\";position:absolute;width:270px;height:270px;right:9%;top:-85px;border:1px solid #438dff44;border-radius:50%;box-shadow:0 0 0 18px #1677ff0c,0 0 0 43px #a020f00a,0 0 60px #1677ff18;z-index:-1}\n.hero:after{content:\"\";position:absolute;width:480px;height:480px;right:-80px;top:-210px;border:1px dashed #a020f044;border-radius:50%;z-index:-1;animation:orbit 35s linear infinite}\n@keyframes orbit{to{transform:rotate(360deg)}}\n.hero-copy{position:relative;z-index:1}.hero-kicker,.section-label{font-size:10px;letter-spacing:2px;color:#8eb6ff;font-weight:900;text-transform:uppercase}\nh1{font-size:clamp(32px,6.6vw,60px);line-height:1.25;margin:14px 0;background:linear-gradient(100deg,#fff 4%,#b7caff 44%,#5a91ff 70%,#c77aff 100%);-webkit-background-clip:text;background-clip:text;color:transparent;letter-spacing:-1px;text-shadow:0 0 35px #1677ff18}\n.description{font-size:16px;max-width:660px;color:#d0d5f3;margin:0}\n.hero-mark{position:relative;z-index:1;width:150px;height:150px;justify-self:center;display:grid;place-items:center;border:1px solid #438dff88;border-radius:42px;transform:rotate(45deg);background:linear-gradient(145deg,#1677ff25,#a020f01c);box-shadow:0 0 65px #1677ff25,inset 0 0 32px #a020f01c}\n.hero-mark:before,.hero-mark:after{content:\"\";position:absolute;inset:13px;border:1px solid #a020f077;border-radius:32px}.hero-mark:after{inset:-16px;border-color:#8eb6ff66;border-radius:54px}\n.hero-mark span{transform:rotate(-45deg);font-size:39px;font-weight:950;letter-spacing:-4px;color:#fff;text-shadow:0 0 14px #1677ff,0 0 32px #a020f0}\nh2{font-size:21px;margin:12px 0;color:#f5f4ff}p{color:var(--muted)}main>h2{margin-top:30px}\nmain>h2:before{content:\"\";display:inline-block;width:22px;height:2px;background:linear-gradient(90deg,#1677ff,#a020f0);vertical-align:middle;margin-left:10px}\n.meta{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin:20px 0 30px}\n.item{position:relative;padding:16px;border:1px solid var(--line);border-radius:17px;background:linear-gradient(145deg,rgba(255,255,255,.055),rgba(22,119,255,.045));min-height:88px;transition:transform .22s,border-color .22s,box-shadow .22s}\n.item:hover{transform:translateY(-4px);border-color:#438dff88;box-shadow:0 12px 35px #1677ff16}\n.item b{display:block;color:#b78aff;font-size:11px;margin-bottom:5px}.item span{font-size:14px;color:#f5f4ff;overflow-wrap:anywhere}\n.tags{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0}.tag{border:1px solid #1677ff55;background:#1677ff12;border-radius:30px;padding:4px 12px;font-size:12px;color:#cbd6ff}\n.actions{display:flex;flex-wrap:wrap;gap:12px;margin:24px 0}\n.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:12px 22px;border-radius:14px;background:linear-gradient(105deg,#1677ff,#684cff 55%,#a020f0);color:#fff;font-weight:900;text-decoration:none;box-shadow:0 10px 32px #1677ff35,0 0 22px #a020f020;transition:transform .2s,filter .2s}\n.btn:hover{transform:translateY(-3px);filter:brightness(1.13)}.secondary{background:rgba(20,25,54,.9);color:#e5e9ff;border:1px solid #8eb6ff66;box-shadow:none}\na{color:#9bbaff}small{color:#a9aecb}\n.contact-zone{position:relative;margin-top:42px;padding:clamp(18px,4vw,30px);border:1px solid rgba(115,132,255,.25);border-radius:26px;background:radial-gradient(circle at 100% 0%,rgba(160,32,240,.13),transparent 34%),linear-gradient(145deg,rgba(16,21,49,.92),rgba(9,11,29,.95));overflow:hidden}\n.contact-zone:before{content:\"\";position:absolute;width:180px;height:180px;left:-90px;bottom:-100px;border:1px solid #1677ff55;border-radius:50%;box-shadow:0 0 0 18px #1677ff0a,0 0 0 38px #a020f00a;pointer-events:none}\n.contact-heading{display:flex;align-items:end;justify-content:space-between;gap:20px;margin:8px 0 22px}.contact-heading h2{margin:4px 0 0;font-size:clamp(21px,4vw,28px)}.contact-heading p{max-width:310px;font-size:12px;margin:0}\n.contact-overline{font-size:9px;letter-spacing:2px;color:#b78aff;font-weight:900}\n.social-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:11px}\n.social-card{position:relative;display:flex;align-items:center;gap:13px;min-width:0;padding:14px;border:1px solid rgba(116,151,255,.2);border-radius:17px;background:linear-gradient(110deg,rgba(255,255,255,.045),rgba(22,119,255,.035));color:#f5f4ff;text-decoration:none;overflow:hidden;transition:transform .22s,border-color .22s,box-shadow .22s}\n.social-card:before{content:\"\";position:absolute;inset:0 auto 0 0;width:3px;background:linear-gradient(#1677ff,#a020f0);opacity:.85}\n.social-card:hover{transform:translateY(-3px);border-color:#8b9cff88;box-shadow:0 12px 30px #1677ff18}\n.social-symbol{flex:0 0 43px;width:43px;height:43px;display:grid;place-items:center;border:1px solid #438dff66;border-radius:14px;background:linear-gradient(145deg,#1677ff2b,#a020f024);color:#cbd6ff;font-size:11px;font-weight:950;letter-spacing:1px}\n.social-copy{display:grid;min-width:0;gap:1px}.social-copy b{font-size:13px;color:#f5f4ff}.social-copy small{font-size:11px;direction:ltr;text-align:right;overflow-wrap:anywhere}\n.social-arrow{margin-right:auto;color:#b78aff;font-size:18px}\n.telegram .social-symbol{border-radius:50%;box-shadow:0 0 20px #1677ff20}.violet .social-symbol{border-radius:12px 20px 12px 20px;border-color:#a020f066}.instagram .social-symbol{background:linear-gradient(135deg,#1677ff33,#a020f044)}.youtube .social-symbol{border-radius:12px;background:linear-gradient(135deg,#a020f033,#1677ff22)}.whatsapp .social-symbol{border-radius:50%;border-color:#8b79ff66}.github .social-symbol{border-radius:13px 13px 22px 13px}\n.contact-note{display:flex;align-items:center;gap:9px;margin-top:18px;color:#a9aecb;font-size:11px}\n.pulse-dot{width:7px;height:7px;border-radius:50%;background:#8c79ff;box-shadow:0 0 12px #a020f0;animation:pulse 1.8s infinite}\n@keyframes pulse{50%{opacity:.35;box-shadow:0 0 3px #a020f0}}\nfooter{border-top:1px solid var(--line);padding-top:20px;margin-top:30px;color:#8b8ba8;font-size:11px}\n@media(max-width:680px){body{padding:14px 0}main{border-radius:23px}.hero{grid-template-columns:1fr;padding:24px}.hero-mark{grid-row:1;width:96px;height:96px;border-radius:30px;margin:6px auto 10px}.hero-mark:before{inset:9px;border-radius:23px}.hero-mark:after{inset:-9px}.hero-mark span{font-size:27px}.meta{grid-template-columns:repeat(2,minmax(0,1fr))}.description{font-size:14px}.contact-heading{display:block}.contact-heading p{margin-top:8px}.social-grid{grid-template-columns:1fr}.social-card{padding:12px}.social-copy b{font-size:12px}}\n@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;animation:none!important;transition:none!important}}"
        page = re.sub(r"<style>.*?</style>", "<style>\n" + signature_css + "\n</style>", page, count=1, flags=re.S)
        page = page.replace("<body><main>", '<body><main class="signature-shell">')
        page = page.replace(
            '<h1>POMP NET MOHAMMAD</h1>\n<p class="description">',
            '<section class="hero"><div class="hero-copy"><div class="hero-kicker">NETWORK SYSTEMS · DIGITAL ENGINEERING</div>\n<h1>POMP NET MOHAMMAD</h1>\n<p class="description">'
        )
        page = page.replace(
            '</p>\n<h2>درباره این مخزن</h2>',
            '</p></div><div class="hero-mark" aria-hidden="true"><span>PN</span></div></section>\n<div class="section-label">01 / PROJECT OVERVIEW</div>\n<h2>درباره این مخزن</h2>'
        )
        page = page.replace('<div class="meta">', '<div class="section-label">02 / REPOSITORY METRICS</div>\n<div class="meta">')
        page = page.replace('<div class="actions">', '<div class="section-label">03 / SOURCE ACCESS</div>\n<div class="actions">')
        page = page.replace("<footer>", """<section class="contact-zone" id="pomp-identity">
  <div class="section-label">04 / THE POMP NET VISION</div>
  <div class="contact-heading"><div><span class="contact-overline">BUILT WITH PURPOSE · DESIGNED TO STAND OUT</span><h2>فراتر از یک نام؛ یک امضای دیجیتال</h2></div><p>هویت POMP NET بر پایه کیفیت فنی، طراحی متمایز و ارتباط روشن با جامعه کاربران شکل گرفته است.</p></div>
  <p>در POMP NET MOHAMMAD هر پروژه باید هویت مشخص، مسیر دسترسی روشن و معرفی صادقانه داشته باشد. هدف، ساخت تجربه‌ای یکپارچه است؛ از نخستین نگاه به طراحی تا بررسی مخزن، مستندات و پیگیری به‌روزرسانی‌ها.</p>
  <div class="meta"><div class="item"><b>01 · مهندسی</b><span>توجه به ساختار، پایداری و جزئیات فنی</span></div><div class="item"><b>02 · طراحی</b><span>رابط مدرن، واکنش‌گرا و مناسب موبایل</span></div><div class="item"><b>03 · شفافیت</b><span>پیوند مستقیم به مخزن واقعی و اطلاعات قابل بررسی</span></div><div class="item"><b>04 · هویت</b><span>زبان بصری یکپارچه با آبی و بنفش نئونی</span></div></div>
  <div class="tags"><span class="tag">DIGITAL ENGINEERING</span><span class="tag">SOFTWARE PROJECTS</span><span class="tag">NEON INTERFACE</span><span class="tag">POMP NET ECOSYSTEM</span></div>
</section>
<footer>""")
        page = page.replace("<footer>", """<section class="contact-zone" id="contact">
  <div class="section-label">05 / CONNECT WITH POMP NET</div>
  <div class="contact-heading"><div><span class="contact-overline">OFFICIAL CONNECTION HUB</span><h2>راه‌های ارتباطی رسمی</h2></div><p>همه مسیرهای ارتباطی مجموعه، یک‌جا و با لینک مستقیم.</p></div>
  <div class="social-grid">
    <a class="social-card telegram" href="https://t.me/pompnet" target="_blank" rel="noopener noreferrer"><span class="social-symbol">TG</span><span class="social-copy"><b>کانال رسمی تلگرام</b><small>@pompnet</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card telegram" href="https://t.me/PompNett" target="_blank" rel="noopener noreferrer"><span class="social-symbol">TG</span><span class="social-copy"><b>گروه رسمی تلگرام</b><small>@PompNett</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card violet" href="https://t.me/Myporoxy18" target="_blank" rel="noopener noreferrer"><span class="social-symbol">PX</span><span class="social-copy"><b>کانال پراکسی</b><small>@Myporoxy18</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card violet" href="https://t.me/NovaTunneli" target="_blank" rel="noopener noreferrer"><span class="social-symbol">ID</span><span class="social-copy"><b>پشتیبانی تلگرام</b><small>@NovaTunneli</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card instagram" href="https://www.instagram.com/mohammad_panel_pomp_net/" target="_blank" rel="noopener noreferrer"><span class="social-symbol">IG</span><span class="social-copy"><b>اینستاگرام رسمی</b><small>@mohammad_panel_pomp_net</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card youtube" href="https://www.youtube.com/@pompnetmohammad_m" target="_blank" rel="noopener noreferrer"><span class="social-symbol">YT</span><span class="social-copy"><b>کانال یوتیوب</b><small>@pompnetmohammad_m</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card whatsapp" href="https://chat.whatsapp.com/Fj15hGxZPjc4mvMdE3Fkbn?s=cl&amp;p=a&amp;iam=2" target="_blank" rel="noopener noreferrer"><span class="social-symbol">WA</span><span class="social-copy"><b>گروه رسمی واتساپ</b><small>ورود به گروه</small></span><span class="social-arrow">↗</span></a>
    <a class="social-card github" href="https://github.com/PompNetMohammadOfficial" target="_blank" rel="noopener noreferrer"><span class="social-symbol">GH</span><span class="social-copy"><b>گیت‌هاب مجموعه</b><small>PompNetMohammadOfficial</small></span><span class="social-arrow">↗</span></a>
  </div>
  <div class="contact-note"><span class="pulse-dot"></span> فقط لینک‌های رسمی معرفی‌شده در این صفحه قرار گرفته‌اند.</div>
</section>
<footer>""")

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
        source_url = "https://github.com/PompNetMohammadOfficial" if repo.get("name") == "PompNetMohammadOfficial" else repo["html_url"]
        source_link_label = "پروفایل رسمی GitHub ↗" if repo.get("name") == "PompNetMohammadOfficial" else "مخزن اصلی GitHub ↗"
        cards.append(
            f'<article class="project-entry"><h3><a href="/projects/{slug}/">{name}</a></h3>'
            f'<p>{esc(public_description(repo))}</p>'
            f'<a href="/projects/{slug}/">صفحه اختصاصی پروژه ↗</a> · '
            f'<a href="{esc(source_url)}" target="_blank" rel="noopener noreferrer">{source_link_label}</a></article>'
        )
    block = ('<!-- POMP_PROJECT_LINKS_START -->'
        '<section id="all-repositories" class="projects"><div class="wrap">'
        '<div class="section-head"><div><div class="section-index">' + str(len(repos)) + ' PUBLIC REPOSITORIES · SEPARATE URLS</div>'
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
    (f"{BASE}/official-profile/", None),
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
