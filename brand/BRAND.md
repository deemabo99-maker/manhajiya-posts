# المنهجية للخدمات البحثية والعلمية — دليل الهوية والمحتوى

This file is the source of truth for every weekly batch of posts. Read it in full
before writing copy or rendering designs.

## Identity

- **Name:** المنهجية للخدمات البحثية والعلمية
- **Logo:** `brand/logo.png` (cut out from `brand/logo-original.jpg`). Always place it on a
  white rounded badge, never directly on a coloured background.
- **Look:** vivid purple backgrounds, light-grey/white panels, a purple → magenta → pink →
  orange → yellow ring gradient, and the motifs from past ads: dot grids, bold plus signs,
  small play-triangles, circular frames with the ring gradient.
- **Format:** 1080 × 1350 PNG (4:5), works for Instagram and Facebook feed.

### Palette (see `engine/kit.py` → `C`)

| Role | Hex |
|---|---|
| Brand purple | #9627C4 |
| Violet | #7B1FA2 |
| Plum (dark) | #4B1A5E |
| Night (darkest bg) | #24092F |
| Magenta / Pink | #C2309E / #E8457E |
| Orange / Yellow | #F28C28 / #FFC21A |
| Paper (light bg) | #F5F2F7 |
| Ink (text) | #1E1A22 |
| WhatsApp green | #1FAF5A |

### Fonts (`brand/fonts`, all SIL OFL)

- Headlines: **Noto Kufi Arabic** weight 800–900
- Sub-heads and body: **Almarai** (Bold / ExtraBold / Regular)
- Latin and numbers: DejaVu Sans Bold (system)

## Contact details (must appear on every design)

- WhatsApp: **00962778707204**
- Instagram: **@methodology_center**
- Facebook and X icons in the footer
- Based in Jordan; works online with Saudi Arabia, Iraq, Kuwait, Bahrain, Oman, UAE, Qatar,
  Algeria, Libya and Egypt.

## Services (from the owner's service guide, 2026)

1. **إعداد البحوث والرسائل الأكاديمية**
   - اقتراح عناوين مبتكرة لرسائل الماجستير والدكتوراه
   - الإرشاد في بناء خطة البحث (المقدمة، المشكلة، الأهمية، الأهداف، المنهج، الأدوات، الفرضيات)
   - مرافقة الرسالة من المقدمة إلى الخاتمة (استشارة، مراجعة، تعديل)
   - (Public wording only — see "Meta Community Standards" below. The owner's guide lists these as
     full preparation; never say so in a post, caption, reel or ad.)
   - مشاريع تخرج البكالوريوس بكافة التخصصات
   - التعديل والمتابعة المستمرة طوال فترة الرسالة
2. **الدعم المنهجي وجمع البيانات**
   - توزيع الاستبيانات الإلكترونية عبر نماذج جوجل (Google Forms)
   - (جمع البيانات المالية من بورصة عمان: still offered, but never mentioned in weekly posts — owner, 13 Dec 2026)
   - توفير المراجع والكتب والدراسات السابقة (عربية وأجنبية)
   - إعداد الإطارين النظري والميداني واستخراج النتائج
   - إعداد أدوات الدراسة (الاستبيانات والبرامج التدريبية والإرشادية)
3. **التحليل الإحصائي والبرمجة**
   - خدمات البرمجة والدعم التقني المخصص للبحوث والأبحاث التطبيقية والتكنولوجية
   - التحليل الإحصائي للبيانات بدقة وربط النتائج بالفرضيات
   - تحكيم أدوات الدراسة والاستبيانات بنخبة من أعضاء هيئة التدريس بالجامعات العربية
