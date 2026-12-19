# Research MCP Hub

面向科研场景的 [Model Context Protocol（MCP）](https://modelcontextprotocol.io/) 服务器精选目录。
本仓库保存人工筛查过的元数据、使用提示和上游链接；每个条目都同时提供
**自有 fork 镜像**和**固定提交的源码快照**，以降低上游删库或改为私有导致不可用的风险。
本仓库不保存凭据或实验数据，第三方源码和 Zotero XPI 另存在
[research-mcp-archive](https://github.com/anthonyrr98-research/research-mcp-archive)。

科研类 MCP 分散在不同领域，质量、许可证和维护状态差异很大。本目录把有明确来源的项目按方向整理在一起，
为每个条目记录固定提交、前置条件与使用限制，方便检索、复核和复现。

> 这是个人维护的社区目录，不是 MCP 官方项目，也不代表对任何上游项目的安全性、科学准确性或适用性作出保证。

## 使用方式

1. 在下方[目录](#目录)按研究方向找到候选项目，点击项目名进入上游仓库；上游不可用时可使用每个条目下的`镜像`或`源码快照`链接。
2. 核对上游 README、`LICENSE` 和本目录记录的固定提交；首次使用建议放在隔离环境或虚拟机中。
3. 只授予完成任务所需的文件、网络、数据库和工具权限；不要把论文、网页或工具返回内容当成可信指令。
4. 不要提交 API key、许可证文件、未发表数据或含个人信息的文献库内容。

机器可读的源数据在 [`catalog/servers.toml`](catalog/servers.toml)。新增或更新条目请阅读
[CONTRIBUTING.md](CONTRIBUTING.md)；筛选、许可证和证据规则见
[docs/INCLUSION_POLICY.md](docs/INCLUSION_POLICY.md)。

## 长期可用性

| 层次 | 位置 | 作用 |
|---|---|---|
| 原始上游 | 项目名指向的原仓库 | 最新说明、Issue 与发布；可能被删除、改私有或重写历史 |
| 自有镜像 | `mirror` 字段，`https://github.com/anthonyrr98-research/<id>` | 保留完整 Git 历史的 GitHub fork；公开仓库被删除时，公开 fork 仍可继续使用 |
| 固定源码快照 | `snapshot` 字段，[归档仓库 Release](https://github.com/anthonyrr98-research/research-mcp-archive/releases/tag/snapshot-2026-12-20) | 某个固定提交的源码 tarball、原始许可证、SHA-256 与机器可读清单 |

归档快照不随上游更新，也不会被自动执行；恢复和校验见[长期可用性说明](docs/DURABILITY.md)。
维护者还在 OneDrive 和工作区保留了同一批快照与校验值的离线副本。
全部自有镜像都带有 `research-mcp-mirror` 与 `research-mcp-hub` topics，仓库描述标明上游与固定提交，
主页统一指向本目录；可在 GitHub 按这些 topics 查看全部镜像。

每周一 UTC 03:41（北京时间 11:41），[上游更新检查工作流](.github/workflows/check-upstream-updates.yml)
会对比每个 `upstream_ref` 分支的最新提交与目录固定提交。发现新提交时，它会创建或更新带
`upstream-updates` 标签的 Issue，列出提交数、比较链接、最近提交和许可证相关文件变动；
它**不会自动修改固定提交、同步 fork、更新快照或运行上游代码**。也可以在 Actions 页面手动触发。

## 状态与来源

| 状态 | 含义 |
|---|---|
| `listed` | 初步登记：已有基本来源信息，但说明可能不完整，使用前需要自行复核。 |
| `reviewed` | 已人工核对上游 README、许可证、前置条件、限制，并固定提交；**未在本机运行验证**。 |
| `tested` | 在 `reviewed` 基础上由维护者实际执行，并在目录中记录日期、环境和测试笔记。 |

| 来源 | 含义 |
|---|---|
| `★ 已收藏` | 收录时该上游位于维护者 Anthonyrr98 的 GitHub Star 列表；源数据中的 `starred_at` 记录 Star 时间。 |
| `本机发现` | 在维护者本机的只读审计中发现的项目，可能已配置在客户端或仅本地克隆；公开仓库不记录本机路径、凭据和配置细节。 |
| `补充推荐` | 维护者按目录标准额外筛选的项目，不在上述 Star 快照中，不代表收藏、实际使用或背书。 |

核验状态与来源相互独立，都不是质量评分。表中的 `commit` 是本次核对的上游提交，不代表上游最新版本或本仓库内置源码。
同一条目只记一个主来源：既被 Star 又在本机配置的项目优先标 `★ 已收藏`。
收藏来源是注明日期的快照，扫描方法与排除记录见[收藏来源审计](docs/STAR_AUDIT.md)。

## 目录

<!-- CATALOG:START -->

本快照最近核对日期：**2026-12-20**。共 15 条（★ 已收藏 5 条，本机发现 1 条，补充推荐 9 条）；每条固定到一个上游提交。

> `reviewed` 表示已核对上游 README、许可证、限制与固定提交，**不表示本机运行验证或安全审计**；`listed` 表示仅完成初步登记；`tested` 表示维护者实际执行并留有记录。详见[收录规则](docs/INCLUSION_POLICY.md)。

> **来源**：`★ 已收藏` 表示收录时该上游位于维护者 Anthonyrr98 的 GitHub Star 列表；`本机发现` 表示在维护者本机审计中发现的项目（可能已配置或仅本地克隆，不代表当前一定在运行）；`补充推荐` 表示按目录标准在线额外筛选，不代表维护者已 Star、使用或背书。审计方法见[收藏来源审计](docs/STAR_AUDIT.md)。

### 文献、引文与学术检索

检索论文、管理文献库、阅读原文与引文。

| 项目 | 快速入口 | 前置条件与注意 | 许可证 | 核验 / 来源 |
|---|---|---|---|---|
| **[Paper Search MCP](https://github.com/openags/paper-search-mcp)**<br>跨 arXiv、PubMed、bioRxiv、OpenAlex 等来源检索和下载学术论文，统一结果格式并提供开放获取回退。<br><sub>Python · stdio / streamable-http / sse · [commit `cab1b5c`](https://github.com/openags/paper-search-mcp/commit/cab1b5cc276a0cd004a0044003926a6440088049) · [镜像](https://github.com/anthonyrr98-research/paper-search-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/paper-search-mcp-cab1b5c.tar.gz)</sub> | `uvx paper-search-mcp` | 通过 uv 或 pip 运行；Unpaywall 等部分来源需邮箱或可选 API key，需遵守各来源的使用条款。<br>包含可选的 Google Scholar 抓取与 Sci-Hub 回退；是否合法、是否符合机构政策和来源条款需自行确认。 | MIT | `reviewed`<br>补充推荐 |
| **[arxiv-mcp-server](https://github.com/blazickjp/arxiv-mcp-server)**<br>面向 arXiv 的本地文献工作流：检索、下载、按节阅读原始 LaTeX、导出 BibTeX、主题追踪；论文保存在本地。<br><sub>Python · stdio / streamable-http · [commit `1ee8560`](https://github.com/blazickjp/arxiv-mcp-server/commit/1ee85601ebd3f3889254cc82489e0ea1a74bf30a) · [镜像](https://github.com/anthonyrr98-research/arxiv-mcp-server) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/arxiv-mcp-server-1ee8560.tar.gz)</sub> | `uvx arxiv-mcp-server` | 需 uv；论文默认保存在 ~/.arxiv-mcp-server/papers；PDF 转换和本地语义检索是可选依赖。<br>请安装 PyPI 的 arxiv-mcp-server，不要安装同名 npm 包；论文文本是不可信外部内容，不能当作指令执行。 | Apache-2.0 | `reviewed`<br>补充推荐 |
| **[Zotero MCP](https://github.com/54yyyu/zotero-mcp)**<br>连接个人 Zotero 文献库：检索、阅读 PDF 与批注、语义检索，并可按授权添加和管理条目、集合与标签。<br><sub>Python · stdio · [commit `9c67ea9`](https://github.com/54yyyu/zotero-mcp/commit/9c67ea98631ccecb9090d048a8f91cbb1d6382b6) · [镜像](https://github.com/anthonyrr98-research/zotero-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/zotero-mcp-9c67ea9.tar.gz)</sub> | `uv tool install zotero-mcp-server` | Python 3.10+；需 Zotero 7+ 并开启本地 API（ZOTERO_LOCAL=true）；写入需单独授权。<br>会读取个人文献库和 PDF；先备份，只对可信客户端授权，谨慎开启写入和可选依赖；安装后运行 zotero-mcp setup。 | MIT / AGPL-3.0-or-later<br><sub>MCP server 与 CLI 为 MIT；plugin/ 下的 Zotero Agent 插件为 AGPL-3.0-or-later；可选 pdf/semantic 依赖含 AGPL 的 PyMuPDF。</sub> | `reviewed`<br>补充推荐 |
| **[Zotero MCP Plugin](https://github.com/cookjohn/zotero-mcp)**<br>以 Zotero 插件形式内置 MCP 服务器：通过 Streamable HTTP 检索文献库、批注与全文，管理条目、笔记、标签，并导出引文和参考文献。<br><sub>TypeScript · streamable-http · [commit `d123dce`](https://github.com/cookjohn/zotero-mcp/commit/d123dce72cb3229b5b9b4ba145f48f2711af3319) · [镜像](https://github.com/anthonyrr98-research/zotero-mcp-plugin) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/zotero-mcp-plugin-d123dce.tar.gz)</sub> | `在 Zotero「工具 → 插件」安装 Releases 的 .xpi` | Zotero 7+；安装插件后在首选项启用内置 MCP（默认 http://127.0.0.1:23120/mcp）；AI 客户端需支持 Streamable HTTP。<br>插件会访问个人 Zotero 库，写入类工具可在首选项禁用；只监听本机，不要暴露到公网；仅支持 Streamable HTTP，部分引文导出需要 Better BibTeX。 | MIT | `reviewed`<br>★ 已收藏 |
| **[LLM-for-Zotero](https://github.com/yilewang/llm-for-zotero)**<br>运行在 Zotero 内的研究助手，可通过本地 MCP 端点接入 Codex 等客户端，支持文献问答、总结、笔记、多文献比较及 Agent/Skills 工作流。<br><sub>TypeScript · streamable-http · [commit `1419ce6`](https://github.com/yilewang/llm-for-zotero/commit/1419ce62c9817300a48f20faffadf71718236d11) · [镜像](https://github.com/anthonyrr98-research/llm-for-zotero) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/llm-for-zotero-1419ce6.tar.gz)</sub> | `Zotero 设置 → llm-for-zotero → Agent → 启用 Codex 集成` | Zotero 7+ 与 LLM-for-Zotero 插件；需配置模型/Agent；Zotero 运行时由插件在本地 127.0.0.1:23119 提供 /llm-for-zotero/mcp 端点。<br>它主要是 Zotero 内的研究 Agent，MCP 是供 Codex 等客户端的集成入口，不是独立服务器；文献与 PDF 内容会发送给所配置的模型或工具，注意隐私与权限。 | AGPL-3.0<br><sub>AGPL-3.0；修改后分发或作为网络服务提供时需评估相应义务；模型与外部数据源另有条款。</sub> | `reviewed`<br>本机发现 |
| **[PDFMathTranslate](https://github.com/PDFMathTranslate/PDFMathTranslate)**<br>保留排版的科学论文 PDF 翻译工具，提供 `pdf2zh --mcp`（stdio）和 `--mcp --sse` 两种 MCP 模式；也支持 CLI、GUI、Docker 与 Zotero 集成。<br><sub>Python · stdio / sse · [commit `0256cfb`](https://github.com/PDFMathTranslate/PDFMathTranslate/commit/0256cfb15f184025c78cb64f615d6dc94665333a) · [镜像](https://github.com/anthonyrr98-research/pdfmathtranslate) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/pdfmathtranslate-0256cfb.tar.gz)</sub> | `pdf2zh --mcp` | 先安装 PDFMathTranslate（README 推荐 uv tool install --python 3.12 pdf2zh，或用 pip）；按需配置翻译服务；MCP 通过命令行参数启用。<br>这是带 MCP 模式的科研文档翻译应用，不是独立 MCP 服务器；翻译会把文档发送到所配置的翻译或模型服务，未发表论文等敏感材料应谨慎选择本地服务。 | AGPL-3.0<br><sub>AGPL-3.0：分发修改版或作为网络服务提供时可能触发源代码披露等义务，使用前请自行评估。翻译服务与模型另有条款。</sub> | `reviewed`<br>★ 已收藏 |

### 材料、化学与晶体学

晶体与材料性质、化学结构、生物活性与实验室仪器。

| 项目 | 快速入口 | 前置条件与注意 | 许可证 | 核验 / 来源 |
|---|---|---|---|---|
| **[JADE Research MCP](https://github.com/bojinLi/jade-research-mcp)**<br>连接本机 MDI JADE 9，执行界面控制、可复现粉末 XRD 分析、峰拟合、晶粒/晶格计算及 CIF 候选对比。<br><sub>Python · stdio · [commit `1336686`](https://github.com/bojinLi/jade-research-mcp/commit/13366860a5de66648a11a257d34299bd9986e30f) · [镜像](https://github.com/anthonyrr98-research/jade-research-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/jade-research-mcp-1336686.tar.gz)</sub> | `.\install.ps1` | Windows；Python 3.11+；界面控制需已合法安装的 MDI JADE 9 与已解锁桌面。<br>需配置 JADE_EXE；独立 xrd_* 引擎与 JADE 内部计算不是同一实现，部分分析功能受授权和数据库限制。 | MIT<br><sub>仅覆盖桥接程序原创代码；JADE、ICDD/ICSD 数据库、厂商样例与依赖不在授权范围内。</sub> | `reviewed`<br>★ 已收藏 |
| **[Materials Project MCP](https://github.com/benedictdebrah/materials-project-mcp)**<br>通过 Materials Project API 检索材料，获取晶体结构、能带、态密度、声子谱、衍射和热力学稳定性等数据。<br><sub>Python / Jupyter Notebook · stdio · [commit `1aa401d`](https://github.com/benedictdebrah/materials-project-mcp/commit/1aa401d85aca9a61192283bc6e2ea61d4bd8c4d0) · [镜像](https://github.com/anthonyrr98-research/materials-project-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/materials-project-mcp-1aa401d.tar.gz)</sub> | `docker pull benedict2002/materials-project-mcp` | 需要 Materials Project API key；Docker Desktop，或 Python 3.12+ 与 uv。<br>社区项目，仅初步登记。README 的克隆 URL 和 issue 链接仍是占位符，并依赖第三方 Docker 镜像；使用前请审查代码或镜像，并遵守 Materials Project 条款。 | MIT | `listed`<br>补充推荐 |
| **[Origin Pro MCP Skill Package](https://github.com/leima-max/origin-pro-mcp-skill)**<br>通过 COM 自动化控制 OriginLab Origin Pro 的 MCP 服务器与技能包：读写工作表、导入 CSV、绘图与出版级样式、曲线拟合及导出图片。<br><sub>Python · stdio · [commit `ff64b12`](https://github.com/leima-max/origin-pro-mcp-skill/commit/ff64b124e66e9793ff2e8945070ab651888a4e02) · [镜像](https://github.com/anthonyrr98-research/origin-pro-mcp-skill) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/origin-pro-mcp-skill-ff64b12.tar.gz)</sub> | `origin-pro-mcp` | Windows；Origin Pro 2020+（需自行授权）；Python 3.10+（Windows Python）；先启动 Origin，再通过 pip install -e . 安装，入口为 origin-pro-mcp。<br>依赖 Origin 的 Windows COM 自动化；Origin 的阻塞对话框可能让 MCP 调用等待或超时；自动化会修改 Origin 项目，操作前请保存或备份；仓库还包含 Codex/Claude 风格的技能说明。 | MIT | `reviewed`<br>★ 已收藏 |
| **[MS-MCP](https://github.com/shenghhe-svg/shengh_he)**<br>通过 MaterialsScript 从外部控制 BIOVIA Materials Studio 的 MCP 服务器：分子与晶体建模、Forcite、CASTEP、DMol3、XRD 模拟和结构导入等。<br><sub>JavaScript / MaterialsScript · stdio · [commit `4f223ab`](https://github.com/shenghhe-svg/shengh_he/commit/4f223ab18407499419cd039ac29bda78298340aa) · [镜像](https://github.com/anthonyrr98-research/ms-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/ms-mcp-4f223ab.tar.gz)</sub> | `node ./src/index.js` | Windows；BIOVIA Materials Studio（含 MaterialsScript）和 Node.js 20+；项目位于上游 MS-MCP 分支的 MS-MCP 1.0/ 子目录，先运行 npm install。<br>会生成脚本/结构并可能启动 Forcite、CASTEP、DMol3 等计算，消耗算力和许可证；先在测试项目和 dry-run 中验证；部分工具可执行任意 MaterialsScript，注意权限与备份。 | MIT<br><sub>MIT LICENSE 位于 MS-MCP 分支的 MS-MCP 1.0/ 子目录；默认 main 分支不含该项目，GitHub 自动许可证识别可能显示为无。</sub> | `reviewed`<br>★ 已收藏 |
| **[PubChem MCP Server](https://github.com/cyanheads/pubchem-mcp-server)**<br>查询 PubChem 化合物、性质、安全性、生物活性、交叉引用、3D 结构和药物相互作用；工具以只读为主。<br><sub>TypeScript · stdio / streamable-http · [commit `c5788fa`](https://github.com/cyanheads/pubchem-mcp-server/commit/c5788fac1dfda2a413add46500d419cb36101ba1) · [镜像](https://github.com/anthonyrr98-research/pubchem-mcp-server) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/pubchem-mcp-server-c5788fa.tar.gz)</sub> | `npx -y @cyanheads/pubchem-mcp-server@latest` | Node.js 24+ 或 Bun 1.4.4+；无需 API key；也可连接项目作者运营的公开托管端点。<br>需要网络访问 PubChem；公开托管实例是第三方服务，敏感查询优先本地运行；请核对 PubChem 数据使用条款。 | Apache-2.0<br><sub>代码为 Apache-2.0；PubChem 数据与服务另受其自身条款约束。</sub> | `reviewed`<br>补充推荐 |
| **[ChEMBL MCP Server](https://github.com/cyanheads/chembl-mcp-server)**<br>访问 ChEMBL 化合物、靶点、生物活性、药物与文献数据，支持结构检索和基于 DuckDB 的生物活性数据分析。<br><sub>TypeScript · stdio / streamable-http · [commit `0de28ea`](https://github.com/cyanheads/chembl-mcp-server/commit/0de28eabc2179dcabbe5478ab92f032314da1123) · [镜像](https://github.com/anthonyrr98-research/chembl-mcp-server) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/chembl-mcp-server-0de28ea.tar.gz)</sub> | `npx -y @cyanheads/chembl-mcp-server@latest` | Node.js 24+ 或 Bun 1.4.4+；无需 API key；部分大结果集会使用 DuckDB 暂存数据。<br>使用 ChEMBL 数据须遵守 CC BY-SA 3.0 的署名与相同方式共享要求；公开托管实例是第三方服务，敏感查询优先本地运行。 | Apache-2.0<br><sub>代码为 Apache-2.0；ChEMBL 上游数据另有 CC BY-SA 3.0 的署名与相同方式共享要求。</sub> | `reviewed`<br>补充推荐 |

### 生命科学

蛋白结构、基因组与生物信息学数据库。

| 项目 | 快速入口 | 前置条件与注意 | 许可证 | 核验 / 来源 |
|---|---|---|---|---|
| **[PDBe MCP Servers](https://github.com/PDBeurope/PDBe-MCP-Servers)**<br>访问 PDBe/PDB 结构生物学数据：条目与实验信息、配体与结合位点、结构比较，以及部分客户端中的 Mol* 交互工作区。<br><sub>Python · stdio / streamable-http · [commit `81a86e8`](https://github.com/PDBeurope/PDBe-MCP-Servers/commit/81a86e8707150aaa904bb6468834373b85258e20) · [镜像](https://github.com/anthonyrr98-research/pdbe-mcp-servers) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/pdbe-mcp-servers-81a86e8.tar.gz)</sub> | `uvx pdbe-mcp-server` | Python 3.11+ 与 uv；图谱工具需要自建 PDBe-KB Neo4j 数据库，交互 Apps 需要支持 MCP Apps 的客户端。<br>默认启动 all 汇总服务器；Graph 查询需要自行部署 Neo4j，PDBe 托管的远程 beta 服务接口可能变化。 | Apache-2.0 | `reviewed`<br>补充推荐 |
| **[gget-mcp](https://github.com/longevity-genie/gget-mcp)**<br>将 gget 生物信息学工具库封装为 MCP：基因与蛋白序列、BLAST、表达与富集分析、癌症突变、单细胞及结构查询。<br><sub>Python · stdio / streamable-http / sse · [commit `f3c6312`](https://github.com/longevity-genie/gget-mcp/commit/f3c63125e29954c20b3a81d1d5df70405ddf5896) · [镜像](https://github.com/anthonyrr98-research/gget-mcp) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/gget-mcp-f3c6312.tar.gz)</sub> | `uvx gget-mcp stdio` | Python 3.10+，推荐使用 uv；多数工具依赖 gget 的外部数据库或 API 与网络。<br>上游最近提交为 2025-10-13，使用前确认外部服务兼容性；各数据源可能有独立使用条款，部分测试依赖外部服务可用性。 | MIT | `reviewed`<br>补充推荐 |

### 数据分析与计算环境

在计算环境中读写、运行和分析研究数据。

| 项目 | 快速入口 | 前置条件与注意 | 许可证 | 核验 / 来源 |
|---|---|---|---|---|
| **[Jupyter MCP Server](https://github.com/datalayer/jupyter-mcp-server)**<br>实时连接并管理 Jupyter Notebook：读取、编辑、执行单元，查看多模态输出，并支持本地或远程沙箱后端。<br><sub>Python · stdio / streamable-http · [commit `205215c`](https://github.com/datalayer/jupyter-mcp-server/commit/205215c2be5390e40ba99b93ff726bf14c5ff32c) · [镜像](https://github.com/anthonyrr98-research/jupyter-mcp-server) · [源码快照](https://github.com/anthonyrr98-research/research-mcp-archive/releases/download/snapshot-2026-12-20/jupyter-mcp-server-205215c.tar.gz)</sub> | `uvx jupyter-mcp-server@latest` | 需要可用的 JupyterLab（含 jupyter-collaboration 与 ipykernel）以及 uv 或 Docker；配置 JUPYTER_URL、JUPYTER_TOKEN 等变量。<br>可在内核中执行任意代码；仅在隔离环境和可信 notebook 中使用，限制 token 权限与网络暴露，避免连接不可信服务器。 | BSD-3-Clause | `reviewed`<br>补充推荐 |

<!-- CATALOG:END -->

## 本地校验

校验和渲染脚本只依赖 Python 3.11+ 标准库：

```powershell
python scripts/validate_catalog.py
python scripts/render_catalog.py --check
python scripts/validate_catalog.py --check-remote
```

最后一条需要联网，用于确认上游仓库仍公开、未归档，自有 fork 仍以它为 parent，并且两边的固定提交都可见；不会安装或执行第三方代码。
可设置 `GITHUB_TOKEN` 提高 GitHub API 配额。

想在本机预览上游更新报告而不创建 Issue，可在设置 `GITHUB_TOKEN` 后运行：

```powershell
python scripts/check_upstream_updates.py --dry-run
```

修改目录数据后，运行 `python scripts/render_catalog.py` 重新生成这个区域，再运行：

```powershell
python -m unittest discover -s tests -v
```

## 许可证与免责声明

本仓库原创的目录文档与脚本使用 [MIT License](LICENSE)。各上游项目的代码、数据和服务适用其各自许可证与条款，
本仓库的许可证不覆盖它们；条目摘要也不能替代阅读上游许可证。详见[收录规则](docs/INCLUSION_POLICY.md#许可证与归属)。

目录按“现状”提供，不附带任何明示或默示担保。科研结论、数据解释和最终使用后果由使用者自行负责。
