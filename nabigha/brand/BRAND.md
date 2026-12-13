# المؤسسة النابغة — دليل الهوية للريلز

Source of truth for المؤسسة النابغة's reels until the owner supplies a fuller guide.
Everything here is taken from the brand's own logo (`site/assets/nabigha.png`) and the
Al-Nabigha wing of the website (`site/index.html`).

## Identity

- **Name on screen:** المؤسسة النابغة (full: المؤسسة النابغة للخدمات البحثية والعلمية).
- **Audience:** postgraduate students in Saudi Arabia and the Gulf; content mentions their
  universities' thesis guides.
- **Logo:** `nabigha/brand/logo.png` (cut out from the site logo: a brushed-steel and sapphire
  hexagon around a silver cube). Always on a white rounded badge.
- **Palette:** navy #0D1D4D · royal #1B3A8F · sapphire #2F6BFF · sky #8FB8FF · ice #F2F6FD ·
  ink #0D1A33 · steel #C9D2DE · WhatsApp green #1FAF5A. No purple, no gold: that is المنهجية
  and أكاديمية العلماء العرب.
- **Motifs:** a 60° / -60° triangle lattice with small hexagons (the site's pattern), a large faint
  steel hexagon in one corner, hexagonal nodes and cells.
- **Type:** the website uses IBM Plex Sans Arabic, which is not in `brand/fonts`; reels use
  **Tajawal** (Black for headlines, Bold/Medium for the rest) as the nearest clean geometric sans.

## Contact (every reel's CTA and every caption)

WhatsApp **00962777034598**. Caption block:

```
📞 للتواصل والاستفسار:
📱 رقم الهاتف: 00962777034598
💬 تواصل معنا مباشرة عبر واتساب: wa.me/962777034598
```

then 6–8 hashtags starting with #المؤسسة_النابغة. No Instagram handle is on file yet.

## Services (from the website)

التحليل الإحصائي (SPSS, AMOS, Excel) · جمع البيانات (تصميم الاستبانة الإلكترونية، توزيعها،
تنظيف البيانات) · النشر العلمي (مراجعة قبل الإرسال، اختيار مجلات Scopus Q1 / Q2 / Q3 / Q4،
المتابعة) · المراجعة اللغوية والتنسيق حسب دليل الجامعة · فحص الأصالة (الاستلال والذكاء
الاصطناعي) · جلسات خاصة مع المختصين · مشاريع البكالوريوس. Offers on the site: جلسة تخطيط
التحليل, مسار الأصالة العلمية.

## Rules

The Meta Community Standards wording rule and the educational-caption rule in `brand/BRAND.md`
apply in full: guidance, review and training only — never writing or preparing the work, no
guarantees, no money. No invented numbers.

## Build

The shared engine re-skins itself from the spec's `"brand": "nabigha"` (`engine/brands.py`):

```bash
python3 engine/bank02.py nabigha/posts/bank-01/reel-01.json nabigha/posts/bank-01/reel-01.mp4
python3 engine/preflight.py nabigha/posts/bank-01/reel-01.mp4 nabigha/posts/bank-01/reel-01.json
```
