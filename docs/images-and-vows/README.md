# 造像与发愿 · 我所见的中国佛教铭文造像

## 维护图录

首页副标题、题句、个人引言和“阅读与札记”标题保存在 `data/editorial.json`。单件的个人文字可写在 `data/inscriptions.json` 对应作品的 `viewing_note` 字段，使用纯文本，可换行。只有展开作品后才会显示“观看札记”，留空或省略时整段隐藏。馆方记录和题记依据仍写在 `evidence`。

在 `museum-notes/images-and-vows/data/` 编辑资料。首页和 atlas 由同一次筛选生成，构建入口为 `python3 scripts/build_images_and_vows.py`。全站构建为 `python3 scripts/build_museum.py`。下方的初次入库记录及 `atlas-review.md` 记录当时的范围，当前正式名单以 `inscriptions.json` 为准。

- 有长文的作品继续维护在 `works.json`、`atlas-core-metadata.json` 和 `sources.json`。只有基础资料的作品使用 `atlas-extras.json`。同一 ID 只登记一次。日后写成长文时，沿用 ID、照片编号与旧锚点。
- 图片及展签复用 `atlas-photos.json` 的原片与尺寸，观看馆使用 `atlas-museums.json` 的 ID。私人收藏借展可用 `credit_line` 缩写图注。独立文章已有的照片与铭文校记仍在原档案。
- 更换长文作品的选片时，将不再陈列的照片或展签编号从 `photos` 或 `labels` 移入同条记录的 `archived_photos`。原片和入库记录保留，展示与计数只使用当前选片。
- 在 `inscriptions.json` 的 `records` 以 ID 关联题记。每项的 `evidence` 记明题记线索或暂缓原因，证据见同件馆录、现场展签、长文出处或补充的 `references`。馆录断代、供养人画像、石刻线描、标题中的“供养”都不能单独证明存在发愿文字。
- `text` 有录文，`recorded` 有题记依据而待补全文，`later` 以后刻追记为凭。三类进入正式图录。`pending` 待查，`absent` 仅在确有无铭依据时使用。两者仍可由旧的 `atlas/#work-ID` 查对，没有地图点、时间线卡或统计份额。
- `groups` 的顺序控制首页，按 `period` 归组。组内按 `order` 从小到大，默认相隔十位，插入或重排无需改日期。`year_start`、`year_end`、`date_kind` 控制时间线。重刻、再奉献和重修日期另写在 `evidence`，不要延长制作年代区间。年号、供养人、发愿对象分别用 `era`、`donors`、`intent`，关联阅读用 `topics`。
- `hero` 是合起时的全貌，`focus` 指向展开时首先看到的照片。`passage` 从 1 开始，选择长文已有的原文和今译。短铭直接显示全文。暂无独立文章时也可在本条使用同样的 `full_text`、`full_source_id`、`translation` 字段。不要从照片猜读缺字。
- 运行 `scripts/check_images_and_vows.py`、`scripts/check_images_and_vows_atlas.py` 及对应的两个 `_browser.py`。原始入库清单及校验值只用于核对历史批次。

## 个案备忘

- [四川博物院照片清单](sichuan-museum.csv) 保留增补包的作品 ID、文件名、拍摄编号、视角与 SHA-256。茂县碑四块合为一件。万佛寺第 4 号立佛为拍摄者核定的 4128。4077、4080、4083、4088 为展厅背面拓片（`rubbing`）。4115 为附题记拓片的展签。四川博物院用 `sichuan`，成都博物馆仍用 `chengdu`。
- `recorded` 可附 `excerpt`，记录节文或残题，提供 `label`、`text` 和对应的 `source_id` 或展签 `photo`。不计为全文。给 `topics` 中指向同页作品的锚点加 `"compare": true`，可直接打开两件作品的并看视图。
- 研究出处见各条 `source_ids`。2013 年《四川出土南朝佛教造像》的相关页码为转引（529 年像 20–21 页、567 年像 74–76 页、康胜 77–81 页、525 年像 82–85 页、上官法光 86–90 页、法爱 91–94 页）。《茂汶南齐永明造像碑质疑》及未配对的 537 年侯朗立佛另待查阅。

- [成都及奥伯林补图清单](chengdu-oberlin.csv) 对应 `images-and-vows-chengdu-oberlin-update.zip`。奥伯林原片没有序号，内部图片编号取馆号数字 194639 加包内两位顺序号。4055—4057 随宽巷子佛头旧档案仅作本地保存。其余原片与 WebP 共用 `atlas-photos.json` 的图片域名地址。给独立研究页补图时，在 `works.json` 的 `photos` 或 `labels` 中引用同一编号即可。
- 成都两件短铭的 `full_source_id` 指向故宫单件页，`full_note` 保留与展签的差异。`atlas-extras.json` 的 `source_ids` 复用 `sources.json`。奥伯林 1946.39 的题名依据是展签，时间线区间 550—577 只标示北齐的范围。

