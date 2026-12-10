# 白石佛光：数据、研究与维护

首版：2026-12-09。公开路径 `/museum-notes/white-marble/`。

## 页面与数据

- 用户最后确认的设计优先于素材包：18个条目同页陈列，前8件重点研究，不建独立作品页。首版采用包内顺序；依后续反馈，西雅图43.99移至第三位，其余相对顺序不变。
- `museum-notes/white-marble/data/catalog.json` 保存正文、编目、稳定slug、关联作品和段落出处。`sources.status` 区分阅读正文、章节摘录、书目和背景入口。
- `data/photos.json` 对应52张现场照片。52张不是52件作品；成对菩萨为一个成组条目，北齐佛与唐代莲座在同一条目中分别注明年代及编号。
- 原始素材来自 `white-marble-codex-v1.zip`。照片存于 `https://images.mertonmuseum.com/museum-notes/white-marble/`。原片52份，显示衍生图162份；全部214份均已通过公开URL读取与SHA-256核验。
- `scripts/prepare_white_marble_photos.py` 从原包生成衍生图，复制原片时不改变文件内容。六张侧放展签只旋转显示副本。重新生成保留已编辑图注。
- 已有作品的 `existing_record` 连接《造像与发愿》原有作品档案；专题片段不是另建权威藏品身份。
- `scripts/build_white_marble.py` 生成首页及两个入口；`build_museum.py` 在sitemap前调用。导航插入有标记，可重复运行。
- 共享图片查看器仅增加可选 `data-full`：查看旋正展签时用显示副本，打开原始照片的链接仍指向未改动原片。未设置此属性的旧专题行为不变。

## 主要研究依据及实际阅读范围

- 克利夫兰、弗里尔、西雅图与纳尔逊馆方单件记录：核对尺寸、材料、年代、来源和出版记录。克利夫兰另读取开放API。
- Katherine R. Tsiang, “Resolve to Become a Buddha (Chengfo): Changing Aspirations and Imagery in Sixth Century Chinese Buddhism” (2008)：阅读相关正文，重点129页图4、156页及注53；只节引已发表释文中的“俱時成佛”，不从石刻照片自行识读。
- Derek Gillman, “General Munthe’s Chinese Buddhist Sculpture: An Embarrassment of Riches?”, The Buddhist Forum IV (1996)：下载全文，重点107—109页及注53—56。佛光寺坐佛与1950年塔址出土的其他造像分开；不把出土日期移用于坐佛。
- 梁思成《记五台山佛光寺的建筑》：阅读公开转载的相关段落，其调查与题记记录作752年。五台山旅游官网另作745年，尚未统一。
- Yiyou Wang, *The Loouvre from China* (2007)：下载论文，阅读108页、211—212页及257页图31，实际查看1940年三尊白石像的历史照片。正中像与波特兰40.31的冠饰、结饰和断口相合。图31只链接研究原文，不复制为网站图像。
- Hao Liu (2017), *The purpose, operation and impacts of the art investment of the British Rail Pension Fund’s collection*：读取194页等可访问章节摘录；未取得可完整阅读的PDF。用于吉美碑的基金收藏、1989年拍卖与巡展线索。
- Béguin、Maucuer、Gournay，〈Activités du musée Cernuschi〉，*Arts Asiatiques* 53 (1998)，85—95页：查阅86页图4、5的头像记录及隋代旧断代。
- 李静杰、田军《定州系白石佛像研究》（1999）：下载正文，作为曲阳、定州白石雕刻的进一步阅读，不据风格给每件作品指定出土地。
- Sizer (1925)、何惠鉴 (1966)、Wilson与Wardwell (1994)、Howard的法界佛研究：书目与作品对应来自馆方，未将未取得全文的文献写成已通读研究。

## 2026-12-09 文字精修与资料补充

- 保留个人初见与西雅图重访记忆、18件顺序、52张原片及展开结构。压缩反复描述光线、衣纹、沉静的段落，优先保留具体图像、拼装工艺、纪年、展览与购藏信息；资料有限的作品允许写短，不用审美套语补齐篇幅。
- 弗里尔F1911.411：重看3997号现场展签，地域明确为河北曲阳。馆方单件记录说明座下莲池化生童子，并列1911年Ta Ge Shang经手、1920年捐赠。与F1911.412的同年经手关系只作近代收藏联系。
- 吉美MA 6346：直接读取法国文化部POP / Joconde原始记录50060002448，尺寸136 × 80 × 32厘米；与华盛顿大学Silk Road所引Jarrige等（2001）第98页的155 × 80 × 30厘米并列，未猜测测量差别原因。新来源：<https://pop.culture.gouv.fr/notice/joconde/50060002448>。同时使用其1978—1984年V&A、1985—1988年达拉斯的借展记录。
- 吉美图像与供养人资料另有差异：现场展签正反面均联系弥勒，供养人写Fayin、Fayao；Joconde正面释迦、背面弥勒，姓名写Faqi、Fayin。正文与短注分别交代，不自行恢复汉字。
- Howard专著链接改为CiNii Books书目BA01187636：Leiden，E. J. Brill，1986，Studies in South Asian Culture 13。图版29、30的作品对应仍据弗里尔书目，没有把书目核实写成阅读全文。<https://ci.nii.ac.jp/ncid/BA01187636>
- 纳尔逊59-15馆方记录新增1958年名古屋展览（4月17日—5月5日，第442号）与1959年购自Alice Spalding Bowen的衔接；赛努奇MC 9942的1997年Schulmann夫妇捐赠据3991号现场展签。
- 通用编目说明只在页末出现一次。公开短注保留实际断代、尺寸、身份差异；待查库存卡、导览号与原书等后台工作项继续留在本文档。

