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

## 留待下一次研究

1. 房玄龄莲座：完整、可核对的铭文录文和各面图像的精确辨识；现用馆方内容摘要。
2. 佛光寺像：745与752的原始题记依据，馆藏登记号。现场“NO.5018”为语音导览编号，没有当作馆藏号。
3. 吉美MA 6346：两僧姓名的汉字、尺寸记录的差异、1978年图录和1989年拍卖原档。入藏采用展签1998年。
4. 波特兰40.31：库存卡81483与作品的直接对应未落实，故不刊该卡成交价格。
5. 赛努奇MC 8763：现场北齐断代与官网保留的辽代仿古说；MC 9942：现场北齐与1998年隋代图版说明。保留差异，未自行定论。
6. 弗里尔北周碑背面：后续寻找研究拓片；照片仅支持较浅的线刻轮廓，不据淡线猜读完整图像。

## 检查

```sh
python3 scripts/build_museum.py
python3 scripts/check_white_marble.py
python3 scripts/check_water_moon.py
python3 scripts/check_white_marble_browser.py http://127.0.0.1:8765
```

浏览器检查1440、820、390px：18件全部展开、52张图片加载、正反面与旋正展签灯箱、独立展开、键盘、来源及作品锚点、浏览器返回、无JS基本阅读、横向溢出。截图存于 `/tmp/white-marble-review/`，不提交到网站。
