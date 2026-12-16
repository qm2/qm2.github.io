# Museum Notes

Static pages for the existing GitHub Pages site. No client dependencies or build service.

## 专题写作与编排

- 用一两句第一人称观看札记开篇，从现场看见的一个细节写起，留一点诗意。沿用作者自己的感受，不替作者编造经历。
- 每次从全部亲见作品中挑选精品，兼顾造型、艺术史价值、实物证据与个人记忆。新旧作品用同一标准，不按博物馆分配名额。开篇照应整辑。
- 先并排放亲见作品的精选竖幅，保留原图构图供放大。照片、展签和札记在当前页展开，完整图录和深入研究另留入口。
- 删除重复的图注、操作提示和地图说明。数量从作品、照片与观看机构记录生成。
- 大专题保留完整档案，适合并看的同类作品可以另成小专题。沿用原有编号、照片和研究记录。
- 观看感受、现场展签、馆方记录和研究意见分别交代。有分歧时保留各自依据。

## 专题索引

- `/museum-notes/japanese-buddhist-sculpture/` 东瀛佛影，67组作品与对照、163张现场照片、16处观看馆址。见[专题维护说明](japanese-buddhist-sculpture/README.md)。

- `/museum-notes/`: cross-cultural notebook entrance.
- `/museum-notes/van-gogh/`: 追寻梵高，84条作品、164张现场照片；创作时序、题材并看、完整图录与独立观看地点索引。见[专题维护说明](van-gogh/README.md)。
- `/museum-notes/khmer-art/`: 高棉艺术，58条作品与展示记录、120张自拍、11家观看机构；五组个人重点、佛教形象细读、观看馆与原址双地图、年代与全图录。见[专题说明](khmer-art/README.md)。
- `/museum-notes/pala-stone/`: 帕拉黑石造像，23件图录作品（佛教15件、印度教8件）、46张现场照片、十二家观看馆址，另存1件前史研究对照。神话故事、历史导览与七组并看。9件复用喜马拉雅权威ID。见 [专题说明](pala-stone/README.md)。
- `/museum-notes/greek-roman-bronzes/`: 20 bronze viewing groups, four themes, history, comparison and museum/date atlas. See [topic documentation](greek-roman-bronzes/README.md). Rebuilds with the main museum generator.
- `/museum-notes/images-and-vows/`: fifteen South/North dynasties stone sculptures, five narrative chapters and eight published inscription texts. See [topic documentation](images-and-vows/README.md). Rebuilds with the main museum generator.
- `/museum-notes/himalayan-art/`: six chapters, 24 close readings and a data-driven geographic guide. See [topic documentation](himalayan-art/README.md) for image permissions, stable work IDs, filtering, checks and adding future visits. Regenerate with `python3 scripts/build_himalayan.py` or the full museum build.
- `/museum-notes/yongle-xuande/`: four court sculptures, one standing-Buddha comparison and three ritual objects. Reuses the Himalayan canonical records/photos, with Cernuschi aliases and separate loan-viewing locations. See [topic documentation](yongle-xuande/README.md). Built last by `scripts/build_museum.py`.
- `/museum-notes/chinese-painting/`: Chinese painting and calligraphy; first batch has 13 works and 76 photographs from the Nelson-Atkins Song landscape exhibition. See [section notes](chinese-painting/README.md) for pairing, ordering and attribution. Regenerate with `python3 scripts/build_paintings.py`, then `python3 scripts/build_museum.py`.
- `/museum-notes/chinese-buddhist-art/`: Chinese Buddhist Art section, containing material entries and thematic reading.
- `/museum-notes/buddhist-sculpture/`: first collection, 36 objects seen in 14 museums (including loaned works).
- `/museum-notes/wood/`, `/lacquer/`, `/stone/`, `/bronze/`, `/mixed/` (all under `/museum-notes/`): permanent material pages, generated from the same data as the topic. The current counts are 22, 6, 4, 2, and 2. Classification follows structure and technique rather than surface color; the complete material description remains on each card.
- `buddhist-sculpture/data/objects.json`: editorial source of truth, including the exact original photo and label filenames, original museum titles, accession numbers, uncertainties and source links.
- `buddhist-sculpture/images/`: 36 object photos and 3 supplementary sutra photos, copied unchanged from the user's archive and subsequent uploads. Label photos remain in `/home/qingxi/museum/source/` and are not included in the public page.
- `../scripts/build_museum.py`: regenerate the notebook, Chinese Buddhist Art section, topic, and five material pages after editing the JSON. Run `python3 scripts/build_museum.py` from the repository root.
- `museum.css`, `museum.js`: responsive layout, filters, search, image dialog. All object content remains readable without JavaScript.

