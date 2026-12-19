# 参与贡献

欢迎提交 Issue 或 Pull Request，推荐、纠正或更新科研 MCP 条目。请保持范围聚焦：**每个 PR 尽量只处理一个条目**，
并在描述中附上你核对过的上游 README、许可证或 Issue 链接。

## 收录与证据要求

请先阅读 [docs/INCLUSION_POLICY.md](docs/INCLUSION_POLICY.md)。要点：

- 项目应面向科研工作，并提供可公开访问的源码仓库；只提到 MCP 的通用工具不收录。
- 许可证必须清晰。没有许可证或许可证无法确认的项目不登记。
- 必须记录上游 `LICENSE` 的结论、固定提交和核对日期；直接链接上游，不在本仓库复制第三方源码或数据。
- 每个收录条目必须同时有组织 `anthonyrr98-research` 下的 fork 镜像和固定提交源码快照，不能只加目录链接；操作规则见
  [docs/DURABILITY.md](docs/DURABILITY.md)。
- 只有真正执行过并保留测试记录时才使用 `tested`；不能把上游自称通过测试写成本目录的 `tested`。
- 不要提交 API key、Cookie、许可证文件、私有数据，也不要让 CI 安装或运行未经审查的上游脚本。
- 上游作者或权利人要求纠正或移除条目时，请先隐藏争议内容再核实。

## 添加或更新条目

1. 编辑 [`catalog/servers.toml`](catalog/servers.toml)，新增或修改一个 `[[servers]]`。
2. 运行 `python scripts/render_catalog.py` 更新 README 目录，不要手工改 MARKER 之间的表格。
3. 运行 `python -m unittest discover -s tests -v` 和 `python scripts/validate_catalog.py`。
4. 如条件允许，再运行 `python scripts/validate_catalog.py --check-remote`。
5. 提交 PR，说明收录理由、已核对的内容以及任何尚未确认的风险。

### 字段说明

除标注“可选”的字段外均为必填。目录使用 TOML，`schema_version` 固定为 `1`。

| 字段 | 说明 |
|---|---|
| `id` | 唯一的小写 slug，只含字母、数字和连字符。通常取上游仓库名；如果不同所有者有同名仓库，使用可区分的后缀，例如 `zotero-mcp-plugin`。 |
| `name` | 上游项目的显示名。 |
| `upstream` | 规范的上游地址：`https://github.com/<owner>/<repo>`；应指向主仓库而不是 fork。 |
| `upstream_ref` | 固定提交所在的上游分支名，例如 `main` 或 `MS-MCP`；每周更新检查以该分支的最新提交作对比。 |
| `mirror` | `https://github.com/anthonyrr98-research/<id>`：科研组织下的 fork 镜像，保留上游历史并包含固定提交。 |
| `snapshot` | 固定提交源码快照在 `research-mcp-archive` Release 资产中的下载 URL。 |
| `category` | `literature`、`materials-and-chemistry`、`life-sciences` 或 `data-and-computing`。 |
| `summary` | 一句话说明科研能力和输出；不要写成营销文案。 |
| `language` | 上游主要实现语言，可包含次要语言。 |
| `licenses` | 非空字符串数组，尽量使用 SPDX 标识符；混合许可证需逐项列出。 |
| `license_notes`（可选） | 许可证边界、组件差异或上游数据的使用条件。重要限制不要只放在 README 里。 |
| `transports` | `stdio`、`streamable-http`、`sse` 的非空子集。 |
| `status` | `listed`、`reviewed` 或 `tested`。 |
| `provenance` | `starred`（维护者的 GitHub Star 快照）、`local`（维护者本机审计发现）或 `editor-picked`（补充推荐）。贡献者新增项目默认填 `editor-picked`；只有维护者能根据可核对的 Star 记录或本机审计标记 `starred` / `local`。 |
| `starred_at`（`starred` 必填） | GitHub Star 时间，带时区的 ISO 8601 时间戳；`editor-picked` 条目不得填写。 |
| `upstream_commit` | 本次核对的上游提交，40 位小写 SHA。 |
| `upstream_commit_at` | 该提交时间，带时区的 ISO 8601 时间戳。 |
| `checked_at` | 本次核对日期，`YYYY-MM-DD`（Asia/Shanghai）。 |
| `quickstart` | 一个经 README 核对的最短启动命令，或清晰的简短入口说明。不要把密钥写进命令。 |
| `requirements` | 运行所需的系统、语言版本、外部软件/数据库或凭据。 |
| `cautions` | 许可证之外的关键限制、法律/伦理/数据风险；没有已知限制也要简洁说明尚未验证。 |
| `tags` | 小写、连字符组成的检索标签，例如 `["xrd", "materials", "windows"]`。 |
| `tested_at`、`tested_environment`、`test_notes` | 仅 `status = "tested"` 时必填；记录日期、环境和测试结果。请另在 PR 中附证据。 |

`status` 表示核验程度，`provenance` 表示条目的收藏来源，两者独立。`★ 已收藏` 只说明上游出现在维护者的
Star 快照中，不表示已经人工核对；被取消 Star 的项目应在下次审计时改为 `editor-picked` 并删除 `starred_at`。
`local` 只说明在维护者本机的只读审计中发现了该项目，不说明它当前正在运行；同一条目只记一个主来源，
同时有多个来源时优先 `starred`，其次 `local`。
维护方法与当前结论见 [docs/STAR_AUDIT.md](docs/STAR_AUDIT.md)。

## 纠正与移除

如果许可证、项目状态、链接或入口命令已经变化，请直接提交纠正。证据不足时可以把 `reviewed` 降为 `listed`；
上游归档、仓库消失、许可证出现疑义或出现严重安全问题时，维护者可以先把条目移出目录，再核实处理。

## 安全与隐私

目录中的项目都是第三方软件。请不要用 Issue 或 PR 粘贴你的 API key、私钥、个人配置、未发表数据或完整文献库截图。
如果发现上游凭据泄露，请通过该项目的私密安全渠道报告，而不是公开可利用细节。
