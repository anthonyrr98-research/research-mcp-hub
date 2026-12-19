# 收藏来源审计（2026-12-20）

本页记录目录中 `provenance = "starred"` 与 `editor-picked` 的来源依据，方便读者区分
“维护者收藏的项目”和“维护者额外推荐的项目”。这是注明日期的快照，不是实时同步状态。

## 扫描方法

- 使用 GitHub REST API 读取维护者 **Anthonyrr98** 的 Star 仓库列表（`GET /user/starred`，按 Star 时间倒序，
  每页 100 条），共 **353 个**仓库（4 页：100 / 100 / 100 / 53）。
- 对其中 **350 个**仓库取得 README；另外 3 个没有可取到的 README。对 README 搜索 `MCP` 或
  `Model Context Protocol`，共 **45 个**仓库命中。
- 结合仓库名称、描述、topics、README 中的 MCP 入口、许可证、是否归档以及科研相关性逐项复核。
  名称中带 MCP 不自动等于科研 MCP；没有 README 的仓库不纳入。
- 本页只记录与目录相关的结论，不在仓库中保存完整 Star 清单或个人数据。扫描数字为 2026-12-20 的快照，
  后续 Star 变化不会自动改写目录。

## 来自收藏并已收录的项目

这 5 个上游均在维护者的 Star 列表中；目录通过 `provenance = "starred"` 和 `starred_at` 标注，
具体许可证、提交与限制见 [`catalog/servers.toml`](../catalog/servers.toml)。

| 上游项目 | 方向 | Star 时间（UTC） | 收录说明 |
|---|---|---|---|
| [bojinLi/jade-research-mcp](https://github.com/bojinLi/jade-research-mcp) | 材料 / 粉末 XRD | 2026-11-29 17:10:40 | JADE 9 的 Windows 界面桥接及独立 XRD 工具；桌面控制需合法安装的 JADE 9。 |
| [cookjohn/zotero-mcp](https://github.com/cookjohn/zotero-mcp) | 文献 / Zotero | 2026-03-04 06:11:52 | Zotero 插件内置的 MCP 服务器，使用 Streamable HTTP（默认端口 23120）。 |
| [leima-max/origin-pro-mcp-skill](https://github.com/leima-max/origin-pro-mcp-skill) | 材料 / Origin Pro | 2026-11-15 16:41:26 | 通过 Windows COM 控制 Origin Pro 的 MCP 与技能包；需合法的 Origin Pro 2020+。 |
| [PDFMathTranslate/PDFMathTranslate](https://github.com/PDFMathTranslate/PDFMathTranslate) | 文献 / 论文翻译 | 2024-12-15 16:01:30 | 科学论文 PDF 翻译应用，提供 `pdf2zh --mcp`（stdio）与 `--mcp --sse` 入口。 |
| [shenghhe-svg/shengh_he](https://github.com/shenghhe-svg/shengh_he) | 材料 / Materials Studio | 2026-06-19 07:36:59 | MS-MCP：通过 MaterialsScript 控制 Materials Studio；代码位于 `MS-MCP` 分支的 `MS-MCP 1.0/` 子目录，初始 README 扫描未覆盖该非默认分支，后经本机审计补入。 |

## 补充推荐（`editor-picked`，不在该 Star 快照中）

以下 9 个项目是维护者在收录时通过 GitHub 搜索与 API 按科研方向、许可证和可追溯性额外筛选的，
在 2026-12-20 的 Star 列表中没有找到对应上游。目录中标记为 `provenance = "editor-picked"`，
README 显示为“补充推荐”；它们不代表维护者曾 Star、使用或背书。

- 文献：Paper Search MCP、arxiv-mcp-server、Zotero MCP（54yyyu/zotero-mcp）
- 材料与化学：Materials Project MCP、PubChem MCP Server、ChEMBL MCP Server
- 生命科学：PDBe MCP Servers、gget-mcp
- 数据分析：Jupyter MCP Server

另有 `provenance = "local"` 的条目来自本机只读审计（目前为 LLM-for-Zotero），它同样不在该 Star 快照中，
但不是在线搜索得出的补充推荐；本页不记录本机路径、凭据或完整客户端配置。

## 经复核未纳入的 Star 仓库示例

这些仓库出现在 Star 列表或 README 的 MCP 命中中，但不属于本目录的科研 MCP 范围：

| 仓库 | 未纳入原因 |
|---|---|
| [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) | MCP 官方参考服务器集合，主要是通用工具，不是特定科研方向的项目。 |
| [punkpeye/awesome-mcp-servers](https://github.com/punkpeye/awesome-mcp-servers) | MCP 目录列表，不是可运行的科研 MCP 服务。 |
| [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | Agent Skills 科研技能库，不是 MCP 服务器或明确的 MCP 入口。 |
| [R3ze959/gsas-ii-rietveld-refinement-skill](https://github.com/R3ze959/gsas-ii-rietveld-refinement-skill) | GSAS-II 的科研 skill / 脚本包，未提供 MCP 服务入口。 |
| [HKUDS/DeepTutor](https://github.com/HKUDS/DeepTutor) | AI 教学应用，提到 MCP 集成，不是科研领域的 MCP 服务器。 |
| [ArvinLovegood/go-stock](https://github.com/ArvinLovegood/go-stock) | 金融市场行情与交易分析工具，不属于科研 MCP 范围。 |
| [patchy631/ai-engineering-hub](https://github.com/patchy631/ai-engineering-hub) | AI 工程教程集合，包含 MCP 示例，不是 MCP 服务器。 |

其余 README 命中多为通用 AI 客户端、目录或列表、教程、设计与笔记工具，以及仅在介绍中提及 MCP 的项目。
一个仓库被排除不影响维护者对它的个人收藏；排除仅表示它不符合本目录当前范围或证据要求。

## 后续维护

- 新增“已收藏”条目时，必须由维护者核对 Star 记录并填写 `starred_at`。
- 取消 Star 或 Star 列表变化后，在下一轮审计中更新 `provenance`；如需保留历史，可在本页追加新日期的审计记录，而不是改写过去的事实。
- 复核结果不改变原项目的许可证、数据条款或署名要求。