## Source notes (2026-09-20)

Original archive: `/home/qingxi/museum/中国古代佛教木雕.zip` (64 JPEGs: 33 object photos, 31 label photos). Filename dates are not treated as dates of visits. Two labels cover two objects each; objects 217/218 share label 219, and 220/221 share label 222. Labels 223/225 precede their corresponding object photos 224/226. Every input photo is accounted for in the JSON.

Titles, dates and materials follow the photographed labels unless a note states otherwise. Notes on visible appearance are editorial descriptions of the photos, not invented personal memories. A story without an online link is a paraphrase of the explicitly paired label; it is not a claim of independent online verification. No dimensions, temple origins or personal visit dates have been invented. No third-party image is used.

Online records checked for the additional provenance and conservation notes:

- Nelson-Atkins 34-10: https://art.nelson-atkins.org/objects/597/guanyin-of-the-southern-sea — C. T. Loo by 1933–1934; acquired 1934. The account of Sickman seeing disassembled pieces in snow is a later recollection; the museum flags uncertainty over the first encounter and dealer identity.
- Rijksmuseum AK-MAK-84: https://www.rijksmuseum.nl/en/collection/object/Guanyin--f0a89d281d74f34cb0df0f13a22d4e00 — Paul Houo-Ming-Tse, Edgar Worch, Otto H. Kahn and widow; acquired by the Asian Art Society 1939; museum loan 1972. Willow and paulownia.
- Met 28.56: https://www.metmuseum.org/art/collection/search/42731 — current record says multiple-woodblock construction; the photographed label uses the less precise woodblock construction.
- Cleveland 1984.70, 1980.80, 1963.581, 1981.53, 1983.86: individual records at https://www.clevelandart.org/art/{accession}. 1963.581 was verified against the record (not 1966.581).
- Princeton y1950-66: https://artmuseum.princeton.edu/art/collections/objects/23888 — Yamanaka & Co. by 1923, Mathias Komor, museum 1950; probable Ming surface decoration.
- Walters 25.9: https://art.thewalters.org/object/25.9/ — Yamanaka & Co., Henry Walters 1920, bequest 1931; twelve wood pieces, five lacquer layers.
- Walters 25.256: https://art.thewalters.org/object/25.256/ — bulked lacquer, not simply wood.
- Penn C408A: https://collections.penn.museum/collections/object/179391 — purchased from C. T. Loo in 1924; label abbreviates accession C408.
- Seattle 35.17: https://art.seattleartmuseum.org/objects/11035/watermoon-guanyin — online 10th–late 13th century differs from photographed label's 12th–13th century; both noted.
- Cernuschi M.C. 6274: https://www.parismuseescollections.paris.fr/fr/musee-cernuschi/oeuvres/guanyin-assise — bronze, 16th–17th century; label 206 specifically states Don Loo Ching-Tsai, 1921.

Open editorial points, shown on the page where relevant:
- Guimet seated limestone Avalokiteshvara (photo 199): accession illegible; do not invent it. Museum identified from the Guimet labels and batch context. Photo 200 says limestone, not wood.
- Nelson-Atkins 51-42: photographed label says repair/repainting in 1348. A search result for a scholarly book's illustration list refers to a 1349 document; retain the photographed label explicitly until these are reconciled.
- Portland 38.52: museum attribution supported by label's Ella M. Hirsch Fund and matching published collection images; no online object page verified. No earlier provenance added.

