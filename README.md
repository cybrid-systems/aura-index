# aura-index

Aura 三方包的索引仓库。客户端按包名读取元数据，解析依赖并定位源码仓库与预编译制品。

**状态：初始化阶段。** 规范尚未冻结，以 [cybrid-systems/aura#5697](https://github.com/cybrid-systems/aura/issues/5697) 为准；总跟踪单 [aura#5691](https://github.com/cybrid-systems/aura/issues/5691)。本仓库目前只有目录与格式草案，不含已发布的包。

## 布局

```
config.json                 # 索引格式版本、镜像、官方验签公钥（草案）
schema/package-version.schema.json
index/<name>.json           # 每个包一个文件；每行一个版本（NDJSON）
```

路径是否改为 crates.io 风格（例如 `index/ag/ra/aura-pg`）仍在 #5697 讨论，初始化阶段先用扁平的 `index/<name>.json`。

包源码在各自仓库，用 git tag 标版本；原生制品放在对应仓库的 GitHub Releases。本仓库只存索引，不存源码或二进制。后续可用静态镜像（ECS + OSS 等），协议不变。

## 发布

新版本通过向本仓库开 PR、追加一行索引来发布。流程见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可

[Apache License 2.0](LICENSE)
