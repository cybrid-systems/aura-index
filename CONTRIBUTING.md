# 如何发布一个包版本

初始化阶段：工具链（`aura publish`）尚未就绪，下面是 #5697 规定的流程草案。请不要在本仓库直接推送到 `main` 来发布。

1. 在包仓库打 tag `vX.Y.Z`（semver）。若有原生扩展，由包仓库的 CI 构建制品并上传到该 tag 的 GitHub Releases，同时生成签名。
2. 按 `schema/package-version.schema.json` 生成一行 JSON（含 `git`、`commit`、`tree` 哈希、依赖、能力、制品 `sha256` 与签名）。
3. 对本仓库开 PR：只在 `index/<name>.json` **追加**一行，不改已发布版本的历史行。撤销发布只把对应行的 `yanked` 改为 `true`。
4. CI（尚未接入）将校验：JSON schema、名字规则、`aura-` 前缀仅限官方签名、重新克隆 tag 核对 commit 与 tree-hash、下载制品核对哈希与签名、依赖能在索引中解析、禁止覆盖已发布版本。
5. 维护者合并后，客户端即可读到新版本（可用 raw 文件或镜像，带 ETag 缓存）。

本地开发可用 path 依赖，不必先发布到本索引。