4. **النشر العلمي والدراسات المتقدمة**
   - إعداد أبحاث النشر والترقية لأعضاء هيئة التدريس
   - استلال أبحاث النشر من الرسائل حتى مرحلة قبول النشر بالمجلات العالمية المصنفة
     **Scopus Q1 / Q2 / Q3 / Q4** (owner's correction: always list all four, Q1 included)
   - صياغة الأوراق العلمية في التخصصات التربوية والإنسانية والنفسية، ومقترحات البحث (Proposal)
5. **الخدمات المساندة والتعليمية**
   - التدقيق الإملائي واللغوي للأبحاث والرسائل
   - تقديم خدمات الترجمة المعتمدة بدقة عالية
   - تصميم عروض تقديمية احترافية (PowerPoint)
   - دورات تدريبية "أونلاين" لمختلف التخصصات الجامعية
6. From past ads: فحص الاقتباس ببرنامج Turnitin، التنسيق الشكلي والتنضيد، مراجعة الدراسات السابقة،
   استشارات مجانية.

## Rules for designs

- **Owner's standing request (26 Oct 2026): every design must be distinctive, innovative and
  eye-catching ("مميزة ومبتكرة وجذابة").** Reusing the same few layouts is not enough:
  - Every week, at least **2 of the 4 designs use a brand-new template** written for that
    batch (add it to `engine/templates.py`), with a new composition idea: e.g. big-number
    typography, split diagonal layouts, a mock phone/chat screen, a "before → after" panel,
    a calendar or checklist card, a journal-cover mock-up, a timeline, an infographic,
    a bold quote card, layered paper cards, isometric-style stacks, a myth vs. fact card.
  - Never repeat the same template two weeks in a row; alternate dark, vivid-purple and light
    backgrounds across the week.
  - Every design needs one strong focal point (oversized headline, illustration or number)
    and a clear visual hierarchy; it should stop the scroll on a phone screen.
  - Before scheduling, compare the batch against the last 3 batches side by side; if a
    design looks like an earlier one, redesign it.
  - Reels: new hook, new scene layouts and new motion each week (not just new text).
- One service (or one angle on a service) per post; rotate through all six groups above.
- Headline ≤ 4 words per line, max two lines; at most 3 bullets or 6 short cards.
- Every design: logo badge, WhatsApp pill with the number, social footer, a short CTA line.
- No invented claims: no prices, guarantees, percentages, counts of clients or "100%".
- Graphic illustrations only (shapes, charts, icons). No people photos unless the owner
  supplies licensed images.

## Rules for captions (owner asked for stronger captions, 26 Oct 2026)

- **Owner, 13 Dec 2026 — the page publishes ordinary support, awareness and training content,
  not a sales list.** "الكابشن ما بدي فيه أي معلومات مالية أو أي شيء يثبت إنا بنكتب أبحاث أو
  رسائل؛ بدي نشر طبيعي جداً كمحتوى دعم وتوعية وتدريب." So every caption (posts and reels):
  - **teaches something first**: a practical tip, a common mistake and how to avoid it, a
    concept explained (sample size, Cronbach's alpha, APA, the research gap, Q1–Q4…). The
    reader should learn something even if they never message us.
  - mentions us only lightly at the end, as **support, consultation, review or training**
    («نسعد بمساعدتك»، «احجز جلسة إرشادية»، «انضم إلى دورتنا»), never as doing the work.
  - contains **no financial information at all**: no prices, fees, discounts, payment talk,
    stock-exchange or company financial data (and no #بورصة_عمان / #بيانات_مالية tags).
  - contains **nothing that suggests we write research, theses, proposals or papers**:
    besides the Meta banned list below, also avoid «نجهّز لك»، «نسلّمك»، «جاهز للتسليم»،
    «استلال بحث من رسالتك»، «صياغة الأوراق العلمية»، «إعداد أبحاث النشر والترقية»، «نتولى عنك».
    Use «نرشدك»، «نراجع معك»، «ندرّبك»، «نوضّح لك»، «تعلّم كيف…».
- Modern Standard Arabic. Structure: **hook** (emoji + a question or a fact the student
  recognises) → **the lesson** (2–4 short lines or ✅ tips that teach) → **one line of support**
  (consultation / review / course) → **contact block** → hashtags (topic and learning tags,
  e.g. #البحث_العلمي #نصائح_للباحثين #منهجية_البحث).
- The contact block is mandatory and always exactly:

```
📞 للتواصل والاستفسار:
📱 رقم الهاتف: 00962778707204
💬 تواصل معنا مباشرة عبر واتساب: wa.me/962778707204
```

- 6–8 hashtags, always starting with #المنهجية.
- No invented numbers, prices or guarantees. Up to ~1,100 characters is fine.

## Meta Community Standards — wording rule (owner, 11 Dec 2026: "اتبع قواعد ميتا في النشر")

Facebook restricted an old post of the page (8 Feb 2026: «انشر في مجلات #سكوبس المعتمدة #والمضمونة
فقط لدينا») under **Prohibited documents and financial services**. That standard bans content that
offers *"services that offer to write papers on behalf of the user"*, products that enable cheating,
and fake educational documents
(https://transparency.meta.com/policies/community-standards/restricted-goods-services/).
Repeated strikes can limit the page's reach and its ads. So every post, caption, reel, story and ad,
for both brands, follows this before it is scheduled:

- **Never offer to write for the student.** Banned phrasing: «نكتب رسالتك / بحثك / خطتك»، «نعدّ لك
  الرسالة كاملة»، «إعداد الرسائل كاملة»، «نعدّ خطة البحث كاملة»، «رسالة جاهزة»، «بحث جاهز للبيع»،
  «اشترِ بحثك»، «نسلمك الرسالة»، «نحل الواجبات / الامتحانات».
  A second post was removed on 5 Dec 2026 for «إعداد البروبوزال، وكتابة خطط…» (a services list), so
  **«إعداد» / «كتابة» followed by الرسالة / البحث / الخطة / البروبوزال / الأطروحة / المشروع is banned
  in any form**, even without «كاملة». Use «الإرشاد في…» / «المساعدة في بناء…» / «مراجعة…» instead.
- **Never promise an outcome.** Banned: «مضمون / مضمونة»، «قبول مضمون»، «نشر مضمون»، «نجاح مضمون»،
  «فقط لدينا»، «100%»، any acceptance or grade guarantee. Scopus is always "journals classified
  Scopus Q1 / Q2 / Q3 / Q4" with "متابعة حتى مرحلة قبول النشر" — never a promise of acceptance.
- **Frame every service as support the researcher keeps ownership of:** استشارة، إرشاد، مرافقة،
  مراجعة، تدقيق لغوي، تحليل إحصائي لبياناتك، جمع البيانات، توزيع الاستبيان، تحكيم الأدوات، ترجمة،
  تنسيق، فحص الاقتباس، تدريب، «نراجع معك»، «نرافقك»، «نساعدك في بناء…»، «ملاحظات المشرف نعالجها معك».
- **Never** certificates, degrees, attendance letters, acceptance letters or any document "issued"
  for someone, and nothing about exam answers.
- Visuals follow the same rule: no "ready thesis for sale" props, no stamped acceptance letters,
  no "guaranteed" stamps. A stamp may say «جاهزة للمراجعة» or «جاهزة للتحليل», not «مقبول».
- Check: before scheduling, grep every caption and every on-screen text of the batch for the banned
  words above (both lists) and rewrite any hit. Report the check in the owner's summary.

## Weekly workflow (owner's choices, 26 Oct 2026)

Runs every **Sunday morning** (Amman time). The owner chose **direct scheduling**: no
approval step — prepare, schedule, then send the owner a summary with all files.

Each week = **3 image posts + 2 reels** (owner's change, 27 Oct 2026), plus WhatsApp-status
versions of the 3 designs.

| Slot | Content |
|---|---|
| Monday 10:00 | image post 01 |
| Tuesday 10:00 | image post 02 |
| Wednesday 10:00 | image post 03 |
| Thursday 19:00 | reel 1 |
| Saturday 19:00 | reel 2 |

Five items a week is exactly **20 a month**, the free Metricool plan's publishing cap, so a
normal week schedules in full. In a month that spans five posting weeks the cap bites: drop
image posts first and keep both reels, then tell the owner which post was dropped and why.

Steps:

1. Pick the next batch number (`posts/batch-NN`, NN = highest existing + 1). Read the
   `content.json` and every reel JSON of the last 3 batches (`reel-1.json`, `reel-2.json`,
   and `reel.json` in batch-01, which predates the two-reel week) so services, hooks,
   headlines and
   templates are not repeated, and so the reel service rotation below carries forward.
2. Create `posts/batch-NN/content.json` (3 posts: template + copy + caption) and
   `posts/batch-NN/reel-1.json` + `reel-2.json` (each with `service`, scenes and caption).
   Use 3 different templates; add a new template to `engine/templates.py` when the rotation
   gets repetitive.
3. Render: `python3 engine/render.py posts/batch-NN`,
   `python3 engine/story.py posts/batch-NN`,
   `python3 engine/reel.py posts/batch-NN/reel-1.json posts/batch-NN/reel-1.mp4`,
   `python3 engine/reel.py posts/batch-NN/reel-2.json posts/batch-NN/reel-2.mp4`.
4. Look at every PNG and a contact sheet of frames from both reels: no overlaps, no clipped
   text, phone number exactly 00962778707204, Scopus always Q1/Q2/Q3/Q4. Fix and re-render.
   Run the Meta Community Standards wording check (section above) on every caption and on-screen
   text; nothing that offers to write for the student or promises an outcome is scheduled.
5. Write `posts/batch-NN/captions.md`, commit and push to `main`.
6. Media links for Metricool:
   `https://raw.githubusercontent.com/deemabo99-maker/manhajiya-posts/main/posts/batch-NN/01.png`
   (reels: `reel-1.mp4` with `reel-1-cover.png` as `videoThumbnailUrl`, same for 2).
7. **Monthly cap:** Metricool free plan publishes max **20 posts per calendar month**
   (a reel counts). Before scheduling, call getScheduledPosts for each month the week
   touches and count posts already there. If a slot would make a month exceed 20, drop an
   image post — never a reel — and tell the owner which one and why.
8. Schedule with createScheduledPost: brand id 7664477, timezone Asia/Amman,
   providers facebook + instagram, autoPublish true; images `type: POST`,
   reels `facebookData.type REEL` + `instagramData.type REEL, showReelOnFeed true`.
9. Verify with getScheduledPosts, then send the owner (SendUserFile): the 3 designs, the 3
   story PNGs, both reels and `captions.md`, with a short Arabic summary of what goes out
   when and which service each reel covers.

## Paid ad reels

Paid Meta ad reels follow a different standard from the weekly organic ones: see
 (shared by both brands). Do not build an ad reel from the rules below.

## Weekly reels (owner's change, 27 Oct 2026)

**Two** 9:16 reels every week (1080 × 1920, ~20 s, H.264 + original background music), built
with `engine/reel.py`, scheduled as Facebook REEL + Instagram REEL in Metricool.

Each reel covers **one service**, and the two in a week cover two different ones. Data
collection is no longer the standing subject: it is one entry in the rotation like the rest.
Work down this list and start again at the top, so no service waits more than a few weeks:

1. رحلة الرسالة من العنوان حتى المناقشة: إرشاد ومراجعة ومتابعة
2. الإرشاد في خطة البحث (Proposal) ومشكلة الدراسة
3. جمع البيانات: الاستبيانات الإلكترونية عبر Google Forms
4. التحليل الإحصائي وربط النتائج بالفرضيات
5. النشر العلمي في Scopus Q1 / Q2 / Q3 / Q4 و Arcif
6. أدوات الدراسة وتحكيمها
7. المراجع والدراسات السابقة
8. التدقيق اللغوي وفحص Turnitin والتنسيق
9. مشاريع تخرج البكالوريوس
10. النشر العلمي والترقية: الإرشاد والمراجعة لأعضاء هيئة التدريس
11. الترجمة والعروض التقديمية للمناقشة

**Owner, 13 Dec 2026: Amman Stock Exchange (بورصة عمان) financial-data collection is dropped
from all weekly content** — no reel, image post, caption, bullet, hashtag or on-screen text
mentions بورصة عمان, البيانات المالية or #بورصة_عمان. (The rotation was 12 entries until batch-07,
which used the stock-exchange and Google Forms entries; carry on from «التحليل الإحصائي». Batch-08 used entries 4 and 5,
so batch-09 carries on from «أدوات الدراسة وتحكيمها».) Batch-09 used entries 6 and 7, so batch-10 carries on from «التدقيق اللغوي وفحص Turnitin والتنسيق». Batch-10 used entries 8 and 9, so batch-11 carries on from «النشر العلمي والترقية: الإرشاد والمراجعة لأعضاء هيئة التدريس».

Record each week's two services in `reel-1.json` / `reel-2.json` under a `"service"` key, so
the next run can read the last 3 batches and carry the rotation forward.

File names are `reel-1.json` → `reel-1.mp4` (+ `reel-1-cover.png`) and the same for 2.

### Reel creativity standard (owner, 28 Oct 2026: "٢ ريلز ابداعي" is the week's priority)

The two reels are the most important thing the weekly run produces. Judge them the way the
owner will: in the first second on a phone, does this stop the scroll? Three hard rules:

1. **Each reel is built on a visual idea, not a list of text cards.** Pick a different
   *format* for each of the two, and a format not used in the last 3 batches. Formats worth
   building, each needing its own motion: a countdown or timer driving the edit · a split
   screen comparing two paths · a phone screen being typed into · a document filling itself
   in line by line · a chart drawing itself to a result · a stamp-of-approval climax · a
   journal cover assembling · a checklist ticking off under time pressure · a question
   fired at the viewer and answered · numbers counting up · a path or timeline travelled
   end to end · one object revealed from an unexpected scale.
2. **Extend the engine every week.** Each run adds at least one genuinely new element type
   or animation to `engine/reel.py`. Elements so far: text, pill, whatsapp, logo, card,
   doc, table header/row, ring, grid, cycle (batch-01); box, stamp, and the self-drawing
   path, chart, typewriter, scatter, burst (batch-02). Animations: up, right, left, pop,
   fade, pulse (batch-01); slam, drop, wipe, plus scene camera push-in, shake on impact,
   hard cuts, music moods (calm/drive/rise) and synthesised sfx (batch-02); likert questionnaire row,
   reviewer pen `mark` (circle/underline/strike/tick/arrow), flying `fly` cards, `refcard`, world-space
   `dolly` camera for scale reveals (hi-res sprites via `res`), `iris` mask reveal, button `press`,
   generic `out` exit, moods focus/lift and sfx tick/pen/flick/tap/swell (batch-03); the `phone` chat screen
   typed into (letters land in the input, send, "typing…" dots, reply bubbles, auto-scroll, WhatsApp contact
   bubble), the `proof` page (magnifying `loupe` that leaves corrected words behind it / `scan` beam with
   highlighter strokes and source tags), the `snap` page whose crooked blocks snap onto margin guides, the
   lower-third `orbit` imagery, a full-bleed edge texture on every background (Meta border guard), moods
   glass/chat and sfx send/pop/scan/fix/snap (batch-04); the running `hourglass` (draining sand, falling grains, growing mound,
   `flips` that turn it over), the time-pressure `checklist` sheet (empty boxes throb pink, draw-on ticks, highlighter
   swipe, progress bar, a WhatsApp `cta` row), the particle `morph` (a line dissolves into grains sampled from its own
   glyphs and re-forms elsewhere as another line), the presentation `deck` (slides turned over one by one), moods
   pressure/bridge and sfx sand/flip/morph/clock (batch-05); the 3-D `book` (a bound thesis projected in true
   perspective with yaw/pitch/scale keyframes, a page block that thickens chapter by chapter with coloured thumb-index
   bands on the fore-edge, a cover that crossfades from blank to typeset, a back cover that carries the CTA when the book
   is spun round) and the split-flap `flap` cell (folds through scrambled values before it lands, per-value styles, a
   clack per fold — departures boards and flip-clock countdowns), moods bound/depart and sfx flap/riffle (batch-06); the mechanical
   `odometer` (rolling drums in true cylinder projection — one digit plus slivers of its neighbours, motion blur at speed,
   staggered settle with a latch bounce, unchanged drums stay put, so 2020 → 2021 only rolls the last drum), the live
   spreadsheet `ledger` (an Excel-style cursor with fill handle glides cell to cell, each figure counts up as it is keyed in
   with a yellow flash, the formula bar echoes the active cell, rows verified by a green sweep + tick, `exit` shrinks it into
   a file), the questionnaire `formcard` (answers picked, send pressed, the sheet folds into a paper plane and is launched on
   a swooping arc), the paper-plane `flight` (Catmull-Rom route through waypoints, tangent heading + banking on turns, dashed
   contrail over a dotted planned route, waypoint pins that ripple green with a reply bubble as the plane passes, `land`),
   a `lock_x` follow camera that rides a route vertically only, moods ledger/flight and sfx ratchet/latch/key/plane/ping/fold
   (batch-07); and for reel bank 02 (`engine/bank02.py`, Dec 2026) the sampling `crowd` with a picking lens, the
   reliability `gauge`, the jigsaw `puzzle` with an open gap, citation `tokens` that reorder, `sortbars` that sort and
   split into quartiles, the decision `tree`, the scanning `radar` page, the `keylock`, the `honey` comb of flipping
   cells and the data `sieve` gate; plus `engine/brands.py`, which re-skins the engine for المؤسسة النابغة; the
   hypothesis-test `bell` card (normal curve traced on with its own fill painting behind the pen, rejection tails swept in
   from the outside with dashed critical lines, a test-statistic needle that counts its value live, hesitates short of the
   critical value and punches through — flash, ripple, verdict pill) and the quartile `target` (rings wiped in clockwise Q4 →
   Q1, a spring-lagged aiming reticle that locks on band by band, a dart thrown in perspective from below the frame that
   sticks with a decaying wobble), a typewriter `caret_until` hand-off, moods verdict/target and sfx sweep/thud/aim/throw (batch-08). Batch-09 added the torn split-screen `seam` (a jagged tear drawn down the frame, two tinted worlds, a knob, keyframed x so one world *pushes* the other out; elements tagged `"side": "L"/"R"` are rendered on per-side layers and clipped live at the tear), the `glitch` animation (RGB channel split + sliced, displaced copies in bursts at `bursts` times), the investigation `board` (full-bleed felt, index cards that drop in and swing on their pins and slide between keyframes, red yarn drawn pin to pin with a hanging sag that twangs when tied, a dashed '؟' slot the gap card slams into, `from_anchor: bottom` ties), moods split/board and sfx rip/glitch/pin/twang (Karplus-Strong pluck). Batch-10 added the `peel` page stack (the top page is peeled back corner-first with a true fold — the fold line is the perpendicular bisector of corner→fingertip, the flap is the page's own back reflected across it with a mirrored ghost of its print and crease shading, it casts a soft shadow, the uncovered page gets a contact shadow; `teases` lift a corner and drop it back; each uncovered page plays in its highlighter strokes, cause labels and draw-on green ticks; peeled pages drop into a discard `pile` below as lower-third imagery) and the gravity `stack` tower (blocks fall in accelerating, squash-and-stretch on landing with a damped rebound while the tower compresses, widths taper into a pyramid, `bad` blocks land crooked, rock and topple away, a WhatsApp `crown` drops on top, a dashed `ghost` blueprint of the slots still to fill, a perspective stage `ground` that bleeds to the bottom edge), moods layers/tower and sfx peel/block/topple.
   Formats used:
   batch-01 text cards + table; batch-02 chart drawing itself (statistics), journal cover
   assembling → stamp climax (Scopus); batch-03 document filling itself in → red-pen review →
   submit-button CTA (study tools), unexpected scale reveal / powers-of-ten pull-back → cards
   sorted → research gap filled (references); batch-04 question fired and answered — three
   sub-questions answered on a live page under a loupe / scanner / snapping guides (proofreading,
   Turnitin, formatting), phone screen being typed into with the CTA landing inside the chat as a
   WhatsApp contact bubble (bachelor graduation projects); batch-05 checklist ticking off under
   time pressure — an hourglass turned over in the hook keeps draining beside the promotion file and the
   last row ticks as the WhatsApp CTA (faculty promotion research), split screen Arabic/English with each
   heading dissolving into particles through the seam and re-forming translated → a slide deck turned over,
   the CTA landing as its last slide (certified translation & presentations); batch-06 one object built in front of
   you → stamp climax — a 3-D thesis goes from a blank board to a titled, chapter-indexed volume, takes the
   'جاهزة للمناقشة' stamp, then spins round so the CTA lands on its back cover (thesis from title to defence), and a
   countdown driving the edit on a split-flap departures board — 07 → 00 while the seven proposal elements clatter in
   and turn green, the CTA landing mid-reel as the board's green boarding row (research proposal); batch-07 numbers counting up — a
   listed company's annual statements keyed into a live spreadsheet cell by cell while a year odometer rolls 2020 → 2024,
   rows verified, the sheet shrinks into an Excel file, then the twist 'وآخر رقم تحتاجه لبحثك..' as a 14-drum odometer
   latches onto the WhatsApp number (Amman Stock Exchange financial data; CTA at the end as the reel's last number), and a
   path travelled end to end — a questionnaire filled in and folded into a paper plane, a follow camera rides it through
   five target-sample pins that ripple green, pulls back on the whole route, and the route's destination is the WhatsApp
   pill (Google Forms questionnaires; CTA mid-reel as the end of the road); batch-08 a chart drawing itself to a result — a
   hypothesis test drawn live, the t needle crossing 1.96 into the rejection tail ('النتيجة تدعم H1'), then the interpretation typed
   onto a results page with a pen underline and tick, CTA at the end (statistical analysis and hypotheses), and a question fired
   and answered — 'Q1 أم Q4؟' on a quartile target, a reticle explaining each quartile, the twist 'السر ليس في الأعلى.. بل في الأنسب
   لبحثك' as a dart sticks in Q2, CTA mid-reel right under the dart (Scopus Q1–Q4 and Arcif). batch-09 split screen comparing two paths — one questionnaire torn into two worlds: left sent out untested and glitching into 'بيانات مربكة', right reviewed by pens into 'أداة صادقة', then the right world pushes the tear across and shoves the left out, closing card of three review steps, CTA at the end (study tools and their validation); and an investigation board — study cards pinned in a messy pile, regrouped by theme, strung together with red yarn down to an empty '؟' slot that the gold card 'فجوتك البحثية' slams into, CTA mid-reel under the headline (references and previous studies). batch-10 layers peeled back one by one — 'ماذا يرى Turnitin؟': a draft page peeled off to the similarity report (three lines highlighted with their causes), peeled to the fixes, peeled to language and formatting, peeled to the CTA page — CTA at the end as the bottom of the stack (proofreading, Turnitin, formatting); and a tower built under gravity — 'مشروع تخرجك.. يصمد أم يسقط؟': six project blocks stack into a pyramid while two wrong blocks topple off, the WhatsApp pill drops on as the crown — CTA mid-reel (bachelor graduation projects). Reusing only these means the reel will move like last week's — so write the
   new one the format actually needs (a counter, a typewriter, a wipe, a mask reveal, a
   draw-on line, a camera push, a shake on impact) rather than forcing the idea into the
   existing set.
3. **Check them like the owner would.** Before scheduling, pull a contact sheet of frames
   from both reels and put it beside last week's. If the pacing, layouts or motion look like
   a repeat, rebuild rather than ship it. Also confirm the first second carries a hook on
   its own, with no text clipped and the Arabic shaped correctly.

Music stays original (synthesised in numpy) and there is no voice-over. Keep each reel around
20 seconds, and vary where the CTA lands instead of always closing the same way.

## WhatsApp status versions

`engine/story.py` wraps each feed design into a 1080 × 1920 status image with the WhatsApp
pill. They are not scheduled anywhere: WhatsApp has no publishing API, so the owner posts
them by hand.

## Templates (`engine/templates.py`)

| Template | Look |
|---|---|
| `spotlight_dark` | dark plum, big headline, 4 badges, 3 bullets |
| `steps_light` | light, purple diagonal header, numbered journey (up to 5 steps) |
| `chart_gradient` | purple gradient, white chart card, 3 pill bullets |
| `question_type` | white, giant question mark ring, hook + offer pill |
| `grid_cards` | purple header band, 2 × 3 service cards with icons |
| `myth_fact` | dark, crossed-out myth card + overlapping bright fact card, 3 chips (batch-02) |
| `chat_phone` | vivid purple, phone mock-up with a WhatsApp-style chat + 2 stickers (batch-02) |
| `before_after` | light, marked-up "before" page vs ticked "after" page with an arrow disc (batch-02) |
| `ticker_board` | dark, trading-terminal panel: candles + a ticked financial-items sheet, 3 chips (batch-03) |
| `clipboard_check` | vivid purple, giant gradient tick behind a clipboard checklist + sticker (batch-03) |
| `diagonal_split` | light/purple diagonal cut: giant Arabic word above, giant English word below, band (batch-03) |
| `big_number` | vivid purple, one giant ring-gradient numeral in a ring + the items it counts as white tabs (batch-04) |
| `layered_papers` | light, three fanned paper sheets: raw data → statistical output → result with the hypothesis ticked (batch-04) |
| `quartile_stairs` | dark, isometric staircase Q4 → Q1 with a journal landing on the top step (batch-04) |
| `thesis_cover` | dark, a 3-D bound thesis whose cover carries crossed-out draft titles and one glowing final title + sticky note (batch-05) |
| `route_timeline` | vivid purple, an S-shaped road climbing the post with 4 numbered stations and a data sheet at the summit (batch-05) |
| `laptop_class` | light, an open laptop playing an online class (play disc, lesson rail, progress bar) + floating chips (batch-05) |
| `funnel_filter` | vivid purple, a glass funnel: draft items fall in (weak ones struck out), reviewer seals on the waist, a validated tool card out of the spout (batch-06) |
| `cutout_paper` | light, a thesis page with a dashed cut-out window + scissors, the lifted piece tilted as a journal article with Q1–Q4 tabs (batch-06) |
| `calendar_card` | light, a ring-bound desk calendar: past days struck through, supervisor-note / revision tiles, the defence day circled in the ring gradient + sticky note (batch-07) |
| `quote_card` | dark, the supervisor's comment as a bold quote: giant ring-gradient quotation mark, red-pen squiggle, answer card with H1–H3 ticked (batch-07) |
| `donut_infographic` | vivid purple, a big ring-gradient donut in four numbered stages with leader-line labels and a mortarboard centre (batch-07) |
| `search_results` | light, a giant search bar with the typed query and a ring-gradient magnifier, filter tabs and three fanned result cards (batch-08) |
| `sticky_wall` | vivid purple, four sticky notes each with a spelling slip struck in red and the correct form in green, around a red-pen disc (batch-08) |
| `judges_panel` | dark, a questionnaire card with each item marked keep / reword / drop under an arc of five reviewer badges (batch-08) |
| `boarding_pass` | vivid purple, a tilted boarding pass to the defence day: route الرسالة → المناقشة, three tip fields, perforated stub with barcode, ring sticker (batch-09) |
| `anatomy_sentence` | dark, one problem statement set huge on a white slab in three tinted segments, bracketed and leader-lined to numbered label cards (batch-09) |
| `venn_methods` | dark, a giant two-circle Venn: quantitative (ring gradient) / qualitative (warm), the magenta overlap = mixed, a gradient rule pill (batch-10) |
| `keycaps` | vivid purple, a mechanical keyboard: struck dull keys (vague verbs), glossy gradient keycaps (measurable verbs), a space bar with a model objective (batch-10) |
| `population_lens` | light, a crowd of tiny figures (population) under a ring-gradient magnifier showing the coloured sample, callout + 3 rule cards (batch-10) |
| `dictionary_entry` | light, a dictionary page: huge Latin + Arabic headword, pronunciation, part-of-speech tag, numbered senses as rules, thumb tab and ribbon (batch-09) |
