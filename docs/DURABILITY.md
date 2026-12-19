# 长期可用性与恢复

目录中的每个条目都对应三层可用副本，目标不是让上游永远存在，而是让**已知可用的版本留在自己控制的位置**。

## 三层副本

1. **上游原仓库**：项目名链接到的原始 GitHub 仓库，提供最新 README、Issue 和发布说明。
2. **自有 fork 镜像**：`mirror` 字段，`https://github.com/anthonyrr98-research/<id>`。fork 保留完整 Git 历史，
   并与上游保持 GitHub fork 关系。GitHub 文档说明：删除公开仓库不会删除其公开 forks；
   有活跃的公开 fork 时会成为新的上游网络。因此上游账号误删公开仓库时通常仍可从自己的 fork 获取。
3. **固定源码快照**：[research-mcp-archive](https://github.com/anthonyrr98-research/research-mcp-archive) 的
   `snapshot-2026-12-20` Release。每个条目一个 `源码包`（GitHub codeload 对该 commit 生成的 tarball）、
   清单 `snapshots.toml`、`SHA256SUMS`，以及三个 Zotero 官方发布 XPI。快照不依赖上游仓库、分支或标签继续存在。

维护者另外把整份快照、清单、校验文件复制到 OneDrive 目录和工作区暂存目录，作为不依赖 GitHub 的离线副本。
所有自有镜像位于 [anthonyrr98-research](https://github.com/anthonyrr98-research) 组织下，
使用统一的 `research-mcp-mirror` / `research-mcp-hub` topics；描述中写明上游仓库与固定提交，
主页指向本目录，便于在组织下识别和筛选。

## 不同故障下的可用性

| 情况 | 上游链接 | 自有 fork | 源码快照 | 离线副本 |
|---|---|---|---|---|
| 上游删除公开仓库 | 失效 | 通常仍在，可作为新上游 | 可用 | 可用 |
| 上游改私有 / 重写历史 / 强推 | 可能变化或失效 | 保留 fork 时点的历史，需手动同步新提交 | 固定提交可用 | 可用 |
| GitHub 临时不可用 | 不可用 | 不可用 | 不可用 | 可用 |
| 上游 Release 附件被删除 | 失效 | 不自动复制 Release 附件 | 源码包可用；本归档另保存了已知的 Zotero XPI | 可用 |

核心边界：fork 与快照保护的是**代码**。JADE、Origin Pro、Materials Studio、ChEMBL 等软件/数据库/服务仍须自行合法取得授权，
上游代码许可证不覆盖这些资源。快照也不等于已在本机运行验证或安全审计。

## 怎么验证与恢复

从归档仓库的 Release 下载资产到同一目录；快照清单、校验脚本在同仓库中。校验源码快照：

```powershell
python verify_snapshots.py --dir snapshot-2026-12-20
```

命令会核对每个源码包的大小、SHA-256 和 gzip 完整性。XPI 的校验值在 `ARTIFACTS.sha256`，
完整元数据在 `release-artifacts.toml`；每个源码包保留自己的原始 `LICENSE` / `NOTICE`。

如果上游失效，优先使用 `mirror` 中对应固定提交，或在核验 SHA-256 后解压 `snapshot` 源码包；
需要完整历史时使用 fork。安装/运行前仍需按每个条目 README 的依赖和限制操作，并检查依赖锁文件或包缓存。
归档清单中的 `source_archive_url` 记录了快照的来源与提交，可用于复核。

## 维护规则

- `snapshot-YYYY-MM-DD` 是**新** Release tag；不要覆盖或删除旧快照。
- 更新固定提交时，同时更新 hub 的 `upstream_commit`、同步自有 fork、生成新快照并重新计算 SHA-256。
- fork 可滞后于上游更新，但应保留已收录的固定提交；上游被删除或改私有时不删除自己的 fork 或旧快照。
- 归档仓库的 `README.md`、`snapshots.toml`、`SHA256SUMS` 与 `verify_snapshots.py` 由维护者生成；不自动执行上游代码。
- `.github/workflows/check-upstream-updates.yml` 每周一 UTC 03:41 运行并支持手动触发：
  它把各条目 `upstream_ref` 的最新提交与 `upstream_commit` 比较，有变化时创建或更新
  `upstream-updates` Issue。Issue 仅作提示，**不会自动修改目录、fork 或快照**；维护者审核后再按上面的流程更新。
