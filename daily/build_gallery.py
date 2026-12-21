"""
Build the daily gallery page (artifact «منشورات المنهجية والنابغة اليومية») from the plan and
the two ad folders. Run from the repo root:

    python3 daily/build_gallery.py daily/2026-12-22/plan.json <out_dir>

Writes <out_dir>/index.html plus small WEBP / MP4 previews under <out_dir>/m and <out_dir>/ads.
Full-size files are linked on raw.githubusercontent.com (the page cannot hotlink images).
Each brand keeps its own colour band: المنهجية purple, النابغة navy.
"""
import html
import json
import os
import re
import subprocess
import sys

from PIL import Image

B = "https://raw.githubusercontent.com/deemabo99-maker/manhajiya-posts/main/"
ADS = [("m", "المنهجية", "posts/ads-02", "man", "«ملف الباحث»: برامج الإرشاد البحثي"),
       ("n", "المؤسسة النابغة", "nabigha/posts/ads-01", "nab", "«الجوهرة»: مسارات الإرشاد البحثي")]
e = lambda s: html.escape(s, quote=True)  # noqa: E731


def cap(title, text, extra=""):
    return (f'<div class="cap{extra}"><div class="ch"><b>{e(title)}</b><button type="button" data-c>نسخ</button></div>'
            f'<pre>{e(text)}</pre></div>')


def main(plan_path, out):
    os.makedirs(f"{out}/m", exist_ok=True)
    os.makedirs(f"{out}/ads", exist_ok=True)
    days = json.load(open(plan_path, encoding="utf-8"))
    parts, k = [], 0
    for d in days:
        parts.append(f'<h2>{e(d["day"])}</h2><div class="cols">')
        for b in d["brands"]:
            cls = "nab" if "النابغة" in b["brand"] else "man"
            parts.append(f'<section class="brand {cls}"><h3>{e(b["brand"])}</h3>')
            for it in b["items"]:
                k += 1
                if it["kind"] == "img":
                    Image.open(it["src"]).convert("RGB").resize((720, 900), Image.LANCZOS).save(f"{out}/m/{k}.webp", "WEBP", quality=84)
                    media = f'<img src="m/{k}.webp" alt="{e(it["label"])}" loading="lazy">'
                else:
                    Image.open(it["cover"]).convert("RGB").resize((540, 960), Image.LANCZOS).save(f"{out}/m/{k}.webp", "WEBP", quality=80)
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", it["src"], "-vf", "scale=540:960", "-c:v", "libx264",
                                    "-preset", "veryfast", "-crf", "28", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart",
                                    f"{out}/m/{k}.mp4"], check=True)
                    media = f'<video src="m/{k}.mp4" poster="m/{k}.webp" controls playsinline preload="none"></video>'
                size = "PNG 1080×1350" if it["kind"] == "img" else "MP4 1080×1920"
                parts.append(f'<article><p class="lab">{e(it["label"])}</p>{media}'
                             f'<a class="dl" href="{e(it["url"])}">الملف بالحجم الكامل ({size})</a>'
                             + cap("فيسبوك وانستغرام", it["cap"]) + cap(f'X ({len(it["x"])} حرف)', it["x"], " x") + '</article>')
            parts.append("</section>")
        parts.append("</div>")
    # ads
    parts.append('<h2>إعلانات برامج الإرشاد البحثي</h2><p class="note">لكل مركز تصميم وطريقة عرض خاصة به. '
                 'اضغط على أي صورة لفتح الملف بالحجم الكامل.</p><div class="cols">')
    for key, brand, d, cls, concept in ADS:
        md = open(f"{d}/ad-copy.md", encoding="utf-8").read()
        prim = re.search(r"## النص الأساسي لـ Ads Manager \(Primary text\)\n```\n(.*?)\n```", md, re.S).group(1)
        head = re.search(r"## العنوان \(Headline\)\n(.*?)\n", md).group(1)
        desc = re.search(r"## الوصف \(Description\)\n(.*?)\n", md).group(1)
        xh = re.search(r"## X — نص الإعلان الرئيسي.*?\n```\n(.*?)\n```", md, re.S).group(1)
        xcs = re.findall(r"### (x-card-\d)\.png.*?\n```\n(.*?)\n```", md, re.S)
        parts.append(f'<section class="brand {cls}"><h3>{e(brand)}</h3><p class="lab">{e(concept)}</p>')
        # FB / IG
        strip = []
        for i in range(1, 6):
            Image.open(f"{d}/card-{i}.png").convert("RGB").resize((540, 675), Image.LANCZOS).save(f"{out}/ads/{key}{i}.webp", "WEBP", quality=82)
            strip.append(f'<a href="{B}{d}/card-{i}.png"><img src="ads/{key}{i}.webp" alt="بطاقة {i}"></a>')
        Image.open(f"{d}/vertical-9x16.png").convert("RGB").resize((540, 960), Image.LANCZOS).save(f"{out}/ads/{key}v.webp", "WEBP", quality=82)
        strip.append(f'<a href="{B}{d}/vertical-9x16.png"><img src="ads/{key}v.webp" alt="النسخة العمودية 9:16"></a>')
        parts.append('<article><p class="lab">فيسبوك وانستغرام: كاروسيل 5 بطاقات + نسخة 9:16 للستوري والريلز</p>'
                     f'<div class="strip">{"".join(strip)}</div>'
                     f'<p>العنوان: «{e(head)}» · الوصف: «{e(desc)}» · الزر: Send WhatsApp message</p>'
                     + cap("النص الأساسي لـ Ads Manager", prim) + "</article>")
        # X
        Image.open(f"{d}/x-hero-16x9.png").convert("RGB").resize((960, 540), Image.LANCZOS).save(f"{out}/ads/{key}xh.webp", "WEBP", quality=82)
        xs = []
        for i in range(1, 5):
            Image.open(f"{d}/x-card-{i}.png").convert("RGB").resize((540, 540), Image.LANCZOS).save(f"{out}/ads/{key}x{i}.webp", "WEBP", quality=82)
            xs.append(f'<a href="{B}{d}/x-card-{i}.png"><img src="ads/{key}x{i}.webp" alt="بطاقة X {i}"></a>')
        xcaps = "".join(cap(f"{n}.png ({len(t)} حرف)", t, " x") for n, t in xcs)
        parts.append('<article><p class="lab">X: صورة رئيسية 16:9 + كاروسيل 4 بطاقات مربّعة</p>'
                     f'<a href="{B}{d}/x-hero-16x9.png"><img class="wide" src="ads/{key}xh.webp" alt="إعلان X الرئيسي"></a>'
                     + cap(f"نص إعلان X الرئيسي ({len(xh)} حرف)", xh, " x")
                     + f'<div class="strip sq">{"".join(xs)}</div>' + xcaps + "</article></section>")
    parts.append("</div>")
    tpl = open(os.path.join(os.path.dirname(__file__), "gallery_template.html"), encoding="utf-8").read()
    open(f"{out}/index.html", "w", encoding="utf-8").write(tpl.replace("<!--CONTENT-->", "".join(parts)))
    print("gallery", out, k, "items")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
