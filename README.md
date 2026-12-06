# aura-index

Aura 三方包的索引仓库。客户端按包名读取元数据，解析依赖并定位源码仓库与预编译制品。格式以 [cybrid-systems/aura `docs/pkg/index.md`](https://github.com/cybrid-systems/aura/blob/main/docs/pkg/index.md) 为准（#5697）。

## 布局

```
config.json        # 格式版本、镜像、官方验签公钥 keys
au/ra/aura-pg      # 每个包一个文件，crates.io 稀疏路径，无扩展名，每行一个版本（NDJSON）
schema/            # 单行 JSON Schema（参考）
.github/           # CI 与发布工具（不是索引内容）
```

路径规则：名字 1 字符 `1/{name}`，2 字符 `2/{name}`，3 字符 `3/{name[0]}/{name}`，4 字符以上 `{name[0:2]}/{name[2:4]}/{name}`。根目录下除 `config.json` 外的普通文件（本 README、LICENSE 等）不是包文件。

客户端默认读取本仓库（`https://github.com/cybrid-systems/aura-index/raw/HEAD/<路径>`）：`aura index update`，然后 `aura add <name>`。

## 签名

`aura-` 前缀保留给官方包，必须由 `config.json` `keys` 里的某个 ed25519 公钥签名。`keys` 可以列多个公钥（CI 签名密钥 + 备用密钥），任一验证通过即可。CI 签名密钥只存在于本仓库的 Actions secret `AURA_INDEX_SIGNING_KEY`，仓库里只有公钥。

## 发布

见 [CONTRIBUTING.md](CONTRIBUTING.md)。包源码在各自仓库，用 git tag 标版本；原生制品放在对应仓库的 GitHub Releases。本仓库只存索引。

## 许可

[Apache License 2.0](LICENSE)
