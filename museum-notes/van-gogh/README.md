# 追寻梵高

第一版来源：`/home/qingxi/museum/van-gogh-catalogue-v1.1.zip`。完成本地预览与检查后，用户于2026年12月8日授权提交、推送及部署。

## 页面与维护

- `index.html`：默认显示 editorial.selection 的现场照片。按创作时期与题材在原位换画，作品资料和展签在画名下展开。保留 #years、#period-1 至 #period-6、#flowers、#readings 与 #reading-*。某一时期的 works 数组只控制排在前面的画，其余作品自动从图录补入。第一时期没有实物时仅展示背景。
- `catalogue/index.html`：84条稳定作品记录，`#vg-NNN` 为作品入口；搜索及 `period`、`collection`、`viewing`、`topic` 参数可分享并支持返回。
- `places/index.html`：独立观看地点索引。明确记录与据照片序列整理的地点分开标示，不将收藏馆数量称为参观馆数量。
- `data/works.json`：作品身份、收藏、版本及来源。原包字段保留；新核对的字段有 `verification` 或 `label_review`。
- `data/visits.json`：观看记录；重访时沿用 work_id，追加 visit，不重复建立作品。日期缺失为 null。
- `data/media.json`：164张原始现场照片与3张CMA CC0补充图。保留原始文件名、SHA-256、尺寸、各衍生图的真实宽度。
- `data/photo-manifest.json`：每张原始照片的归属；p046 是 vg-044 与 vg-045 共用的同一展签，不计为两张。
- `data/editorial.json`：时期、题材组合与精选短评；画面观察和馆方研究通过相邻来源链接区分。

作品图与展签全部保留在图片域名，仓库不存放原始JPG。原包与完整备份在 `/home/qingxi/museum/van-gogh-catalogue-v1.1/`；上传资产在 `/home/qingxi/museum/van-gogh-assets/`。没有改动原片，也没有生成式修图。缩图只做EXIF方向校正和等比缩小。

## 补充图与使用条件

CMA 1958.32、1947.209、1958.31 三件的照片原包只提供局部；个人局部作为主图，馆方完整图在资料中展示，明确标注Cleveland Museum of Art、CC0和对象页。官方API的 `share_license_status` 均为CC0，下载地址和许可链接记入media。vg-142 的绘画本身是原作残片，不按“缺全图”处理。

## 增补与检查

1. 新作品追加唯一ID；同名作品用馆藏号、画面版本和展签辨认，不合并。
2. 将新照片加入manifest及media，再将新观看关系加入visits。不要用文件导出日期填写参观日期。
3. 对现有作品增补研究时填写相邻来源；机构首页不能冒充单件作品档案。
4. 首页精选和题材由 editorial.json 维护，完整图录、时期及地点数量从数据生成。观看地点支持同一作品的多条记录，同一地点按作品去重。docs/van-gogh/visit-candidates.json 只供核对，未计入图录。
5. 重新生成与检查：

```sh
python3 scripts/build_van_gogh.py
python3 scripts/build_european.py
# 新增作品改变首页总数时再运行 scripts/build_museum.py
python3 scripts/check_van_gogh.py
python3 -m http.server 8774 --bind 127.0.0.1
# 另一个终端：
python3 scripts/check_van_gogh.py http://127.0.0.1:8774
```

预览：`http://localhost:8774/museum-notes/van-gogh/`。远程IDE需转发8774端口。截图和图片上传验证记录在仓库外的 `/home/qingxi/museum/van-gogh-review/` 与 `van-gogh-assets/upload-report.json`。
