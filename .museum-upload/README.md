# Museum Notes 图片上传

仅在 [museum-r2 分支](https://github.com/qm2/qm2.github.io/tree/museum-r2/.museum-upload) 使用。不要合并到 main，也不要改动 Pages 发布来源。此分支的站点文件是创建时的快照，网站编辑请始终从最新 main 另开分支。

## 初始设置

在 GitHub 仓库的 Settings → Environments → museum-r2 中，限定仅允许 museum-r2 分支部署。将 R2_ACCOUNT_ID、R2_BUCKET、R2_ACCESS_KEY_ID 和 R2_SECRET_ACCESS_KEY 设为环境密钥。Cloudflare 的 R2 专用凭证只授权绑定 images.mertonmuseum.com 的图片桶，使用 Object Read & Write。不要将凭证写进提交、日志或聊天。撤销时在 Cloudflare 停用这组专用凭证。

## 从对话发布

1. 仅处理作者同意公开的图片。确认肖像、位置和 EXIF 适合公开。公开仓库中独立的 Git blob 也可能被取得或长期保留，不能用作私有暂存区。不提交整图、原始清单、本机路径或任何凭证。
2. 在最新 main 的专题数据上工作，按对应 prepare 脚本生成网页图和本地 upload-manifest.json。将本目录的 prepare.py 与 publish.py 下载到同一目录，在本地执行 `python3 prepare.py /path/to/upload-manifest.json > /tmp/public-batch.json`。清单 source 使用绝对路径或相对于清单的路径，文件须在清单目录下。默认过滤 originals 子目录，仅当作者允许公开原片且核对过元数据才用 --include-originals。检查输出条目与待发布网页引用一致，已有的原片链接不能指向尚未上传的对象。
3. 逐张按 sha256 对应原清单中的 source，用 GitHub Git Blobs API 的 create_blob 上传二进制内容的 Base64 编码至 qm2/qm2.github.io。校验返回的 SHA 与本地 blob 字段一致。**不要将图片加入 tree 或 commit**。独立对象由 GitHub 管理，不能保证清理时间，也不能保证它会一直可读。应立即使用并保留作者自己的原片备份。
4. 读取 museum-r2 当前 .museum-upload/batch.json 的 SHA，以它为前提更新这一个文件。每次使用唯一 batch_id。验证模式 verify 只检查内容与安装环境。确认发布时使用 publish。只有 qm2 推送此分支的清单才会运行。一个批次最多 200 张，每张不超过 20 MiB，合计不超过 300 MiB。较大批次请按文件大小拆分，逐批检查结果。仅支持 museum-notes/<专题>/images、details、originals 下符合校验规则的 WebP、JPEG、PNG，以及印度织物等专题直接存放在专题根目录的 WebP。
5. 按提交 SHA 查询 push 工作流及各步骤，确认 R2 写入与域名校验步骤成功且没有被跳过。逐项验证公开 URL 后，再按用户要求更新主站。上传使用条件写入，已有内容不同则停止，选择新的文件名。批次失败可能已写入一部分，重试会校验已有文件。若对象不存在或已回收，从本地再次创建 blob 并更新批次编号。
6. 不开放删除或覆盖操作。若需紧急停用，可撤销专用凭证。不要把这个分支当作图片备份。

公开域名为 https://images.mertonmuseum.com/ 。测试对象仅为 1 像素 WebP，路径 museum-notes/r2-check/images/c90cff659645.webp。
