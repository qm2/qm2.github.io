# 追寻梵高：十年的光与色彩

第一版来源：`/home/qingxi/museum/van-gogh-catalogue-v1.1.zip`。完成本地预览与检查后，用户于2026年12月8日授权提交、推送及部署。

## 页面与维护

- `index.html`：个人照片开篇、六时期导航（早期只有背景）、五段作品阅读、四幅花卉并看、八组题材入口。
- `catalogue/index.html`：84条稳定作品记录，`#vg-NNN` 为作品入口；搜索及 `period`、`collection`、`viewing`、`topic` 参数可分享并支持返回。
- `places/index.html`：独立观看地点索引。明确记录与据照片序列整理的地点分开标示，不将收藏馆数量称为参观馆数量。
- `data/works.json`：作品身份、收藏、版本及来源。原包字段保留；新核对的字段有 `verification` 或 `label_review`。
- `data/visits.json`：观看记录；重访时沿用 work_id，追加 visit，不重复建立作品。日期缺失为 null。
- `data/media.json`：164张原始现场照片与3张CMA CC0补充图。保留原始文件名、SHA-256、尺寸、各衍生图的真实宽度。
- `data/photo-manifest.json`：每张原始照片的归属；p046 是 vg-044 与 vg-045 共用的同一展签，不计为两张。
- `data/editorial.json`：时期、题材组合与精选短评；画面观察和馆方研究通过相邻来源链接区分。

作品图与展签全部保留在图片域名，仓库不存放原始JPG。原包与完整备份在 `/home/qingxi/museum/van-gogh-catalogue-v1.1/`；上传资产在 `/home/qingxi/museum/van-gogh-assets/`。没有改动原片，也没有生成式修图。缩图只做EXIF方向校正和等比缩小。

## 补充图与使用条件

CMA 1958.32、1947.209、1958.31 三件的照片原包只提供局部；馆方开放完整图并排展示，明确标注Cleveland Museum of Art、CC0和对象页。官方API的 `share_license_status` 均为CC0，下载地址和许可链接记入media。vg-142 的绘画本身是原作残片，不按“缺全图”处理。

## 增补与检查

1. 新作品追加唯一ID；同名作品用馆藏号、画面版本和展签辨认，不合并。
2. 将新照片加入manifest及media，再将新观看关系加入visits。不要用文件导出日期填写参观日期。
3. 对现有作品增补研究时填写相邻来源；机构首页不能冒充单件作品档案。
4. 首页题材入口由editorial维护，完整图录及地点数量自动由数据生成。新增多次观看后，筛选实现需扩展为作品对应多个visits，而不是替换旧观看记录。
5. 重新生成与检查：

```sh
python3 scripts/build_van_gogh.py
python3 scripts/build_museum.py
python3 scripts/check_van_gogh.py
python3 -m http.server 8774 --bind 127.0.0.1
# 另一个终端：
python3 scripts/check_van_gogh.py http://127.0.0.1:8774
```

预览：`http://localhost:8774/museum-notes/van-gogh/`。远程IDE需转发8774端口。截图和图片上传验证记录在仓库外的 `/home/qingxi/museum/van-gogh-review/` 与 `van-gogh-assets/upload-report.json`。