Local preview: `python3 -m http.server 8765 --bind 127.0.0.1` from the repository root. This work does not itself push or publish the site.

## Additional uploads, 2026-09-20

Twelve loose JPEGs (259–270) in `/home/qingxi/museum/`:

- 259/260: Tang dry-lacquer Buddha head, Xuzhou Collection, displayed at MFA Houston. Collection ownership distinguished from display location. Museum exhibition source: https://www.mfah.org/art/exhibitions/buddhanature . Supporting caption in the museum magazine credits: https://static.mfah.com/documents/spring-2026-h-mag---for-the-apparel-oft-proclaims-the-man.17146491522394815155.pdf .
- 263/264: Jin wood Guanyin, New Orleans Museum of Art, 85.209. Story about the 1985 examination and two cavities follows label 264. Museum attribution also corroborated by Shih-shan Susan Huang, “Reassessing Printed Buddhist Frontispieces from Xi Xia” (2014), color plate 12 and figs. 25–28: https://shihshansusanhuang.com/wp-content/uploads/2022/09/2014_Susan-Huang_Reassessing-Printed-Buddhist-Frontispieces-from-Xi-Xiacompress.pdf .
- 265/266: Met 19.186, dry-lacquer Buddha, probably Amitabha: https://www.metmuseum.org/art/collection/search/42163 .
- 267/268: Heaven Ascending Sutra, 1155, 85.209.4; label explicitly identifies it as found inside the Guanyin. 269/270 show frontispiece and dedication details. These three images appear within object-263's notes, without increasing the sculpture count. Filename 262 is another overview of the same sutra; retained as an alternate, not published twice. Transcription/date follow photographed label 268 (1155) and visible 贞元三年, not the earlier provisional reading.
- 261: label for Northern Qi sandstone Buddhist Votive Stele, 2014.39. User confirmed this was an accidental upload. Recorded as excluded in `data/intake.json`; no outstanding photo request. Original file retained.

Original filenames and image dimensions are kept in JSON. To add work: copy the object photo to `images/`, add a record with photo/label mapping and dimensions, and regenerate. Counts, museum options and material pages update from the data. A `related_photos` list supports supplementary photos with their own captions and source mappings.

## Preview from a remote SSH workspace

Start the server on the remote machine in the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1
```

On the browser's **local** computer, open an SSH tunnel using the same host or alias normally used to connect:

```sh
ssh -N -L 8765:127.0.0.1:8765 USER@HOST
```

Leave that terminal open and browse to `http://localhost:8765/museum-notes/`. VS Code Remote users can instead forward port 8765 in the Ports panel. If local 8765 is occupied, use `8766:127.0.0.1:8765` and browse to local port 8766. The preview is bound to loopback; it does not publish the website.

Expanded object-263 notes cover the sutra title, dated dedication, distinction between print and sculpture dates, Dizang frontispiece, and visible donor wishes. Label and user photographs supply the basic information; iconographic interpretation cites Huang (2014), p. 153, figs. 27–28. The paper lists 82.209.4 in its figure list, whereas the photographed museum label reads 85.209.4; the page follows the label and discloses the discrepancy. No full transcription is claimed.

## Editorial hierarchy and personal notes

The notebook home `/museum-notes/` is the cross-cultural entrance. `/museum-notes/chinese-buddhist-art/` is the parent section for the current objects, material pages and the 自在之姿 topic. Existing object, image and category URLs remain valid; breadcrumbs and return links expose the parent section. Future sections are listed in `sections.json`, as non-clickable plans until content exists. Gandhara/Mathura remains a potential topic. Caravaggio is now a topic within European painting. Additional topics should reference shared object records rather than duplicate editorial data.

