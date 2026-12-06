# 如何发布一个包版本

1. 在包仓库提交、打 tag `vX.Y.Z` 并推送（`aura.toml` `[package] version` 等于 `X.Y.Z`，工作区干净）。有原生扩展时，由包仓库 CI 把制品上传到该 tag 的 GitHub Releases。
2. 在包仓库运行 `aura publish --dry-run` 检查，然后 `aura publish`：它用你自己的 GitHub 凭据 fork 本仓库，在 `publish/<name>-<version>` 分支的稀疏路径文件末尾**追加**一行，并开 PR。没有凭据时用 `aura publish --index <本仓库 checkout>` 追加后手动开 PR。
3. PR 的 CI（`check` 工作流）用 aura 的参考检查器 `tools/pkg/check_index.py --base <目标分支>` 校验：schema、路径、重新克隆 tag 核对 commit 与 tree 哈希、依赖可解析、制品 sha256 与签名、不得改写已发布版本。`aura-` 名字的行在 PR 上还没有签名，CI 用一次性密钥代签后检查其余规则。
4. 维护者在 Actions 里手动运行 `publish` 工作流并填写 PR 号：它只把 PR 改动的包文件复制到 main，用本仓库 Actions secret `AURA_INDEX_SIGNING_KEY` 给没有 `sig` 的 `aura-` 行签名，跑检查器，推送到 main 并关闭 PR。非 `aura-` 名字可以自带 `sig`（可选），也可以不签。
5. 撤销发布：开 PR 只把对应行的 `yanked` 改为 `true`，其余字段不变。

本地开发可用 path 依赖，不必先发布。

## 签名密钥

`config.json` `keys` 列出全部官方公钥（`ed25519:<64 位小写十六进制>`）。生成新密钥（私钥写入文件，权限 0600，只打印公钥）：

```
python3 -m pip install cryptography
python3 .github/scripts/keygen.py <私钥文件>
```

把打印出的公钥通过 PR 加进 `keys`。私钥格式为 PKCS#8 PEM，`.github/scripts/sign_index.py` 也接受 64 位十六进制种子。私钥不得提交到任何仓库。
