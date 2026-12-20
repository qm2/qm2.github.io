# 伊斯兰艺术

本页按亲见作品或成组记录编目。首批来自休斯顿美术馆。收藏来源、门类和搜索词可以组合使用。贾扎里专题沿用原有网址，弗利尔两页只在该专题中展示。

## 续编

- 编辑 data/works.json。每件作品沿用稳定的 id，供 #work-… 锚点和 related 交叉引用。sources 记录收藏来源，categories 记录主门类。按展签区分收藏与展出地点。U 用于其他展品。公开图录只刊作品资料，个人工作记录另存。
- 作品照按顺序放入 photos。第一张用于图录，后续为其他角度或局部。labels 单列展签。照片文件位于 images.mertonmuseum.com/museum-notes/islamic-art/images/，文件名取 WebP 内容 SHA-256 的前 22 位。thumb 可与 file 相同，width 与 height 对应缩略图尺寸。原片、凭证和上传缓存留在仓库外。
- featured 为真的作品集中排在最前。首页「六类合看」按这些作品在数据文件中的顺序陈列。顶层 selections 按门类键保存各类精选的有序 ID，合看作品必须也在对应的分类精选中。生成器检查跨类、重复和缺失。相邻作品按对照关系配对，数量随图录调整。新加入其他博物馆作品时，补充观看地点并同步更新本页的休斯顿范围说明及导言。
- 在仓库根目录运行 python3 scripts/build_islamic_art.py 重建图录和首页入口。scripts/build_jazari.py 和 scripts/build_museum.py 也会调用它。布局、样式、交互分别在 template.html、catalogue.css、catalogue.js 中维护。
- 发布前检查作品锚点与展签、放大和前后切换、手机排版、无脚本浏览，以及 ?view=all&source=S&category=6&text=LNS%2017%20MS 的单条结果。确认新图片已通过 R2 公网校验。

?pick=books、ceramics、metalwork、textiles、jewelry、science 切换分类精选。与 ?view=all&category=3 等全量筛选分开。按类别查看全部后，返回个人精选仍回到该类。所有视图共用同一条作品记录和 #work-… 链接。

## 作品细读

- note 由形制或画面细节切入。可选的 reading 为若干组 [小标题, 段落]，在同一作品内展开。讲述史诗时区分原著、抄本与本页所画的时刻，保留传称和归属的限定语。
- references 按顺序引用顶层 bibliography 的键，值为 [链接文字, HTTPS 地址]。同卷异页写明叶码和收藏机构，外部比较不增加图录计数。aliases 收录异译、原文或旧题供检索。
- 作品题名采用《列王纪》，兼查《王书》。lustreware 采用虹彩陶，mīnāʾī 采用米纳伊陶，stonepaste 采用石英陶胎。按原件区分虹彩、釉上彩和描金。
- 重选时通览全部记录，兼看史料、稀有性、工艺与照片中的看点。精选相邻两件在桌面同排，移动端顺次显示。保留落选作品的 id 和图像。