## 留待下一次研究

1. 房玄龄莲座：已对照用户提供的何惠鉴PDF第46页（PDF第42页）条目o核对完整铭文及“主祀”。1915年欧洲购藏两件石雕的档案与本组编号仍待对应。
2. 佛光寺像：745与752的原始题记依据，馆藏登记号。现场“NO.5018”为语音导览编号，没有当作馆藏号。
3. 吉美MA 6346：两僧姓名的拼写差异及汉字、两组尺寸的测量范围、1978年图录和1989年拍卖原档。入藏采用展签1998年。Joconde另列1997年11月4日拍卖书目，第1361号，仅保留为后续查阅线索。
4. 波特兰40.31：库存卡81483与作品的直接对应未落实，故不刊该卡成交价格。
5. 赛努奇MC 8763：现场北齐断代与官网保留的辽代仿古说；MC 9942：现场北齐与1998年隋代图版说明。保留差异，未自行定论。
6. 弗里尔北周碑背面：后续寻找研究拓片；照片仅支持较浅的线刻轮廓，不据淡线猜读完整图像。
7. 赛努奇MC 8763捐赠年份：现场展签1956年，其他记录曾见1955年，后续查入藏档案；公开正文明确按展签列1956年。

## 检查

```sh
python3 scripts/build_museum.py
python3 scripts/check_white_marble.py
python3 scripts/check_water_moon.py
python3 scripts/check_white_marble_browser.py http://127.0.0.1:8765
```

浏览器检查1440、820、390px：18件全部展开、52张图片加载、正反面与旋正展签灯箱、独立展开、键盘、来源及作品锚点、浏览器返回、无JS基本阅读、横向溢出。截图存于 `/tmp/white-marble-review/`，不提交到网站。

## 房玄龄莲座深读更新（2026-12-09）

仅修改 `cleveland-fang` 的研究正文、参考资料和七张图注；其余17条记录、18件顺序、52份原照片及所有衍生图路径不变。新增段落锚点 `#cleveland-fang-inscription` 由已有脚本自动展开父条目。生成器支持可选长铭文、简洁年表及带页码的短引注，不改变其他条目的渲染。

实际研究范围：

- 何惠鉴1968—1969论文：JSTOR在线访问失败后，在 `/home/qingxi/museum/Ho-NotesChineseSculpture-1968.pdf` 找到用户提供的原文。重点阅读8—18页、36页注9—13；实际打开46页（PDF第42页）手写附录核对条目o，“主祀”与所给抄录相符，其余正文用字相符，标点略作整理。`sources.status=read_excerpt`。未公开复制论文图版，也未据石刻照片自行释文。
- Christa Adams 2015：取得OhioLINK完整论文，重点阅读印刷页6、18、190—191、264—267；捐赠数额、首笔支票、机构决策及欧洲购藏记载可直接核对。未把报告中的两件石雕强认成本组。
- 1916开馆展图录：读172页第33号佛像、183页第117号莲座，确认二者分别登记，莲座当时作629年。
- 1921 *Selections from Oriental Objects of Art Collected by Worcester Reed Warner, Most of Which Have Been Presented to the Cleveland Museum of Art*：实际查看114页说明，栏题唐代、正文十世纪；115页为相邻图版。书名依原书，非简写的Catalogue。
- 1928 *Handbook of the Museum*：直接查看63页历史照片，确认本件在Garden Court；原印刷文字列唐代、莲座627年，已说明并非原配但认为同时期。扫描本后加手写“北齐”与印刷原文分开，未将手写批注当作1928年的断代。由此修正“何惠鉴首次发现非原配”的潜在误读。
- 喜龙仁1925、Ashton1924、Sizer1925、Ho1966保留具体页码/图版及稳定入口；没有声称已读全文。Ashton书名核为 *An Introduction to the Study of Chinese Sculpture*。
- 《旧唐书》卷3、4、66与国博《大唐西域记》说明用于647年前后的历史年表。人物生平依凯斯西储大学与哈佛图书馆；敦煌背景只采用基金会讲座简介，不声称观看整场讲座。

下载论文与早期图录仅作本地研究，另存于 `/home/qingxi/museum/white-marble-research/`，不加入网站仓库。网站仍只展示Merton现场照片。

验证：全站构建完成，sitemap仍为993个页面；白石与水月现有检查通过。浏览器在1440、820、390px验证全部18件、52张图片的读取与折叠；另逐张打开本件8张作品照片和1张展签，检查原片URL、铭文深链接、来源跳转与无横向溢出。相关截图存于 `/tmp/white-marble-fang-review/`。18个外部参考入口返回HTTP 200。