Objects may optionally contain a `personal_notes` list. Each item requires `kind` (`visit_memory`, `photo_reflection`, or `onsite`) and `text`; `written_on` is an optional actual writing date, never an inferred visit date. Notes render under “我的观看” separately from visual descriptions and scholarly notes, on all pages featuring the object. Empty or missing notes produce no placeholder. No personal recollections have been authored on the user's behalf. Preserve uncertainty in the user's own wording, and distinguish current impressions from memories of the original visit.

## Writing and image budget

User preference: keep Chinese prose conversational and close to the user's own wording. Avoid generic lyrical introductions, formulaic conclusions and inflated descriptions. Personal impressions must come from the user; preserve short, incomplete memories without filling in invented experiences. Factual notes remain precise and sourced.

As of this first publication, the 39 JPEGs total 9,676,342 bytes; all website files total approximately 12.1 MB. Keep original archives and future full-resolution camera files outside this repository. Prefer web-sized copies for new uploads; avoid repeatedly replacing large binaries, since Git keeps their history. Review image hosting/compression as the site grows into hundreds of MB. GitHub Pages currently limits published sites to 1 GB: https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits .

Museum pages use the public name Merton in headings, metadata, photography credits and copyright notices. The academic homepage keeps its existing name.

## Chinese painting batch, 2026-09-21

The new batch adds approximately 19.5 MB of unchanged JPEGs. Total website content is approximately 32 MB, excluding Git history. The 99-photo ZIP and extracted originals remain outside the repository; only 76 selected artwork photographs are published. Five era groups contain 1 Five Dynasties, 4 Northern Song, 1 Jin, 6 Southern Song and 1 Yuan work. Labels, repeated views and gallery context are accounted for in the section intake manifest.


## Painting expansion and topic links, 2026-09-21

Chinese painting now includes 32 works / 150 photographs from two ZIP batches (197 inputs). The homepage cover is attributed Li Cheng's *A Solitary Temple Amid Clearing Peaks*. The Chinese Buddhist Art section now links to 14 Buddhist paintings, including an independent seven-work Dunhuang unit. All painting data and canonical work pages remain under `chinese-painting/`; the two topic indexes reuse those records and images. Run `python3 scripts/build_paintings.py` then `python3 scripts/build_museum.py` to regenerate. See the painting README for the full cover and intake audit.


## Main painting index reduced, 2026-09-22

The Chinese painting homepage now counts/displays 18 traditional painting works, with overlapping subject filters. Fourteen Buddhist paintings remain in their own topic indexes; 32 total canonical work pages remain. Three reciprocal comparison groups connect ten works with editorial explanations. See the painting README for the tag and relationship schema. The bamboo painting's Chinese attribution follows the user's requested spelling, while the museum's English attribution remains in the detail page.


## European painting / Caravaggio, 2026-09-22

European painting is now an active section (`european-painting/`), with Caravaggio as its first topic (`caravaggio/`). The new batch contains 27 works (including the disputed *Narcissus*), 29 unaltered artwork/context photographs, and seven reciprocal comparison groups. See [the section README](caravaggio/README.md) for source mappings and editorial decisions. Run `python3 scripts/build_caravaggio.py` and `python3 scripts/build_museum.py` after editing its data. The ZIP and 24 label photos stay outside the public repository.


## European painting / Monet water lilies, 2026-10-06

`monet-water-lilies/` adds 16 water-garden paintings, one Orangerie ensemble record, with 25 unchanged personal photographs and five comparison groups. The Seattle private loan keeps ownership separate from viewing location. See [the topic README](monet-water-lilies/README.md) for all 44 input-photo decisions and the Houston identification. Run `python3 scripts/build_monet.py`, then `python3 scripts/build_museum.py`.

## Houston additions, 2026-10-08

