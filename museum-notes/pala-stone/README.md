# 帕拉造像

主图录共 30 条，包括 15 件佛教石雕、8 件印度教石雕、5 件青铜造像、一件门框残件和一件象牙供养构件。另有克利夫兰4世纪《毗湿奴乘迦楼罗》作为前史研究对照，保留单件页、原片、展签与历史时间线。首页以双列作品照片陈列，详细研究原地展开；保留24篇单件阅读页、神话参考、历史导览、七组并看及十二家观看博物馆的地图与筛选图录。

## 青铜造像

青铜区末尾另列大都会《施无畏印立佛》（69.222），作为前史对照，不计入五件帕拉青铜。展开内容复用早期佛教艺术专题的作品记录、局部、照片和书目，修改共用资料后需重建两个专题。

五件青铜的正文、图注、资料来源与照片编号在 `data/bronzes.json`。题名、馆藏号、尺寸和主图沿用共享记录。虚舟的侧面照和展签沿用 `../xuzhou/data/photos.json` 中 x04 的公开照片。地图、检索和历史导览都链接到本页的作品锚点，展开后可直接阅读资料和放大照片。

## 编辑与生成

以往的石雕图录和九条跨专题记录继续沿用原编号。新增五件青铜与两件构件在 `../himalayan-art/data/works.json` 中设定 `catalogue_home` 及 `pala_category`，由生成器加入图录、时间线、地图与检索。两件构件继续使用原档案地址。沃尔特斯《释迦牟尼与供养人》的新正照与座前细部保存在 `data/revisit.json`，沿用原图录的展签与研究。

- `data/catalogue.json`：作品身份、照片配对、专题分组和观看信息。九条 `canonical_ref` 在构建时读取 `../himalayan-art/data/works.json`，不另造藏品身份；保留原作品ID和双向入口。
- `data/media.json`：48张原片的文件名、SHA256、角色及响应式尺寸。照片文件名不作为参观日期。
- `data/readings.json` / `stories.json`：作品研究与故事。首页展开区和单件页共用同一个研究渲染函数，正文只维护一份。
- `data/display.json`：封面和陈列顺序。order 按佛教、印度教排列，首页与筛选图录保持一致。comparison_only 收录仅作研究对照的作品。先列大都会、金贝尔观音，再列四件触地印佛。新作品入录后须在此添加一次，构建会检查是否遗漏或重复。
- `data/chapters.json`：旧章节记录，仅用于保留原章节锚点兼容，不再输出长篇主题分章。
- `data/museums.json`：实际观看馆址；作品收藏机构另列。地图不代表古代制作地或出土地。
- `content/guide.md`：历史与观看；`content/journeys.md`：黑石的远行。
- `data/history-places.json` / `history-periods.json`：历史地点与年代背景，相关作品复用catalogue，现代河道复用本站Natural Earth数据。
- `data/comparisons.json` / `provenance-routes.json`：七组并看与四条有记录的收藏时间线。
- `data/details.json`：原片局部、裁切范围、原片校验和、实际像素尺寸。`scripts/prepare_pala_details.py` 可重新生成。
- `data/sources.json`：具体来源、查阅范围、核对日期。`[[来源ID]]` 生成短引用，原资料集中列在资料页。
- `data/atlas-index.json` 是生成文件，不直接编辑。
- `pala.css` 和 `pala.js` 仅影响本专题。沿用网站字体、底色、图片查看器；地图复用 Natural Earth 公有领域底图，键盘可操作，缺少脚本／底图时仍保留图录和馆址链接。

从仓库根目录运行：

```sh
python3 scripts/build_pala_stone.py
python3 scripts/check_pala_stone.py
python3 scripts/check_pala_browser.py http://127.0.0.1:8774
```

整站生成：`python3 scripts/build_museum.py`。本专题生成器在南亚入口生成器之后执行，保留主首页与南亚艺术的入口。共用作品的返回入口由 `build_himalayan.py` 读取本专题目录生成。

## 照片与发布

素材包与原片留在仓库外的 `museum/pala-black-stone-handoff/`；`scripts/prepare_pala_images.py` 从原片生成 WebP，不裁切、不补画、不改变颜色。48张原片和144张衍生图放在既有R2域名 `images.mertonmuseum.com/museum-notes/pala-stone/`，不把图片二进制再放进Git。

本批新照片补充了旧记录，而不是覆盖旧照片。要添加未来重访：将照片加入media并绑定已有ID，记录实际提供的观看日期；不要复制同件作品。新作品加入catalogue/readings，相应博物馆若为新馆再加入museums；数量、筛选项、地图数据由构建生成。

## 同页图录（2026-12-10）

首页作品锚点沿用作品ID，例如 `#w1510`，打开时自动展开对应资料；深层研究锚点加作品前缀，例如 `#w1510-provenance`。旧单件页及其章节锚点不变。允许同时展开多件，底部提供收起按钮；无脚本时仍可使用原生折叠阅读。首页地图显示所选馆的全部作品，点击回到同页相应条目；独立atlas保留筛选、排序与浏览器返回状态。

## 本轮核对

作者确认：3264、3266、3268、3270均在MFAH的Living with the Gods借展中拍摄；3276在纽约大都会，3298在新奥尔良。日期未提供，留空。两件同题八大事迹碑分别为Met 2009.541与SAMA借展L.2019.4.1。

檀香山展签清晰记有4315.1，题为童子文殊，未给具体产地和石种，列为相关作品。阿克兰野猪化身的馆藏号尚待核录。私人收藏不补写未公布的编号和原寺院。

## 第一轮本地精修（2026-11-23）

首轮审阅时保留本地；2026-11-23用户随后授权提交部署。封面采用3300全图，原24件/48张/12馆/9条共用身份不变。新增11处原片局部、22张WebP约2.5MB，已上传既有R2并逐张核对公开响应的SHA256。仓库仅保留裁切参数与公开URL；本地衍生图保存在 `museum/pala-stone-assets/images/details/`。原片未改写，裁切未补画或放大。

当前共31页。`REVIEW_2026-11-23.md` 记录内容范围、证据缺口与验收。截图保存在 `/tmp/pala-refine/final/`，四封面候选比较在 `/tmp/pala-refine/covers-1440.jpg` 和 `covers-390.jpg`。

### w1510：1922年出版照片与收藏史

`himalayan-art/data/works.json`继续维护作品身份、尺寸与原波士顿编号；本站`readings.json`维护长文，`provenance-routes.json`共用收藏时间线。1935年立像35.40的编号据Pal图5，官方单件记录尚待查得。

`research-images.json`单列1922年馆刊第49页图8，来自JSTOR Early Journal Content / Internet Archive的原刊扫描（美国公有领域），不计入48张现场摄影。它与现场3278号并看；冠部、身体局部仍来自3278原片，未补画。外部历史影像及衍生图上传R2，原刊、提取记录和上传校验保存在本机`museum/w1510-research-assets`，不向Git加入整本PDF或拍卖图录图片。来源的实际查阅范围见`sources.json`。

### 大型观音研究模块

`data/research-modules.json`保存两件亲见核心与五件馆外研究对照的尺寸、来源及短文；w1510与compare/lokanatha通过`research_module`引用同一记录。对照不会写入catalogue、atlas-index、亲见地图或数量。比例条使用整件著录高度，固定300厘米上限，不模拟主尊人体身高。Huntington本次查阅范围为图目137、138、140和正文115—116、119页；NMMA refId 227714请求超时，未列为已读依据。