- [东京 TC-646](https://emuseum.nich.go.jp/detail?content_base_id=100863&content_part_id=0&content_pict_id=0&langId=ja&webView=) 的发愿者题名与未填写的愿文界格并存。吉美 MA 6346 现场展签 1809 和 [Joconde 档案](https://pop.culture.gouv.fr/notice/joconde/50060002448) 的人名有出入，待核拓本。
- [宾大 C404](https://collections.penn.museum/collections/object/125145) 将 551 年记作后刻追述的初次奉献。1891、1892 仅属本碑。[弗利尔 F1913.27](https://asia-archive.si.edu/object/F1913.27/) 有 565 年题记及 1516 年再奉献，后者自右数第十一行起。
- [弗利尔宇宙佛相关拓片](https://asia.si.edu/explore-art-culture/collections/search/edanmdm%3Afsg_F1980.86.2a-b/) 的元数据仍需与原像核对。克利夫兰 1993.108 留在《石上的佛国》和《成都与北方》中供比较。圣安东尼奥和新奥尔良目前主要依据现场展签，未找到足以确认铭文的对应公开馆录。

---

# Intake and editorial audit — 2026-11-06

Source: `/home/qingxi/museum/南北朝石像.zip`, extracted safely to the directory of the same name. All 111 original JPG files match `intake-manifest.csv` SHA-256 values. Source filenames remain unchanged. Six contact sheets were visually inspected for object/view matching, not for reading carved inscriptions.

## Published selection

15 works / 59 original photos, including 18 label photographs; repeated views belong to one object. 12 core readings and 3 visual readings follow the handoff. The 526 Faxing statue is the existing Xuzhou x24, with a second editorial reading and reciprocal links rather than a second collection identity. Penn C429 is not any of the existing Xiangtangshan C113/C150/C151 records.

The source package and all unselected originals are retained locally. No contact sheets or book pages are published. Original photographic colour/crop are unchanged. Only WebP derivatives and two label display rotations are generated.

## Candidate corrections / exclusions

- 1848/1849 and 1880/1881/1882 show the same openwork two-Buddha sculpture. 1878/1879 show a different rectangular stele: keep separate despite the package's shared candidate group.
- 1823/1824 and 1825/1826/1827 need separate identity review before publication; do not assume all are the same pagoda.
- 1801/1802 TC-646, 1803/1804 (label 552), 1805/1806, 1807, 1808/1809, 1810–1812 need exact museum/accession matching.
- 1843/1844 label 2014.39: identity needs verification; not the accidental-image exclusion of an earlier user batch without separately checking the new supplied object photo.
- 1845–1847 and 1850/1851/1883/1884 require association review; interpretive panels are not independent objects.
- 1852–1854, 1885/1886, Penn1893/1894 (label 536), 1895–1898 remain unpublished candidates.
- 1778/1779: useful undated Chengdu comparison, not one of the four dated objects. 1784 isolated head, 1813 non-object context, 1828/1829 Tang pillar and 1899/1900 later object excluded from this first edition.

## Research priorities

1. Cleveland 1959.130: Ho 1960 article, original publication/photograph and the possible 僧欣/499 transcription. Museum dates 500; no name/date change until identity and calendar issues are checked.
2. 494: compare early rubbing and printed 金申 entry with user transcription and online reprint; avoid deciding variants by photographs. Museum limestone versus printed sandstone remains unresolved.
3. 526: read 2026 Cat.20 and the merit essay directly before adding any account of a second surviving sculpture. Determine date-text anomaly only with proper textual evidence. No inference about the 2017 buyer.
4. 528: consult the underlying rubbing edition and 2011 research report for difficult characters and the 743 addition. Public full transcription is included with its textual problems intact.
5. 533–543: compare published rubbings, source-specific donor names and reworking discussion. No invented equation between Helian Ziyue and Li Daozan.
6. Chengdu511/545: consult 2013 excavation catalogue for 王州子/王叔子 and damaged final characters; only official online transcriptions directly consulted so far.
7. Nelson569: locate published complete Chinese donor inscription; official summary alone does not establish the precise term 邑义.
8. Penn575: Fernald1931 and Echoes of the Past2010 Cat.33 are further reading, not directly read primary evidence. Original site remains probable, not excavated fact.
9. Wider context: Kate Lingley's MAVCOR object narrative was read; its 529 example is a different object. Lingley2024 and M.F.Wong2023 listed in the package remain further reading and are not used as already-read evidence.

Detailed source verification follows in the two research notes. Their wording is internal research, not public-page copy. Later user instruction explicitly authorizes publication of the completed first edition, overriding the ZIP's initial local-only delivery preference.

## 第二轮纠错

首版59张关联中的1891、1892为宾大551年C404及展签，误归575年C429。现已解除关联，原文件保留；15件作品实际使用57张（含17张展签）。详见 `round2-met-research.md` 与 `round2-review.md`。本轮用户明确禁止提交、推送与部署。