Six inputs from `/home/qingxi/museum/extra` are accounted for in `extra-2026-10-08.json`. Monet 76.198 adds one painting and photograph (18 records / 26 photos total); the Japanese bridge group now includes the late Houston version. Sculpture object-259 keeps its identity, ownership and anchor: 688 replaces the main photo, 687 adds a close view, and 686 records the gallery. Label 689 supplements the existing label; all published images are unchanged copies. The old houston-259.jpg remains available at its original URL.

## Islamic art / al-Jazari, 2026-10-08

`islamic-art/` is now an active section, beginning with `al-jazari/`: three manuscript leaves photographed at Freer and MFAH, three independent detail pages and a comparison. `al-jazari/data/works.json` is the editorial source; the intake manifest pairs all three photos with their labels and records original hashes. See [the topic README](al-jazari/README.md) for identity evidence and unresolved manuscript relationships. The main museum builder also regenerates this unit and its entrances.

## Penn luohan addition, 2026-10-08

Added photo 741 / label 742 from the Yixian folder as object-741. The five-work luohan topic, ceramic index, sculpture archive and both parent entrances share the same object record. C66A (statue, purchased from Worch 1914) and C66B (base, C. T. Loo gift 1916) retain distinct acquisition histories. The intake manifest now covers ten inputs / five unchanged artwork photos. Notes cite the individual Penn catalogue records and Steinhardt's 2010 article; the Liao/Jin dating and cave-origin uncertainty are preserved. Optional source links on note sections use the existing source styling.

## Wuhan four-loves meiping, 2026-10-08

Added `yuan-blue-and-white/#wuhan-four-loves` from eight supplied Wuhan photographs (57–62, 64, 66). Photo 64 is the label; 60 is the cover / Zhou Dunyi scene, and 59 / 61 / 57 show Wang Xizhi / Lin Bu / Tao Yuanming respectively. Four JPEGs are copied unchanged; other views are accounted for as duplicates/context in the existing manifest. The unit now contains six blue-and-white works plus two comparisons, with eleven published photographs. The meiping comparison includes the Wuhan vessel and both Guimet examples. Optional `extra_photos` and `dimensions` fields reuse the existing related-photo and facts styling.

The label identifies Wuhan Museum ownership and dimensions (height 37.6 cm, mouth 6.2 cm, base 13 cm). No accession number is invented. Iconographic names follow Wuhan Museum's illustrated explanation reproduced by The Paper in 2020; the municipal culture bureau's 2022 report supplies the 1987 antiquities-shop purchase and 2010 merger history. The other, Hubei Provincial Museum bottle's royal-tomb excavation history is not transferred. No visit date inferred from filenames. The four scenes follow museum interpretation, with the published scholarly abstract's attribution debate noted briefly.


## Xiangtangshan, 2026-10-09

New `/museum-notes/xiangtangshan/` unit: 24 attributed sculptures, 1 separately disputed Cernuschi Buddha, 25 detail pages and 4 cross-museum comparison groups. Connected to the Chinese Buddhist Art directory as its fifth sculpture topic. Photo mappings, source discrepancies, excluded Penn luohan reuse and build commands are documented in [the topic README](xiangtangshan/README.md). Main build now generates this topic. Originals stay in the retained local ZIP; the site uses shared large JPEGs and thumbnails. Selected-sculpture summary: 59 + 1 disputed, deduplicated across topics.

## Guangsheng Temple murals, 2026-10-09

`/museum-notes/guangsheng-murals/` brings together three murals/fragments in two museums, with historical background and a comparison page. Two new canonical painting records join the existing Tejaprabha page, bringing Buddhist painting to 16 works. The topic reuses shared records and photographs; see [intake and research notes](guangsheng-murals/README.md). `build_museum.py` now also regenerates painting pages through `build_guangsheng.py`.

## Cisheng mural notebook, 2026-10-10

`/museum-notes/cisheng-murals/` joins Guangsheng as a separate temple-focused painting unit. Five records include a related Guimet fragment; only Princeton y1952-41 is new. Shared painting data now has 35 works, 17 Buddhist paintings and 8 murals. The two-layer comparison explains Nelson 50-64A/B. [Intake and research notes](cisheng-murals/README.md) record uncertain provenance, conflicting dates and the six reused/new photographs. Generated by `build_museum.py` through `build_cisheng.py`.

