<div align="center">

# Scout 3.4

**给 AI 助手一个研究问题，拿回一份能追查出处、解释判断变化的报告。**

面向产品经理与研究者的开源调研插件 · 行业研究 · 竞品分析 · 决策复核

[快速开始](#快速开始)　·　[平台安装](#平台安装)　·　[真实评测](#真实评测)　·　[技术架构](#技术架构)　·　[MIT](LICENSE)

</div>

---

> **用户**　调研 2026 年 AI 行业趋势，找出 2027 年业务、产品、Agent、LLM 和 Infra 层的机会。

Scout 会把这个问题拆成企业采购、学术实测、模型团队、开发者社区、资金与基础设施五路研究，再派一个独立会话专门找反例。**3.4 新增自动补搜**。第一轮做完后，它会保存初步判断，检查还缺什么资料，用剩余预算追查，再告诉你哪些结论值得修改。

### 一次真实研究，判断怎样改变？

|阶段|Scout 发现了什么|下一步|
|---|---|---|
|初查与反证 · 29 批联网|已有 43 条证据，五层都有支持与反例。但缺贝恩，模型团队样本偏少，资金分支只有两家发布者。|追加三路调查|
|第一轮补搜 · 累计 39 批|新增 8 条证据。存量客户增购支持产品扩张判断，但无法证明更多客户续费。|保留两项缺口，继续核查|
|第二轮补搜 · 累计 45 批|累计 64 条证据。更多企业正在规模化使用 AI，原先对“新增预算集中在高投入企业”的信心下降。|达到预设覆盖条件，保留 15 批预算|

**对产品经理的意义**　如果你正在筛选首批客户，值得把正在扩大部署的企业也纳入访谈。现有资料没有直接测量不同企业的新增预算份额，不能断言资金已经转移。[查看完整实验与原文核对](docs/depth-eval.md)

## 什么时候值得用 Scout

直接用 Claude 或 Codex 也能搜资料、写报告。Scout 把需要反复交代的分工、核对和记录做成可以检查的流程。只查一个价格、读一篇文章或写简短概览，直接提问通常更省事。

|你要做的事|可以直接这样问|交付内容|
|---|---|---|
|[行业研究](plugins/scout/skills/scout-research/references/workflows/industry.md)|从付费席位和厂商收入两侧估算 AI 编程助手市场。|估算区间、口径差异、仍缺的数据|
|[竞品分析](plugins/scout/skills/scout-research/references/workflows/compete.md)|对比三款编程助手的团队定价、中断恢复和迁移成本。|同条件对比、未实测项、采购限制|
|[深度研究](plugins/scout/skills/scout-research/references/workflows/deep.md)|为什么两份 AI 采用率调查差这么多？|样本、时间、指标定义和替代解释|
|[证据审计](plugins/scout/skills/scout-research/references/workflows/audit.md)|检查报告里最影响立项的三个数字。|来源定位、冲突、证据能支持的范围|
|[历史复核](plugins/scout/skills/scout-research/references/workflows/update.md)|竞品改价后，上月 PRD 哪几段需要重写？|已登记决策与证据变化的对应关系|

## 快速开始

### 方式一 · 在对话里使用

按[平台指南](docs/install.md)安装后，在新会话中调用 Skill。Codex 使用 `$scout-research`，Claude Code 使用 `/scout:scout-research`。例如在 Codex 中输入：

```text
$scout-research 比较 Claude Code、Codex 和 DeepSeek Harness 的插件生态，
判断小团队应该先适配哪个平台。最多用 36 批联网，列出可能改变建议的证据。
```

宿主负责搜索和委派。是否真正并行可在宿主工具记录中确认。希望明确控制并发、时间和输出文件时，使用下面的命令行方式。

### 方式二 · 在终端运行研究团队

准备 Python 3.10+，以及已登录、支持联网搜索的 Codex CLI 或 DeepSeek Harness。**会消耗所选账号的模型额度。** Scout 复用宿主的搜索能力，无需另配 Scout 搜索密钥。

```sh
git clone https://github.com/Vendow-ZQ/Scout.git
cd Scout
S=plugins/scout/skills/scout-research/scripts

python3 "$S/codex_team.py" "调研 2026 年 AI 行业趋势，找出 2027 年五层机会" \
  --out .scout/ai-trends --budget 60 --parallel 3 --seconds 900
```

使用 DeepSeek Harness 时，在仓库根目录改用以下命令。需要可用的 `dsh headless` 登录环境。

```sh
python3 plugins/scout/skills/scout-research/scripts/dsh_team.py \
  "对比三款编程助手的团队版定价与迁移成本" \
  --out .scout/pricing --budget 36 --parallel 2 --seconds 900
```

|参数|默认值|如何设置|
|---|---|---|
|`--out`|必填|使用新目录。再次运行时换一个目录名，保留旧结果。|
|`--budget`|48|2–300 批联网调用。一批可能包含多个查询或页面。|
|`--parallel`|3|1–8 路并发，按账号限额调整。|
|`--seconds`|900|整轮时间上限，预留约 15% 给主编合成。|

联网预算无法封顶 Token 或金额，离线复核仍会调用模型。超限请求可能已发出。运行失败时先查分支记录，详见[预算、停止规则与失败处理](docs/team.md)。

### 运行完先看这三个文件

|输出目录中的文件|先看什么|
|---|---|
|**`report.md`**|研究结论、来源链接、反例与改变判断的条件。没有可接收证据时不出报告。|
|**`evidence.json`**|`history` 对比每轮判断，`audit.evidence` 查原文位置，`trace` 看未接收材料，`audit.next` 看停止原因。|
|**`usage.json`**|耗时、会话数、联网用量和宿主回传的 Token。缺失用量不能当作零。|

### 方式三 · 不联网，先体验一次竞品复核

从仓库根目录执行。只需 Python 标准库，使用虚构的 Atlas 数据和临时数据库，不需要模型账号。

```sh
S=plugins/scout/skills/scout-research
python3 "$S/scripts/demo.py"
python3 "$S/scripts/scout.py" diff "$S/assets/baseline.json" "$S/assets/followup.json"
```

例如，竞品免费版新增了任务恢复，原 PRD 第 1 节的“独家能力”需要复核。第 2 节记录的用户返工问题依然存在，可以继续实验。第 3 节的报价仍为 20 美元，但单位从每席改成每团队，缺少团队席位规则时无法判断谁更便宜。

[查看样例证据附录](docs/example-report.md) · [建立可恢复的项目](plugins/scout/skills/scout-research/references/workflows/cycle.md) · [启用 SQLite 存档](docs/tools.md#跨会话存档)

## 平台安装

|平台|入口|能力范围|
|---|---|---|
|[Codex](docs/install.md#codex) · [Claude Code](docs/install.md#claude-code) · [Antigravity](docs/install.md#antigravity)|原生插件|Skill、方法库与本地 MCP|
|[DeepSeek Harness](docs/install.md#deepseek-harness-和其他-mcp-客户端)|stdio MCP 或 headless 执行器|研究工具与本地团队执行|
|[Pi · OpenCode · TRAE](docs/install.md#piopencodetrae)|项目级 Skill|完整研究材料与 Python 脚本，OpenCode 可选 MCP|
|[WorkBuddy](packages/scout-workbuddy.zip) · [千问办公](packages/scout-qwenwork.zip) · [豆包工作](packages/scout-doubaowork.zip)|[轻量包安装说明](docs/install.md#办公端轻量包)|方法、流程和表格。豆包提供工程素材。无 Python、MCP 或自动执行器。|

[十个平台的安装命令与验证范围](docs/install.md) · [接入其他 MCP 客户端](docs/install.md#deepseek-harness-和其他-mcp-客户端)

## 真实评测

同一 AI 产业问题，同一 Codex 模型，每组最多 60 批联网、900 秒、3 路并发。手写组由人工指定每路研究员要查的机构。新版自动生成分工。

|指标|Scout 3.3|手写多 Agent|Scout 3.4|
|---|---:|---:|---:|
|返回网页 URL|18|49|36|
|成稿引用 URL|15|30|28|
|能匹配访问记录的引用|15|27|28|
|匹配到的发布主体|10|26|25|
|耗时|347 秒|465 秒|562 秒|
|总 Token，含缓存|81.1 万|120.7 万|129.5 万|

**按预设标准，3.4 的资料覆盖追平了手写组，成本更高。** 它多花约 97 秒和 7.3% 总 Token，扣除缓存输入后多用 69.1%。手写组打开的网页更多。单次非盲实验无法证明预测更准或长期节省时间。

匹配访问记录只表明工具返回过该 URL。本次补齐贝恩来源用的是 2024 年资料，不能当作 2026 年年终调查。研究有时会在材料仍不够新的情况下达到结构要求。

[3.4 评测标准、原文抽查与局限](docs/depth-eval.md) · [3.3 五组对照，含原生 Codex](docs/team-eval.md)

## 技术架构

```mermaid
flowchart TD
    A[用户问题] --> B[按主题拆问题与分配预算]
    B --> C[宿主或本地执行器分批取证]
    C --> D[独立寻找反证]
    D --> E[检查来源与证据覆盖]
    E --> F[离线复核逐层判断]
    F --> G{需要继续且预算允许?}
    G -->|是| H[只对缺口追加研究]
    H --> E
    G -->|否| I[主编依据已接收材料合成报告]
    I --> J[报告 · 证据轨迹 · 用量记录]
```

|组件|职责|源码|
|---|---|---|
|Skill 与方法库|按任务读取工作流，遇到具体问题再加载方法卡和上游专题。|[SKILL.md](plugins/scout/skills/scout-research/SKILL.md) · [七张方法卡](plugins/scout/skills/scout-research/references/methods/index.md) · [参考库](plugins/scout/skills/scout-research/references/workflows/library-index.md)|
|规划与审核|关键词选择 AI 产业、竞品、科研或一般市场预设，生成任务、波次、预算与覆盖矩阵。|[team.py](plugins/scout/skills/scout-research/scripts/team.py)|
|执行与调度|启动研究会话、匹配已读 URL、分配补搜任务，主编禁止联网。|[dispatch.py](plugins/scout/skills/scout-research/scripts/dispatch.py) · [Codex](plugins/scout/skills/scout-research/scripts/codex_team.py) · [DSH](plugins/scout/skills/scout-research/scripts/dsh_team.py)|
|充分性与变化检查|比较发布者、目标站点和逐层反证。判断变化必须引用同一层的新增证据编号。|[depth.py](plugins/scout/skills/scout-research/scripts/depth.py)|
|MCP 与跨期账本|提供 11 个工具，支持检查点、证据审计、市场测算、快照比较和可选 SQLite 存档。|[server.py](plugins/scout/skills/scout-research/scripts/server.py) · [工具与存档指南](docs/tools.md)|

**什么时候停止？** 达标、余量不足三批、连续两轮每批收益低于 0.25、补满四轮、超时或触发平台限制时结束。收益计算考虑新增发布者、解决的缺口和判断变化，权重尚未按真实业务结果校准。[查看公式和字段](docs/team.md)

**数据存在哪里？** 团队执行记录写到指定目录。跨期账本默认关闭，需要另行登记希望追踪的判断及其依赖，团队报告不会自动入库。SQLite 是明文存储。问题与研究材料会发送给所用模型服务，分享日志前请检查敏感内容。

## 开发与授权

```sh
uv venv --python 3.12
uv pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
python3 adapters/build.py all --out dist/release
```

构建时使用新的输出目录。[验证记录](docs/validation.md) · [3.3 对照版本](https://github.com/Vendow-ZQ/Scout/tree/c8993fae21e942f641a56f467d1a93645f696b43) · [旧版应用快照](https://github.com/Vendow-ZQ/Scout/tree/c98dfff4855590f1cba14f0be561ad89d75cb875)

Scout 3.x 原创代码与文档采用 [MIT](LICENSE) 许可，允许修改、分发和商用，请保留署名与许可声明。第三方材料按各自许可分发，见[版权说明](plugins/scout/THIRD_PARTY.md)和[来源清单](plugins/scout/UPSTREAM.json)。咨询方法卡依据公开材料独立归纳，无相关机构背书。
