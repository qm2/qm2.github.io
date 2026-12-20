# 伊斯兰艺术

本页按亲见作品或成组记录编目。首批来自休斯顿美术馆。收藏来源、门类和搜索词可以组合使用。贾扎里专题沿用原有网址，弗利尔两页只在该专题中展示。

## 续编

- 编辑 data/works.json。每件作品沿用稳定的 id，供 #work-… 锚点和 related 交叉引用。sources 记录收藏来源，categories 记录主门类。按展签区分收藏与展出地点。U 用于其他展品。公开图录只刊作品资料，个人工作记录另存。
- 作品照按顺序放入 photos。第一张用于图录，后续为其他角度或局部。labels 单列展签。照片文件位于 images.mertonmuseum.com/museum-notes/islamic-art/images/，文件名取 WebP 内容 SHA-256 的前 22 位。thumb 可与 file 相同，width 与 height 对应缩略图尺寸。原片、凭证和上传缓存留在仓库外。
- featured 为真的作品集中排在最前。同组内按数据文件顺序展示。新加入其他博物馆作品时，补充观看地点并同步更新本页的休斯顿范围说明及导言。
- 在仓库根目录运行 python3 scripts/build_islamic_art.py 重建图录和首页入口。scripts/build_jazari.py 和 scripts/build_museum.py 也会调用它。布局、样式、交互分别在 template.html、catalogue.css、catalogue.js 中维护。
- 发布前检查作品锚点与展签、放大和前后切换、手机排版、无脚本浏览，以及 ?view=all&source=S&category=6&text=LNS%2017%20MS 的单条结果。确认新图片已通过 R2 公网校验。
