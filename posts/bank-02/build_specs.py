"""
Reel bank 02 — five reels for المنهجية (posts/bank-02) and five for المؤسسة النابغة
(nabigha/posts/bank-01). Writes every spec; render each with

    python3 engine/bank02.py <spec.json> <spec>.mp4

Text stays inside Meta's unified safe zone (y 270-1248, x 65-1015); only imagery bleeds.
Wording follows brand/BRAND.md "Meta Community Standards": guidance, review, training —
never writing or preparing the work, no guarantees, no money.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INK = "#1E1A22"

M_CONTACT = ("📞 للتواصل والاستفسار:\n📱 رقم الهاتف: 00962778707204\n"
             "💬 تواصل معنا مباشرة عبر واتساب: wa.me/962778707204")
N_CONTACT = ("📞 للتواصل والاستفسار:\n📱 رقم الهاتف: 00962777034598\n"
             "💬 تواصل معنا مباشرة عبر واتساب: wa.me/962777034598")


def T(text, y, size=80, font="kufi", t=0.0, anim="up", color=None, grad=None, dur=None, x=540, shadow=True, **kw):
    e = {"type": "text", "text": text, "font": font, "size": size, "x": x, "y": y, "t": t, "anim": anim, "shadow": shadow}
    if font == "kufi":
        e["wght"] = 900
    if color:
        e["color"] = color
    if grad:
        e["gradient"] = grad
    if dur:
        e["dur"] = dur
    e.update(kw)
    return e


def P(text, y, size=38, t=0.0, anim="pop", x=540, **kw):
    e = {"type": "pill", "text": text, "size": size, "x": x, "y": y, "t": t, "anim": anim}
    e.update(kw)
    return e


def logo_hud(y, w=110):
    return {"type": "logo", "width": w, "x": 540, "y": y, "t": 0.0, "anim": "fade", "dur": 0.15, "hud": True}


def cta(bg, title, sub, light=False, wa_y=900, glow="#E8457E", logo_y=400, tail=None, dur=3.6):
    ink = INK if light else "#FFFFFF"
    els = [
        {"type": "logo", "width": 190, "x": 540, "y": logo_y, "t": 0.0, "anim": "pop"},
        T(title, 610, 62, t=0.2, color=ink, shadow=not light),
        T(sub, 715, 44, "almarai-xb", t=0.4, color="#9627C4" if light else "#FFD45C", shadow=not light),
        {"type": "whatsapp", "scale": 1.05, "x": 540, "y": wa_y, "t": 0.85, "anim": "slam", "dur": 0.36},
        {"type": "burst", "x": 540, "y": wa_y, "r": 300, "color": "#FFC21A", "t": 1.2},
    ]
    if tail:
        els.append(P(tail, 1060, 34, t=1.5, anim="fade", fg="#9627C4" if light else "#FFD45C",
                     outline="#9627C4" if light else "#FFD45C"))
    return {"bg": bg, "dur": dur, "glow": glow, "shake": [{"t": 1.2, "amp": 18}],
            "sfx": [{"t": 1.22, "kind": "ding"}], "elements": els}


def write(path, spec):
    for sc in spec["scenes"][1:]:
        sc["cut"] = True
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as fh:
        json.dump(spec, fh, ensure_ascii=False, indent=1)
    print("wrote", path)


# =========================================================== المنهجية
M = []

# M1 — sample size: a lens picks a stratified sample from a crowd
M.append({
 "title": "عيّنتك تمثّل مجتمعك؟", "service": "الإرشاد في المنهجية: العيّنة وحجمها",
 "format": "a population of people in three groups; a magnifying lens sweeps the crowd and picks the same share from each group; the sample gathers below",
 "music": {"mood": "focus", "bpm": 100}, "fadein": 0.04, "cover": {"scene": 1, "t": 6.6},
 "scenes": [
  {"bg": "dark", "dur": 2.8, "glow": "#9627C4", "shake": [{"t": 0.55, "amp": 20}], "elements": [
    logo_hud(345),
    T("كم مشاركاً", 540, 104, t=0.0, anim="pop", dur=0.28),
    T("تحتاج في عيّنتك؟", 690, 88, t=0.15, anim="slam", dur=0.4, grad="warm"),
    T("السؤال الأشهر في الفصل الثالث", 840, 42, "almarai-xb", t=1.0, color="#E9DDF0")]},
  {"bg": "dark", "dur": 7.6, "glow": "#C86BF0", "cut": True,
   "sfx": [{"t": 1.2, "kind": "scan"}, {"t": 5.2, "kind": "whoosh"}], "elements": [
    T("العيّنة الجيدة تمثّل المجتمع", 330, 54, t=0.0, anim="wipe", dur=0.6),
    {"type": "crowd", "x": 540, "y": 700, "w": 840, "h": 520, "cols": 10, "rows": 9, "size": 50, "every": 5,
     "groups": [["#E8457E", 3], ["#FFC21A", 3], ["#8FD3FF", 3]], "t": 0.2,
     "lens": {"t": 1.2, "dur": 3.6}, "lens_r": 80, "gather": {"t": 5.2, "x": 540, "y": 1070, "cols": 18, "dx": 52, "dy": 84}},
    P("من كل فئة.. بنسبتها في المجتمع", 1170, 34, t=6.0, anim="pop", gradient="warm", fg=INK)]},
  {"bg": "purple", "dur": 3.8, "glow": "#E8457E", "elements": [
    T("حجم العيّنة يتحدّد بثلاثة أسئلة", 360, 54, t=0.0),
    P("كم حجم مجتمع الدراسة؟", 540, 40, t=0.35, bg="#FFFFFF", fg=INK),
    P("ما هامش الخطأ المقبول؟", 660, 40, t=0.6, bg="#FFFFFF", fg=INK),
    P("ما مستوى الثقة المطلوب؟", 780, 40, t=0.85, bg="#FFFFFF", fg=INK),
    T("ثم المعادلة أو جدول تحديد العيّنة المناسب", 930, 38, "almarai-xb", t=1.4, color="#FFD45C")]},
  cta("light", "نراجع معك منهجية عيّنتك", "احجز جلسة إرشادية", light=True),
 ],
 "caption": ("👥 كم مشاركاً تحتاج في عيّنتك؟\n\nالعدد وحده لا يكفي، المهم أن تمثّل العيّنة المجتمع. إذا كان مجتمعك من فئات "
             "مختلفة (تخصصات، مراحل، مدن) فالعيّنة الطبقية تأخذ من كل فئة بنسبتها فيه.\n\n"
             "✅ حجم العيّنة يتحدّد بثلاثة أسئلة:\n1️⃣ كم حجم مجتمع الدراسة؟\n2️⃣ ما هامش الخطأ الذي تقبله؟\n"
             "3️⃣ ما مستوى الثقة المطلوب؟\nثم تستخدم المعادلة أو جدول تحديد العيّنة المناسب، وتذكره في الفصل الثالث.\n\n"
             "💡 إذا احتجت من يراجع معك منهجية عيّنتك، نسعد بإرشادك في جلسة استشارية.\n\n" + M_CONTACT +
             "\n\n#المنهجية #منهجية_البحث #العينة #البحث_العلمي #نصائح_للباحثين #الدراسات_العليا #رسائل_ماجستير"),
})

# M2 — Cronbach's alpha: a dial swings into the acceptable zone after a weak item is dropped
chips = []
for i in range(6):
    chips.append(P(f"ف{i + 1}", 1120, 34, x=540 + (2.5 - i) * 128, t=2.2 + i * 0.07, anim="pop", bg="#FFFFFF", fg=INK))
chips.append(P("ف4", 1120, 34, x=540 + (2.5 - 3) * 128, t=2.9, anim="pop", bg="#E8457E", fg="#FFFFFF"))
chips.append({"type": "box", "w": 118, "h": 8, "radius": 4, "fill": "#FFFFFF", "shadow": False,
              "x": 540 + (2.5 - 3) * 128, "y": 1120, "t": 4.2, "anim": "wipe", "dur": 0.3})
M.append({
 "title": "استبيانك ثابت؟", "service": "أدوات الدراسة وتحكيمها: الثبات (ألفا كرونباخ)",
 "format": "a reliability dial: the needle stalls in the red, one weak item is struck out of the scale, and the needle swings into the green with the readout counting",
 "music": {"mood": "rise", "bpm": 104}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.2},
 "scenes": [
  {"bg": "purple", "dur": 2.6, "glow": "#E8457E", "shake": [{"t": 0.5, "amp": 22}], "elements": [
    logo_hud(345),
    T("استبيانك ثابت؟", 560, 112, t=0.0, anim="slam", dur=0.4),
    T("اسأل ألفا كرونباخ", 720, 54, "almarai-xb", t=0.5, color="#FFD45C")]},
  {"bg": "dark", "dur": 8.0, "glow": "#9627C4", "cut": True,
   "sfx": [{"t": 1.0, "kind": "rise"}, {"t": 2.9, "kind": "tap"}, {"t": 4.2, "kind": "pen"}, {"t": 5.6, "kind": "ding"}],
   "elements": [
    P("مثال توضيحي", 345, 32, t=0.1, anim="fade", fg="#FFD45C", outline="#FFD45C"),
    {"type": "gauge", "x": 540, "y": 800, "r": 320, "t": 0.2,
     "zones": [[0, 0.6, "#E8457E"], [0.6, 0.7, "#F28C28"], [0.7, 1.0, "#1FAF5A"]], "ticks": [0, 0.5, 0.7, 1],
     "keys": [[0.3, 0.0], [1.3, 0.52], [4.8, 0.52], [5.6, 0.81]], "read_dy": 118, "read_size": 70},
    P("ثبات ضعيف", 1030, 36, t=1.6, anim="pop", bg="#E8457E", fg="#FFFFFF", out=5.3),
    P("ثبات مقبول", 1030, 36, t=5.7, anim="pop", bg="#1FAF5A", fg="#FFFFFF"),
    *chips,
    T("فقرة ضعيفة الارتباط تُضعف الأداة كلها", 1215, 36, "almarai-xb", t=3.0, color="#FFD45C", out=4.9),
    T("حذفها أو إعادة صياغتها يرفع الثبات", 1215, 36, "almarai-xb", t=5.1, color="#FFD45C")]},
  {"bg": "light", "dur": 3.6, "glow": "#C86BF0", "elements": [
    P("قاعدة عملية", 380, 34, t=0.0, anim="pop", gradient="ring"),
    T("ألفا 0.70 فأعلى", 540, 80, t=0.2, color=INK, shadow=False),
    T("يُعدّ مقبولاً في أغلب الدراسات", 660, 48, "almarai-xb", t=0.4, color="#9627C4", shadow=False),
    T("والتحكيم قبل التوزيع يحمي بياناتك", 800, 40, "almarai-xb", t=0.9, color=INK, shadow=False)]},
  cta("purple", "نراجع معك أداة دراستك", "تحكيم الأداة وقراءة الثبات", glow="#E8457E"),
 ],
 "caption": ("📏 استبيانك ثابت؟ اسأل ألفا كرونباخ.\n\nمعامل ألفا كرونباخ يقيس اتساق فقرات الأداة: هل تقيس الفقرات الشيء نفسه؟ "
             "والقيمة 0.70 فأعلى تُعدّ مقبولة في أغلب الدراسات.\n\n✅ إذا جاءت القيمة منخفضة:\n"
             "1️⃣ راجع عمود «ألفا عند حذف الفقرة» في مخرجات SPSS\n2️⃣ الفقرة التي يرتفع الثبات بحذفها غالباً ضعيفة الارتباط بالبقية\n"
             "3️⃣ أعد صياغتها أو احذفها، ثم أعد الحساب\n4️⃣ والأفضل: حكّم الأداة وجرّبها على عيّنة استطلاعية قبل التوزيع\n\n"
             "💡 نسعد بمراجعة أداة دراستك معك وتحكيمها قبل التطبيق.\n\n" + M_CONTACT +
             "\n\n#المنهجية #ألفا_كرونباخ #الثبات #أدوات_الدراسة #الاستبانة #SPSS #نصائح_للباحثين"),
})

# M3 — research gap: a wall of study tiles with one open slot
tiles = [["دراسة أ", "2019"], ["دراسة ب", "2020"], ["دراسة ج", "2021"], ["دراسة د", "2021"], None,
         ["دراسة هـ", "2022"], ["دراسة و", "2023"], ["دراسة ز", "2024"], ["دراسة ح", "2025"]]
M.append({
 "title": "ما الجديد في دراستك؟", "service": "المراجع والدراسات السابقة: الفجوة البحثية",
 "format": "jigsaw wall: study tiles fly in and lock around an open slot that pulses as the gap; the last piece, your study, flies in and snaps",
 "music": {"mood": "bloom", "bpm": 96}, "fadein": 0.04, "cover": {"scene": 1, "t": 6.8},
 "scenes": [
  {"bg": "light", "dur": 2.8, "glow": "#C86BF0", "elements": [
    logo_hud(345),
    T("ما الجديد", 540, 110, t=0.0, anim="pop", dur=0.28, color=INK, shadow=False),
    T("في دراستك؟", 690, 96, t=0.15, anim="slam", dur=0.4, grad="ring", shadow=False),
    T("أول سؤال تطرحه لجنة المناقشة", 840, 42, "almarai-xb", t=1.0, color="#9627C4", shadow=False)]},
  {"bg": "dark", "dur": 8.2, "glow": "#9627C4", "cut": True, "shake": [{"t": 5.75, "amp": 26}],
   "sfx": [{"t": 0.4, "kind": "flick"}, {"t": 0.9, "kind": "flick"}, {"t": 1.4, "kind": "snap"}, {"t": 5.75, "kind": "hit"}],
   "elements": [
    T("الدراسات السابقة قطعٌ متجاورة", 330, 52, t=0.0, anim="wipe", dur=0.6),
    {"type": "puzzle", "x": 540, "y": 760, "size": 224, "cols": 3, "rows": 3, "t": 0.3, "stagger": 0.12, "tiles": tiles,
     "colors": ["#7B1FA2", "#9627C4", "#C2309E", "#4B1A5E"], "gap_label": "الفجوة",
     "final": {"t": 5.2, "label": "دراستك", "color": "#FFC21A", "from": [540, 1750], "dur": 0.6}},
    T("الفجوة: ما لم تجب عنه أيٌّ منها بعد", 1200, 40, "almarai-xb", t=2.2, color="#FFD45C", out=5.0),
    {"type": "burst", "x": 540, "y": 760, "r": 220, "color": "#FFC21A", "t": 5.78},
    T("ودراستك تملؤها", 1200, 56, t=6.0, anim="pop", grad="warm")]},
  {"bg": "purple", "dur": 3.6, "glow": "#E8457E", "elements": [
    T("كيف تجد الفجوة؟", 380, 64, t=0.0),
    P("اقرأ التوصيات في آخر كل دراسة", 560, 38, t=0.3, bg="#FFFFFF", fg=INK),
    P("قارن العيّنات والمناهج والبيئات", 680, 38, t=0.55, bg="#FFFFFF", fg=INK),
    P("اكتب ما لم يُدرس بعد بجملة واحدة", 800, 38, t=0.8, bg="#FFFFFF", fg=INK)]},
  cta("light", "نراجع معك دراساتك السابقة", "ونرشدك في تحديد فجوتك البحثية", light=True),
 ],
 "caption": ("🧩 ما الجديد في دراستك؟\n\nهذا أول سؤال تطرحه لجنة المناقشة، وجوابه هو «الفجوة البحثية»: ما لم تجب عنه "
             "الدراسات السابقة بعد. الدراسات السابقة ليست قائمة ملخصات، بل قطعٌ متجاورة تكشف المساحة الفارغة.\n\n"
             "✅ كيف تجد الفجوة؟\n1️⃣ اقرأ التوصيات والدراسات المقترحة في آخر كل دراسة\n2️⃣ قارن العيّنات والمناهج والبيئات\n"
             "3️⃣ لاحظ ما تكرر وما غاب\n4️⃣ اكتب فجوتك بجملة واحدة واضحة في التعقيب\n\n"
             "💡 نسعد بإرشادك في مراجعة دراساتك السابقة وتحديد فجوتك البحثية.\n\n" + M_CONTACT +
             "\n\n#المنهجية #الفجوة_البحثية #الدراسات_السابقة #البحث_العلمي #نصائح_للباحثين #منهجية_البحث #الدراسات_العليا"),
})

# M4 — APA 7: citation blocks that shake when wrong and settle when right
M.append({
 "title": "توثيقك صحيح؟", "service": "التدقيق والتنسيق: التوثيق وفق APA 7",
 "format": "a citation as word blocks: in the wrong order they shake red, then reorder themselves and settle green — in-text first, then the reference-list entry",
 "music": {"mood": "spark", "bpm": 112}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.0},
 "scenes": [
  {"bg": "dark", "dur": 2.6, "glow": "#9627C4", "shake": [{"t": 0.5, "amp": 22}], "elements": [
    logo_hud(345),
    T("توثيقك صحيح؟", 560, 108, t=0.0, anim="slam", dur=0.4),
    T("خطأ صغير تلاحظه اللجنة فوراً", 720, 46, "almarai-xb", t=0.55, color="#FFD45C")]},
  {"bg": "purple", "dur": 7.6, "glow": "#E8457E", "cut": True,
   "sfx": [{"t": 1.5, "kind": "tap"}, {"t": 2.6, "kind": "snap"}, {"t": 4.7, "kind": "tap"}, {"t": 5.8, "kind": "snap"}],
   "elements": [
    P("APA 7", 345, 34, t=0.0, anim="pop", fname="latin", fg="#FFD45C", outline="#FFD45C"),
    T("داخل المتن", 470, 44, "almarai-xb", t=0.2, color="#FFFFFF"),
    {"type": "tokens", "x": 540, "y": 590, "size": 40, "gap": 8,
     "items": [{"text": ")", "padx": 14}, {"text": "العتيبي،"}, {"text": "2021،"}, {"text": "ص. 45"}, {"text": "(", "padx": 14}],
     "states": [{"t": 0.4, "order": [0, 2, 3, 1, 4]}, {"t": 1.5, "order": [0, 2, 3, 1, 4], "style": "wrong"},
                {"t": 2.5, "order": [0, 1, 2, 3, 4], "style": "right"}]},
    T("في قائمة المراجع", 790, 44, "almarai-xb", t=3.1, color="#FFFFFF"),
    {"type": "tokens", "x": 540, "y": 910, "size": 32, "gap": 8,
     "items": [{"text": "العتيبي، م."}, {"text": "(2021)."}, {"text": "عنوان الكتاب."}, {"text": "اسم الناشر."}],
     "states": [{"t": 3.4, "order": [2, 0, 3, 1]}, {"t": 4.6, "order": [2, 0, 3, 1], "style": "wrong"},
                {"t": 5.7, "order": [0, 1, 2, 3], "style": "right"}]},
    T("المؤلف ← السنة ← العنوان ← الناشر", 1100, 40, "almarai-xb", t=6.3, color="#FFD45C")]},
  {"bg": "light", "dur": 3.6, "glow": "#C86BF0", "elements": [
    T("قاعدة لا تُنسى", 380, 62, t=0.0, color=INK, shadow=False),
    T("كل اقتباس في المتن", 540, 56, t=0.25, color="#9627C4", shadow=False),
    T("له مرجعه في القائمة.. والعكس", 650, 50, t=0.45, color=INK, shadow=False),
    P("وطابق الأسماء والسنوات حرفاً بحرف", 810, 36, t=0.9, gradient="ring")]},
  cta("dark", "نراجع توثيقك وتنسيقك", "وفق APA 7 ودليل جامعتك", glow="#9627C4"),
 ],
 "caption": ("📚 توثيقك صحيح؟ خطأ صغير في التوثيق تلاحظه اللجنة من الصفحة الأولى.\n\n"
             "✅ في المتن وفق APA 7: (اسم العائلة، السنة، ص. رقم الصفحة) عند الاقتباس المباشر، مثل: (العتيبي، 2021، ص. 45)\n"
             "✅ في قائمة المراجع: المؤلف ← (السنة). ← عنوان الكتاب. ← الناشر.\n"
             "✅ كل اقتباس في المتن له مرجعه في القائمة، وكل مرجع في القائمة مذكور في المتن\n"
             "✅ طابق الأسماء والسنوات بين المتن والقائمة حرفاً بحرف\n\n"
             "💡 نسعد بمراجعة توثيقك وتنسيقك معك وفق APA 7 ودليل جامعتك.\n\n" + M_CONTACT +
             "\n\n#المنهجية #APA7 #التوثيق #قائمة_المراجع #البحث_العلمي #نصائح_للباحثين #الدراسات_العليا"),
})

# M5 — Scopus quartiles: journals sort themselves by impact and split into four
M.append({
 "title": "Q1 أم Q4؟", "service": "النشر العلمي: ماذا تعني أرباع Scopus",
 "format": "journals as bars of impact rain in, sort themselves tallest-first and split into four equal quartiles that light up Q1..Q4",
 "music": {"mood": "steady", "bpm": 92}, "fadein": 0.04, "cover": {"scene": 1, "t": 6.8},
 "scenes": [
  {"bg": "light", "dur": 2.6, "glow": "#C86BF0", "elements": [
    logo_hud(345),
    T("Q1 أم Q4؟", 560, 120, t=0.0, anim="slam", dur=0.4, color=INK, shadow=False),
    T("ماذا يعني الربع فعلاً؟", 720, 50, "almarai-xb", t=0.5, color="#9627C4", shadow=False)]},
  {"bg": "dark", "dur": 8.2, "glow": "#9627C4", "cut": True,
   "sfx": [{"t": 0.4, "kind": "riffle"}, {"t": 2.2, "kind": "whoosh"}, {"t": 3.8, "kind": "ding"}],
   "elements": [
    T("مجلات التخصص الواحد", 330, 52, t=0.0, anim="wipe", dur=0.6),
    T("مرتّبة حسب معامل التأثير", 420, 40, "almarai-xb", t=0.3, color="#FFD45C"),
    {"type": "sortbars", "x": 540, "y": 760, "w": 880, "h": 520, "n": 40, "seed": 5, "t": 0.4,
     "sort_t": 2.2, "split_t": 3.8, "label_dy": 64, "label_size": 54,
     "qcolors": ["#1FAF5A", "#FFC21A", "#F28C28", "#E8457E"]},
    T("كل ربع = ربع مجلات التخصص", 1200, 46, t=5.0, anim="pop", grad="warm")]},
  {"bg": "purple", "dur": 3.6, "glow": "#E8457E", "elements": [
    T("اختر الربع الذي يناسب بحثك", 420, 58, t=0.0),
    T("ومتطلبات ترقيتك.. لا الأعلى فقط", 540, 44, "almarai-xb", t=0.3, color="#FFD45C"),
    P("Scopus Q1 / Q2 / Q3 / Q4", 720, 40, t=0.7, fname="latin", bg="#FFFFFF", fg=INK)]},
  cta("light", "نرشدك في اختيار المجلة", "ونراجع بحثك معك قبل الإرسال", light=True),
 ],
 "caption": ("📊 Q1 أم Q4؟ ماذا يعني الربع فعلاً؟\n\nتُرتّب Scopus مجلات كل تخصص حسب معامل التأثير، ثم تقسمها إلى أربعة أرباع "
             "متساوية: Q1 أعلى ربع، وQ4 الربع الأخير. والتصنيف داخل التخصص نفسه، فقد تكون المجلة Q1 في تخصص وQ2 في آخر.\n\n"
             "✅ قبل اختيار المجلة:\n1️⃣ تحقّق من ربعها في تخصصك تحديداً\n2️⃣ راجع متطلبات جامعتك أو لجنة الترقية\n"
             "3️⃣ اقرأ نطاق المجلة وتعليمات المؤلفين\n4️⃣ اختر الربع الذي يناسب بحثك، لا الأعلى فقط\n\n"
             "💡 نسعد بإرشادك في اختيار المجلة المناسبة ومراجعة بحثك قبل الإرسال.\n\n" + M_CONTACT +
             "\n\n#المنهجية #سكوبس #Scopus #النشر_العلمي #الترقية_الأكاديمية #نصائح_للباحثين #البحث_العلمي"),
})

for i, s in enumerate(M, 1):
    s["brand"] = "manhajiya"
    write(f"posts/bank-02/reel-{i:02d}.json", s)


# =========================================================== المؤسسة النابغة
N = []
NINK = "#0D1A33"
SAPH = "#1B3A8F"


def ncta(bg, title, sub, light=False, wa_y=900, tail=None):
    s = cta(bg, title, sub, light=light, wa_y=wa_y, glow="#2F6BFF", tail=tail)
    for e in s["elements"]:
        if e.get("color") == "#9627C4":
            e["color"] = SAPH
        if e.get("color") == INK:
            e["color"] = NINK
        if e.get("fg") == "#9627C4":
            e["fg"] = SAPH
            e["outline"] = SAPH
        if e["type"] == "burst":
            e["color"] = "#8FB8FF"
    return s


nodes = {
 "r": {"x": 540, "y": 360, "text": "ماذا تريد أن تختبر؟", "size": 34},
 "a1": {"x": 790, "y": 560, "text": "فروق بين مجموعات", "size": 30},
 "a2": {"x": 290, "y": 560, "text": "علاقة بين متغيرات", "size": 30},
 "b1": {"x": 905, "y": 760, "text": "مجموعتان", "size": 30},
 "b2": {"x": 665, "y": 760, "text": "3 مجموعات فأكثر", "size": 28},
 "b3": {"x": 405, "y": 760, "text": "قوة العلاقة", "size": 30},
 "b4": {"x": 165, "y": 760, "text": "التنبؤ", "size": 30},
 "l1": {"x": 905, "y": 960, "text": "t-test", "size": 34, "leaf": True},
 "l2": {"x": 665, "y": 960, "text": "ANOVA", "size": 34, "leaf": True},
 "l3": {"x": 405, "y": 960, "text": "الارتباط", "size": 34, "leaf": True},
 "l4": {"x": 165, "y": 960, "text": "الانحدار", "size": 34, "leaf": True},
}
N.append({
 "title": "أي اختبار إحصائي؟", "service": "التحليل الإحصائي: اختيار الاختبار المناسب",
 "format": "a decision tree of hexagonal nodes: a light pulse travels one branch to ANOVA, then another to regression, lighting each edge and node it crosses",
 "music": {"mood": "focus", "bpm": 98}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.6},
 "scenes": [
  {"bg": "dark", "dur": 2.6, "glow": "#2F6BFF", "shake": [{"t": 0.5, "amp": 20}], "elements": [
    logo_hud(365),
    T("أي اختبار إحصائي", 560, 92, t=0.0, anim="pop", dur=0.28),
    T("يناسب دراستك؟", 700, 92, t=0.15, anim="slam", dur=0.4, grad="warm"),
    T("t-test أم ANOVA أم الانحدار؟", 850, 44, "almarai-xb", t=0.8, color="#A9CCFF")]},
  {"bg": "purple", "dur": 8.8, "glow": "#2F6BFF", "cut": True,
   "sfx": [{"t": 1.0, "kind": "tick"}, {"t": 1.6, "kind": "tick"}, {"t": 2.2, "kind": "tick"}, {"t": 2.8, "kind": "ding"},
           {"t": 4.6, "kind": "tick"}, {"t": 5.2, "kind": "tick"}, {"t": 5.8, "kind": "tick"}, {"t": 6.4, "kind": "ding"}],
   "elements": [
    {"type": "tree", "nodes": nodes, "t": 0.1,
     "edges": [["r", "a1"], ["r", "a2"], ["a1", "b1"], ["a1", "b2"], ["a2", "b3"], ["a2", "b4"],
               ["b1", "l1"], ["b2", "l2"], ["b3", "l3"], ["b4", "l4"]],
     "paths": [{"t": 1.0, "ids": ["r", "a1", "b2", "l2"], "per": 0.6}, {"t": 4.6, "ids": ["r", "a2", "b4", "l4"], "per": 0.6}]},
    T("ثلاث مجموعات فأكثر ← ANOVA", 1110, 42, "almarai-xb", t=3.0, color="#FFFFFF"),
    T("تريد التنبؤ بمتغير ← الانحدار", 1200, 42, "almarai-xb", t=6.6, color="#A9CCFF")]},
  {"bg": "light", "dur": 3.6, "glow": "#8FB8FF", "elements": [
    T("ثلاثة أشياء تحدّد الاختبار", 380, 60, t=0.0, color=NINK, shadow=False),
    P("نوع المتغيرات", 540, 40, t=0.3, bg=SAPH, fg="#FFFFFF"),
    P("عدد المجموعات", 660, 40, t=0.55, bg=SAPH, fg="#FFFFFF"),
    P("توزيع البيانات", 780, 40, t=0.8, bg=SAPH, fg="#FFFFFF"),
    T("والاختبار الخاطئ يُسقط فصل النتائج كله", 930, 38, "almarai-xb", t=1.3, color="#2F6BFF", shadow=False)]},
  ncta("dark", "جلسة تخطيط التحليل", "نراجع معك بياناتك وفرضياتك", tail="SPSS · AMOS · Excel"),
 ],
 "caption": ("📊 أي اختبار إحصائي يناسب دراستك؟\n\nثلاثة أشياء تحدّد الاختبار: نوع المتغيرات، وعدد المجموعات، وتوزيع البيانات.\n\n"
             "✅ مقارنة متوسطَي مجموعتين ← اختبار t\n✅ ثلاث مجموعات فأكثر ← تحليل التباين ANOVA\n"
             "✅ قوة العلاقة بين متغيرين ← معامل الارتباط\n✅ التنبؤ بمتغير من متغيرات أخرى ← الانحدار\n"
             "وإذا لم تكن البيانات طبيعية التوزيع فهناك بدائل لا معلمية لكل اختبار.\n\n"
             "💡 الاختبار الخاطئ يُسقط فصل النتائج كله مهما كانت البيانات جيدة. نسعد بمراجعة بياناتك وفرضياتك معك "
             "في جلسة تخطيط التحليل، لطلبة السعودية والخليج.\n\n" + N_CONTACT +
             "\n\n#المؤسسة_النابغة #التحليل_الإحصائي #SPSS #ANOVA #البحث_العلمي #الدراسات_العليا #طلاب_الخليج"),
})

N.append({
 "title": "افحص قبل أن تسلّم", "service": "فحص الأصالة: الاستلال ونص الذكاء الاصطناعي",
 "format": "a page under a scanning beam: flagged lines light up amber (similarity) or cyan (AI-like) with tags, then turn green one by one after revision",
 "music": {"mood": "glass", "bpm": 96}, "fadein": 0.04, "cover": {"scene": 1, "t": 4.4},
 "scenes": [
  {"bg": "dark", "dur": 2.6, "glow": "#2F6BFF", "shake": [{"t": 0.5, "amp": 20}], "elements": [
    logo_hud(365),
    T("نسبة الاستلال", 560, 100, t=0.0, anim="pop", dur=0.28),
    T("قبل التسليم.. لا بعده", 700, 78, t=0.15, anim="slam", dur=0.4, grad="warm"),
    T("ونص الذكاء الاصطناعي يُفحص أيضاً", 850, 42, "almarai-xb", t=0.9, color="#A9CCFF")]},
  {"bg": "light", "dur": 8.2, "glow": "#8FB8FF", "cut": True,
   "sfx": [{"t": 0.6, "kind": "scan"}, {"t": 5.0, "kind": "fix"}, {"t": 5.25, "kind": "fix"}, {"t": 5.5, "kind": "fix"}, {"t": 5.75, "kind": "fix"}],
   "elements": [
    T("فحص الأصالة", 330, 56, t=0.0, anim="wipe", dur=0.5, color=NINK, shadow=False),
    {"type": "radar", "x": 540, "y": 770, "w": 780, "h": 720, "lines": 12, "t": 0.2, "sweep": [0.6, 3.6], "fix_t": 5.0,
     "beam": "#2F6BFF",
     "flags": [{"line": 1, "kind": "sim", "tag": "اقتباس دون توثيق"}, {"line": 4, "kind": "ai", "tag": "نص مولَّد"},
               {"line": 7, "kind": "sim", "tag": "تشابه مرتفع"}, {"line": 10, "kind": "ai", "tag": "نص مولَّد"}]},
    T("وثّق المصدر.. وأعد الصياغة بأسلوبك", 1205, 42, "almarai-xb", t=4.0, color=SAPH, shadow=False)]},
  {"bg": "purple", "dur": 3.6, "glow": "#2F6BFF", "elements": [
    T("افحص مبكراً", 420, 92, t=0.0, anim="pop"),
    T("ليبقى لديك وقت للتصحيح", 560, 50, "almarai-xb", t=0.3, color="#A9CCFF"),
    P("تقرير مفصّل: استلال + ذكاء اصطناعي", 720, 38, t=0.7, bg="#FFFFFF", fg=NINK)]},
  ncta("dark", "مسار الأصالة العلمية", "فحص أوّلي ← مراجعة ← تحقق نهائي"),
 ],
 "caption": ("🔍 نسبة الاستلال تُفحص قبل التسليم.. لا بعده.\n\nالجامعات اليوم تفحص نسبة التشابه والنص المولَّد بالذكاء الاصطناعي معاً، "
             "ونسبة مرتفعة قد تؤخّر قبول الفصل أو الرسالة.\n\n✅ ما الذي يرفع النسبة؟\n1️⃣ اقتباس دون علامات تنصيص أو دون توثيق\n"
             "2️⃣ إعادة صياغة قريبة جداً من الأصل\n3️⃣ فقرات منقولة من أدوات الذكاء الاصطناعي كما هي\n\n"
             "✅ والحل: افحص مبكراً، وثّق كل مصدر، وأعد صياغة المقاطع المؤشَّرة بأسلوبك.\n\n"
             "💡 في مسار الأصالة العلمية نقدّم لك فحصاً أوّلياً بتقرير مفصّل، ونرشدك في معالجة المقاطع المؤشَّرة، ثم تحققاً نهائياً قبل التسليم.\n\n"
             + N_CONTACT + "\n\n#المؤسسة_النابغة #فحص_الاستلال #الأمانة_العلمية #الذكاء_الاصطناعي #البحث_العلمي #الدراسات_العليا #طلاب_الخليج"),
})

N.append({
 "title": "دليل جامعتك هو المفتاح", "service": "المراجعة والتنسيق وفق دليل الجامعة",
 "format": "a key whose teeth are cut one by one (each tooth a requirement of the university's thesis guide) slides into a hexagonal lock and turns it",
 "music": {"mood": "bound", "bpm": 94}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.6},
 "scenes": [
  {"bg": "purple", "dur": 2.8, "glow": "#2F6BFF", "shake": [{"t": 0.55, "amp": 20}], "elements": [
    logo_hud(365),
    T("رسالتك رجعت", 560, 104, t=0.0, anim="pop", dur=0.28),
    T("بملاحظات شكلية؟", 710, 92, t=0.15, anim="slam", dur=0.4, grad="warm"),
    T("الهوامش، التوثيق، ترتيب الفصول..", 860, 42, "almarai-xb", t=0.9, color="#A9CCFF")]},
  {"bg": "dark", "dur": 8.6, "glow": "#2F6BFF", "cut": True,
   "sfx": [{"t": 1.0, "kind": "key"}, {"t": 1.7, "kind": "key"}, {"t": 2.4, "kind": "key"}, {"t": 3.1, "kind": "key"},
           {"t": 5.0, "kind": "whoosh"}, {"t": 6.0, "kind": "latch"}, {"t": 6.45, "kind": "ding"}],
   "elements": [
    T("دليل جامعتك هو المفتاح", 330, 58, t=0.0, anim="wipe", dur=0.6),
    {"type": "keylock", "y": 640, "t": 0.2, "key_x": -10, "len": 500, "lock_x": 900, "lock_r": 165, "travel": 130,
     "label_x": 540, "label_y": 880, "label_dy": 82,
     "teeth": [{"t": 1.0, "label": "ترتيب الفصول"}, {"t": 1.7, "label": "الهوامش والخطوط"},
               {"t": 2.4, "label": "أسلوب التوثيق"}, {"t": 3.1, "label": "صفحات البداية"}],
     "insert_t": 5.0, "turn_t": 6.0},
    T("ابدأ من دليل جامعتك نفسه", 1000, 54, t=6.6, anim="pop", grad="warm"),
    T("فتقلّ الملاحظات الشكلية", 1110, 44, "almarai-xb", t=7.0, color="#A9CCFF")]},
  {"bg": "light", "dur": 3.4, "glow": "#8FB8FF", "elements": [
    T("لكل جامعة في السعودية", 400, 56, t=0.0, color=NINK, shadow=False),
    T("والخليج دليلها الخاص", 500, 56, t=0.2, color=SAPH, shadow=False),
    T("اقرأه قبل أن تبدأ الفصل الأول", 650, 44, "almarai-xb", t=0.6, color=NINK, shadow=False)]},
  ncta("purple", "نراجع رسالتك وفق دليل جامعتك", "تدقيق لغوي وتنسيق ومطابقة التوثيق"),
 ],
 "caption": ("🔑 رسالتك رجعت بملاحظات شكلية؟\n\nلكل جامعة في السعودية والخليج دليلها في كتابة الرسائل، وأكثر الملاحظات الشكلية "
             "تأتي من تجاوزه، لا من ضعف المحتوى.\n\n✅ قبل أن تبدأ، استخرج من دليل جامعتك:\n1️⃣ ترتيب الفصول وعناوينها\n"
             "2️⃣ الهوامش والخطوط والمسافات\n3️⃣ أسلوب التوثيق المعتمد (APA أو غيره)\n4️⃣ صفحات البداية: الغلاف، الإقرار، الملخّصان، الفهارس\n\n"
             "💡 نسعد بمراجعة رسالتك معك وفق دليل جامعتك: تدقيق لغوي، وتنسيق، ومطابقة التوثيق.\n\n" + N_CONTACT +
             "\n\n#المؤسسة_النابغة #دليل_الجامعة #تنسيق_الرسالة #التدقيق_اللغوي #الدراسات_العليا #طلاب_السعودية #البحث_العلمي"),
})

N.append({
 "title": "وجدت النتيجة.. فماذا بعد؟", "service": "جلسات خاصة: من النتيجة إلى المناقشة",
 "format": "a honeycomb: the centre cell holds a result; the six cells around it flip over to the questions that turn it into a discussion, then the comb glows as one",
 "music": {"mood": "bridge", "bpm": 92}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.2},
 "scenes": [
  {"bg": "light", "dur": 2.6, "glow": "#8FB8FF", "elements": [
    logo_hud(365),
    T("وجدت النتيجة..", 560, 96, t=0.0, anim="pop", dur=0.28, color=NINK, shadow=False),
    T("فماذا بعد؟", 710, 110, t=0.15, anim="slam", dur=0.4, grad="ring", shadow=False),
    T("هنا تبدأ المناقشة", 850, 46, "almarai-xb", t=0.9, color=SAPH, shadow=False)]},
  {"bg": "dark", "dur": 8.4, "glow": "#2F6BFF", "cut": True,
   "sfx": [{"t": 1.2 + i * 0.7, "kind": "flip"} for i in range(6)] + [{"t": 5.8, "kind": "swell"}],
   "elements": [
    T("من النتيجة إلى المناقشة", 330, 56, t=0.0, anim="wipe", dur=0.6),
    {"type": "honey", "x": 540, "y": 770, "r": 124, "t": 0.2, "size": 27, "center_size": 30,
     "center": "النتيجة\nr = 0.62\n(مثال)",
     "cells": [{"text": "ماذا\nتعني؟", "t": 1.2}, {"text": "هل تدعم\nالفرضية؟", "t": 1.9}, {"text": "تتفق مع\nالسابقين؟", "t": 2.6},
               {"text": "أم تختلف\nولماذا؟", "t": 3.3}, {"text": "ما\nحدودها؟", "t": 4.0}, {"text": "ما\nالتوصية؟", "t": 4.7}],
     "merge_t": 5.8},
    T("هذه هي المناقشة", 1190, 60, t=6.0, anim="pop", grad="warm")]},
  {"bg": "purple", "dur": 3.4, "glow": "#2F6BFF", "elements": [
    T("النتيجة وحدها لا تكفي", 430, 70, t=0.0),
    T("عمقك يظهر في تفسيرها", 560, 52, "almarai-xb", t=0.3, color="#A9CCFF")]},
  ncta("light", "جلسات خاصة مع المختصين", "نوضّح لك نتائجك ونحضّر معك للمناقشة", light=True),
 ],
 "caption": ("🧠 وجدت النتيجة.. فماذا بعد؟\n\nالنتيجة وحدها لا تكفي في فصل المناقشة. أمام كل نتيجة اسأل نفسك:\n"
             "1️⃣ ماذا تعني عملياً؟\n2️⃣ هل تدعم الفرضية أم ترفضها؟\n3️⃣ هل تتفق مع الدراسات السابقة؟\n"
             "4️⃣ وإن اختلفت، فلماذا؟ (العيّنة، البيئة، الأداة..)\n5️⃣ ما حدودها؟\n6️⃣ وما التوصية التي تبنيها عليها؟\n\n"
             "✅ هنا يظهر عمق الباحث أمام اللجنة.\n\n💡 في الجلسات الخاصة مع المختصين نوضّح لك نتائجك ونحضّر معك لأسئلة المناقشة.\n\n"
             + N_CONTACT + "\n\n#المؤسسة_النابغة #مناقشة_النتائج #الرسائل_الجامعية #البحث_العلمي #الدراسات_العليا #طلاب_الخليج #نصائح_للباحثين"),
})

rows = [
 {"kind": "ok", "cells": ["017", "24", "3", "4.2"]}, {"kind": "miss", "cells": ["018", "31", "", "3.8"]},
 {"kind": "ok", "cells": ["019", "27", "5", "4.6"]}, {"kind": "dup", "cells": ["019", "27", "5", "4.6"]},
 {"kind": "ok", "cells": ["020", "22", "2", "3.9"]}, {"kind": "out", "cells": ["021", "29", "4", "47"]},
 {"kind": "ok", "cells": ["022", "35", "6", "4.1"]}, {"kind": "ok", "cells": ["023", "26", "3", "3.5"]},
]
for i, r in enumerate(rows):
    r["t"] = 0.9 + i * 0.62
N.append({
 "title": "بياناتك نظيفة؟", "service": "جمع البيانات وتجهيزها: تنظيف البيانات",
 "format": "rows of data run through a hexagonal gate; rows with a missing value, a duplicate or an outlier are tagged and drop out, clean rows stack into a tidy table",
 "music": {"mood": "ledger", "bpm": 100}, "fadein": 0.04, "cover": {"scene": 1, "t": 7.4},
 "scenes": [
  {"bg": "dark", "dur": 2.6, "glow": "#2F6BFF", "shake": [{"t": 0.5, "amp": 20}], "elements": [
    logo_hud(365),
    T("بياناتك نظيفة؟", 570, 108, t=0.0, anim="slam", dur=0.4),
    T("نظّفها قبل التحليل.. لا بعده", 730, 50, "almarai-xb", t=0.5, color="#A9CCFF")]},
  {"bg": "dark", "dur": 8.8, "glow": "#1B3A8F", "cut": True,
   "sfx": [{"t": r["t"] + 0.55, "kind": "tap" if r["kind"] == "ok" else "pop"} for r in rows],
   "elements": [
    T("تنظيف البيانات", 330, 58, t=0.0, anim="wipe", dur=0.5),
    T("ثلاثة أخطاء تُفسد التحليل", 420, 40, "almarai-xb", t=0.3, color="#A9CCFF"),
    {"type": "sieve", "y": 720, "gate_x": 700, "x_in": 1320, "x_out": 300, "table_top": 540, "row_h": 70, "t": 0.2,
     "rows": rows, "tags": {"miss": ["قيمة مفقودة", "#F28C28"], "dup": ["صف مكرّر", "#E8457E"], "out": ["قيمة شاذة", "#E8457E"]}},
    T("بيانات نظيفة = نتائج موثوقة", 1160, 54, t=6.9, anim="pop", grad="warm")]},
  {"bg": "light", "dur": 3.6, "glow": "#8FB8FF", "elements": [
    T("قبل أي اختبار:", 380, 62, t=0.0, color=NINK, shadow=False),
    P("عالج القيم المفقودة", 540, 40, t=0.3, bg=SAPH, fg="#FFFFFF"),
    P("احذف الصفوف المكرّرة", 660, 40, t=0.55, bg=SAPH, fg="#FFFFFF"),
    P("افحص القيم الشاذة", 780, 40, t=0.8, bg=SAPH, fg="#FFFFFF")]},
  ncta("purple", "جمع البيانات وتجهيزها", "تصميم الاستبانة • التوزيع • التنظيف"),
 ],
 "caption": ("🧹 بياناتك نظيفة؟ نظّفها قبل التحليل.. لا بعده.\n\nثلاثة أخطاء صغيرة في ملف البيانات تكفي لتغيير النتائج:\n"
             "1️⃣ القيم المفقودة: خلية فارغة تُسقط المشارك من بعض الاختبارات\n2️⃣ الصفوف المكرّرة: مشارك محسوب مرتين\n"
             "3️⃣ القيم الشاذة: رقم خارج المدى، مثل 47 في مقياس من 1 إلى 5\n\n"
             "✅ افحص التكرارات والمدى لكل متغير قبل أي اختبار، ووثّق ما عالجته في الفصل الثالث.\n\n"
             "💡 نسعد بمساعدتك في تصميم الاستبانة الإلكترونية وتوزيعها وتنظيف البيانات وتجهيزها للتحليل.\n\n" + N_CONTACT +
             "\n\n#المؤسسة_النابغة #تنظيف_البيانات #جمع_البيانات #SPSS #البحث_العلمي #الدراسات_العليا #طلاب_الخليج"),
})

for i, s in enumerate(N, 1):
    s["brand"] = "nabigha"
    write(f"nabigha/posts/bank-01/reel-{i:02d}.json", s)
