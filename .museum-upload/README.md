# Museum Notes 图片上传

仅在 [museum-r2 分支](https://github.com/qm2/qm2.github.io/tree/museum-r2/.museum-upload) 使用。不要合并到 main，也不要改动 Pages 发布来源。此分支的站点文件是创建时的快照，网站编辑请始终从最新 main 另开分支。

## 初始设置

在 GitHub 仓库的 Settings → Environments → museum-r2 中，限定仅允许 museum-r2 分支部署。将 R2_ACCOUNT_ID、R2_BUCKET、R2_ACCESS_KEY_ID 和 R2_SECRET_ACCESS_KEY 设为环境密钥。Cloudflare 的 R2 专用凭证只授权绑定 images.mertonmuseum.com 的图片桶，使用 Object Read & Write。不要将凭证写进提交、日志或聊天。撤销时在 Cloudflare 停用这组专用凭证。

## 通用分包上传

各专题仍使用自己的制图脚本。将准备公开的网页图、展签、缩略图放在暂存目录，生成同目录的 upload-manifest.json。清单是 JSON 数组，每行包含 source、key、size、sha256、content_type。source 是原清单目录内的文件，允许绝对或相对路径。不要将此清单、原始 ZIP、任何图片、包或密钥提交到分支。

只上传获得公开许可且已检查肖像、位置和其他元数据的图片。独立 Git blob 可能长期公开可读，也可能被回收，不能充当私有暂存或备份。默认过滤 originals 子目录。只有作者明确允许公开原片且元数据已检查时才能用 --include-originals。

### 1. 在本地准备

从本分支同一提交取出 prepare.py 和 publish.py，使用全新的输出目录。

```sh
python3 .museum-upload/prepare.py /path/to/upload-manifest.json --pack-dir /path/to/new-plan
```

- 默认每包最多 2048 KiB。可选 --pack-kib 1024 或 512 以适应传输限制，范围为 512 至 4096。尽量保持图片完整，较大的单图可跨包。仅按顺序拼接原始二进制，不解压归档或使用归档路径。
- 每张最大 20 MiB，每批最多 200 张、300 MiB。超出时自动生成多个批次，跨批次同名键会被拒绝。支持 museum-notes/专题/images、details、originals 下的 WebP、JPEG、PNG，以及专题根目录的 WebP。沿用已有路径规则。
- 成功后才生成 plan.json，列出每批的文件名、数量、字节数和有序 blob。blobs/ 下每个文件以其 Git blob SHA 命名。batch-001.json 等公开清单只包含图片元数据和分包信息，初始模式均为 verify。核对所有键与网页引用。准备失败时不要用残留文件发批次。
- 兼容旧流程。不传 --pack-dir 时标准输出仍为单批、每图一个 blob 的旧清单，超过上限会报错。旧版清单继续可用。

### 2. 逐批发送

1. 按 plan.json 顺序，每批只发送对应的不同分包。对 blobs/ 下的文件按二进制读取，Base64 编码后调用 GitHub create_blob，encoding 设为 base64。不要把图片或包加入任何 tree 或 commit。返回 SHA 必须与文件名和清单一致。把成功回执保存在本地，重试跳过已确认的包。若命令输出有长度限制，可每段读取 737280 字节，分段编码后按顺序拼接，只为整包调用一次 create_blob。
2. 确认每个包已传齐。读取 museum-r2 最新 .museum-upload/batch.json 的文件 SHA，只把相应 batch-NNN.json 的内容写入该路径。勿写入本机路径、回执、plan.json 或任何凭证。保持清单中图片和分包顺序不变。每次提交使用新的 batch_id。verify 仅校验，实际发布使用 publish。仅 qm2 推送本分支此清单会触发工作流。
3. 按提交 SHA 查 push 工作流。检查分包长度、SHA-256 和 Git blob SHA 后，程序依次还原每张图片并验证大小、摘要和文件签名。全部通过后才允许写入。publish 阶段最多并行处理四张，使用条件写入，逐一确认 R2 与公网的 MIME、长度和 SHA-256。verify 模式写入步骤应跳过。publish 模式必须确认写入步骤成功且未跳过，且每张都有对应的 Verified 公网 URL 和摘要，再继续下一批。全部完成后再发布引用这些图片的网页。
4. 失败可能已有部分写入。若同名异图请改用新键，更新页面引用并重新准备。若包已回收，仅重传缺失的包，使用新 batch_id 重试。不要覆盖或删除对象。若需紧急停用，可撤销专用凭证。

公开域名为 https://images.mertonmuseum.com/ 。本地执行 `python3 -m unittest discover -s .museum-upload -v` 可离线测试两种格式和异常输入。