## Ancient West Asia / Nimrud, 2026-10-11

`ancient-west-asia/` opens with `nimrud-guardians/`: three Northwest Palace reliefs, six unchanged personal artwork/label photographs, a historical introduction and in-page comparison. Sources, display rotation and identity mapping are in `nimrud-guardians/data/works.json`; intake hashes and research limits are documented in the topic README. `build_museum.py` regenerates both pages and the homepage entrance; validate with `python3 scripts/check_nimrud.py`.

## Densatil, 2026-10-11

`densatil/` adds three groups: Carlos Palden Lhamo, Seattle Vajravarahi and the paired Cleveland architectural supports 2011.144. The central founder portrait in the cabinet photo is contextual only. Seven inputs are accounted for, six unmodified originals published. The new unit includes tower structure, graded original-location evidence and historical-photo links; see its README for attribution/date differences and source-access limits. It is generated by the main museum builder and linked from the Buddhist Art entrance and homepage. Its independent dataset does not alter the earlier sculpture ledger.

## South Asian art / Khajuraho, 2026-10-25

`khajuraho/` adds eight works from five museums, sixteen unchanged original photo/label images and one separately credited CC0 site photograph. Historical background and four representative temples precede three object groups. Place attribution, original architectural role and uncertain temple provenance remain separate; Chinese naming follows the reviewed glossary and user-requested 昌德拉 / 克久拉霍. `build_museum.py` regenerates the topic, `south-asian-art/` and homepage entrance. See [research and intake](khajuraho/README.md); run `python3 scripts/check_khajuraho.py`.

## South Asian art / Chola bronzes, 2026-11-23

`chola-bronzes/` adds 36 viewing groups (38 sculptures), 78 personal photographs and 12 confirmed viewing museums. Six chapters, nine deity/saint stories, six comparisons, historical guide and sticky chronological navigation share structured records. The Houston Rama loan, NMAA returned/borrowed Nataraja and private loans keep ownership separate from viewing. See [topic documentation](chola-bronzes/README.md) for intake corrections and research limits. Rebuilt by `build_museum.py`; verify with `check_chola_bronzes.py` and `check_chola_browser.py`. Images remain on the existing R2 image domain, outside Git.

## 新专题的编辑范本

作者以《水月观音》的实际陈列体验为标杆，《雪域庄严》将这一方向落实为个人精选：一张完整封面、简短缘起、集中并排的作品照片、图下简明资料与一条观看提示，深入内容进入既有单件档案。选件由审美决定，研究深度由兴趣决定，不为地域、年代、尊格完整性补齐作品。

新专题默认展示精选；藏品较多时另提供完整目录。作品只维护一个档案，以稳定ID和精选标记跨页引用。主页面不机械增加地图、时间线、分类或通史；母专题可继续承担完整收藏、历史与检索功能。只建立已有充足内容的小专题，不留空白占位。

不同形制与身份可以平等陈列，完整轮廓、原图比例与手机可读性优先。折叠时文字保持正向，不旋转标题或展签文字。已完成的其他旧专题保持原样，未来按具体需求逐步调整。

《雪域庄严》正式地址为 `/museum-notes/himalayan-art/bronzes/`，定位中世纪尼泊尔与西藏金铜造像个人精选。旧 `favorites/` 与 `bodhisattvas/` 已按用户要求删除，不再保留跳转；作品、诗歌、照片仍由同一份数据生成。

## Sitemap

`python3 scripts/build_sitemap.py` 从已发布的博物馆 HTML 与网站首页生成根目录 `sitemap.xml`，排除跳转页、noindex 页和 canonical 指向其他地址的重复页。不推测 lastmod。`robots.txt` 提供索引入口；`build_museum.py` 全站构建末尾自动更新，单独构建专题后也运行此命令。
