# Scout

**让 Claude、Codex 等 AI 助手做完这次调研，下次还能接着查。**

Scout 是给产品经理和研究者用的调研插件。第一次研究时，它帮你拆解问题、记录每个判断的出处。下一次竞品改了价格或发布了新功能，它能指出旧报告里哪些段落值得重查、哪些结论仍有原来的依据。

[看案例](#一个案例竞品更新后哪几段-prd-要改) · [本地演示](#一分钟试跑) · [安装与平台选择](#安装) · [技术架构](#技术架构)

## 一句话发起跨来源研究

> 调研 2026 年 AI 行业趋势，找出 2027 年业务、产品、Agent、LLM、Infra 五层的预测与机会。

Scout 3.4 会为这类问题分别安排企业采购、学术实测、模型团队、开发者社区与资金基础设施调研。第一批研究员交回原文定位和数据期，再由独立分支找反例。你能查看哪些判断缺少第二种来源、哪一层没找到反证，以及各分支花了多少联网预算。

3.4 的本地执行器会在首轮后保存每层判断，针对缺失的来源或反例补搜，再比较结论是否改变。打开输出目录的 `evidence.json` 可以复查每轮新增了什么、哪些判断被削弱、为何停止。用完预算仍可能有缺口。补搜和离线复核都会消耗模型额度。

[查看团队模式与预算设置](docs/team.md) · [3.3 五组实测](docs/team-eval.md) · [3.4 补搜对照](docs/depth-eval.md)

3.4 在一次 AI 行业调研中自动补搜两轮，成稿有 28 个引用能匹配访问记录，手写分工组为 27 个。新版多花约 97 秒、总 Token 多用 7.3%。

在 3.3 版的 AI 行业评测中，串行和并行均覆盖了五类来源。并行快了约 18 秒，总 Token 多用 25%。团队模式适合需要独立查反例、保留取证记录的任务。

支持宿主委派，也可通过 Codex 或 DeepSeek Harness 命令行运行。并行会启动多个模型会话，消耗账号额度。默认 3 路并发、48 次联网批次。纯文档版只能引导宿主执行。证据匹配只检查结构，关键结论仍需对照原文。

## 一个案例：竞品更新后，哪几段 PRD 要改？

> 上个月，我们准备把任务恢复当作独家卖点。今天 A 更新了套餐页。请帮我复核上期 PRD，顺便看能否宣传“我们更便宜”。

下面用两期虚构的 Atlas 资料演示。此前研究留下了三条判断，每条都关联了依据和 PRD 段落。

|原决策|新证据|Scout 标记|产品经理可以怎么处理|
|---|---|---|---|
|§1 宣传相对 A 免费版的独家能力|A 免费版新公告写明可恢复任务|复核|撤下“独家”，实测双方的恢复范围|
|§2 继续做中断恢复实验|用户因中断返工的记录未变|未检测到依赖变化|保留实验。竞品跟进没有消除用户痛点|
|§3 按每席 20 美元对标|新版仍写 20 美元，单位变为每团队|不可直接比较|先问团队包含几席、超额怎么收费，再按同样人数重算|

若 20 美元包含 5 席且无额外收费，满员时每席只需 4 美元。缺少席位规则和我方报价，**现在不能承诺更便宜**。这里的产品建议由人或 AI 解释，程序负责定位变化和列出证据。

## 直接用 Claude 或 Codex，有什么不同？

直接对话也能搜索、阅读原文、写报告，给足资料同样可能得出上面的结论。Scout 把需要反复做的记录与核对步骤做成可复用的工具。

|任务|直接对话时通常需要自己约定|启用 Scout 完整版后|
|---|---|---|
|第一次研究|决定分析框架、记录哪些来源|按任务选方法，登记一条观察即可生成来源和证据编号，关联到主张|
|检查报告|逐条提醒模型检查出处、冲突与统计口径|检查断链、同源转述、引用片段、有效期和指标口径；缺乏原文时明确标注|
|调研做到一半|整理进度、待查问题和下一步|每批材料更新待查顺序。启用存档后可恢复草稿，优先处理影响已登记决策的问题|
|下个月复查|再提供旧报告、解释各段依赖、重新对照|从最近归档继续，检索旧证据，用两期记录定位受影响的决策段落|

**什么时候值得用？** 每月跟踪相同竞品、写需要经得起追问的行业报告、反复复核产品立项时，保存这些关系更有用。只查一个价格或写一次简短概览，直接问助手通常更省事。首次建档需要投入时间；尚未做 Claude、Codex 同题盲测，没有已验证的提效比例。

**能力边界**　宿主负责搜索与解读，Scout 不会自己定时爬网。只会复核已登记的依赖，不能凭空发现所有旧 PRD。引文匹配只检查提供的文本，无法证明语义正确。轻量包仅有研究流程、方法和表格。

## 一分钟试跑

Python 3.10+ 即可，标准库、虚构数据、临时数据库，不需要 API Key。退出后演示数据自动清理。

```sh
git clone https://github.com/Vendow-ZQ/Scout.git
cd Scout
S=plugins/scout/skills/scout-research
python3 "$S/scripts/demo.py"
python3 "$S/scripts/scout.py" diff "$S/assets/baseline.json" "$S/assets/followup.json"
```

第一个命令演示开题、补证、恢复草稿和继承上期判断。新旧材料冲突时，§1 显示 review，§2 显示 no_change_detected。第二个命令再加入定价变化，查看 M1 的 not_comparable 和 D3 的复核提示。

[初始资料](plugins/scout/skills/scout-research/assets/baseline.json) · [更新资料](plugins/scout/skills/scout-research/assets/followup.json) · [实际输出的证据附录](docs/example-report.md) · [按步骤建自己的研究项目](plugins/scout/skills/scout-research/references/workflows/cycle.md)

## 可以直接这样问

> 用 Scout 比较三款编程助手，按免费版和团队版分开。只用可定位的资料。列出影响立项、还没有证据的问题。把项目保存为“编程助手调研”，方便下次继续。

> 恢复“编程助手调研”，用本月资料复核原先的结论。告诉我哪些只是网页换了位置，哪些真的会改变路线图。先列建议，不改原文。

|从这里开始|可以直接发给 Agent 的问题|
|---|---|
|[深度调研](plugins/scout/skills/scout-research/references/workflows/deep.md)|为什么两份 AI 采用率调查结论相反？追溯问卷、样本和加权方式，给出能同时解释两份结果的假设。|
|[行业研究](plugins/scout/skills/scout-research/references/workflows/industry.md)|按付费席位和厂商收入双算某地区 AI 编程助手年市场规模，剔除捆绑和渠道重复。|
|[竞品实测](plugins/scout/skills/scout-research/references/workflows/compete.md)|比较三个工具在同一代码修复任务中的断点恢复、接管成本和套餐限制。不能实测的单列。|
|[商业决策](plugins/scout/skills/scout-research/references/workflows/decision.md)|下一季度应该自建、采购还是维持现状？先找一个足以终止项目的假设。|
|[证据审计](plugins/scout/skills/scout-research/references/workflows/audit.md)|逐条检查这份报告中影响决策的数字，保留原文位置和能被支持的最窄说法。|
|[历史更新](plugins/scout/skills/scout-research/references/workflows/update.md)|按两期材料复核旧 PRD，区分必须改、需要补证和继续成立的段落。|

## 安装

宿主负责搜索、浏览器、模型推理和文件访问。Scout 的原生工具只在本地处理传入的数据。MCP 需要 [uv](https://docs.astral.sh/uv/) 和 Python 3.10+，首次启动会解析并安装 MCP SDK 依赖。离线使用可只复制 Skill 或预装依赖。用户需自行提供所用宿主、模型或付费数据服务的访问权限。

### 十个平台怎么选

从仓库根目录运行下列命令。**完整 Skill** 包含全部参考库与 Python CLI；**轻量包**保留七条流程、七张方法卡和 Markdown 表格，通过宿主研究和人工复核，不含上游脚本、Python、MCP 或 SQLite。Claude 指 Claude Code，Pi 指 Pi Coding Agent。

|宿主|交付路径|验证范围|
|---|---|---|
|Codex|原生插件与本地 MCP，见下方安装|隔离安装和工具发现|
|Claude Code|原生插件与本地 MCP|官方清单校验|
|Antigravity|原生插件与本地 MCP|agy 严格校验|
|Pi|项目级完整 Skill 与 CLI|目录安装测试|
|OpenCode|项目级完整 Skill，可选本地 MCP|目录和配置生成测试|
|TRAE IDE|项目级完整 Skill 与 CLI|目录安装测试|
|DeepSeek Harness|本地 stdio MCP，内含研究指南|协议测试，未实测客户端|
|WorkBuddy|[下载轻量 Skill 包](packages/scout-workbuddy.zip)|归档、入口和链接检查|
|豆包工作 DoubaoWork|[下载标准插件工程包](packages/scout-doubaowork.zip)，仅含轻量 Skill|工程结构检查，未上传|
|千问办公 Qwen Work|[下载轻量 Skill 文件包](packages/scout-qwenwork.zip)|归档、入口和链接检查|

下载 ZIP 时在 GitHub 文件页选 **Download raw file**。表中检查范围不代表十个客户端都完成了真实调研，也不代表已上架。不同账号的上传权限和可运行工具以客户端为准。

### Codex

在仓库根目录使用支持插件的 Codex CLI。重启会话后调用 `$scout-research`。

```sh
codex plugin marketplace add "$PWD"
codex plugin add scout@scout-research
codex plugin list
codex mcp list
```

### Claude Code

在 Claude Code 会话中执行以下命令，然后使用 `/scout:scout-research`。也可以在克隆后的仓库根目录运行 `claude --plugin-dir ./plugins/scout` 临时加载。

```text
/plugin marketplace add Vendow-ZQ/Scout
/plugin install scout@scout-research
```

### DeepSeek Harness 和其他 MCP 客户端

运行 `python3 adapters/build.py deepseek` 可生成 dist/deepseek/mcp.json，使用其中的命令与参数在 MCP 设置里添加本地 stdio 服务。把示例路径换成克隆位置。此方式不依赖原生 Cordis 插件。

```json
{
  "mcpServers": {
    "scout": {
      "command": "uv",
      "args": ["run", "--no-project", "--script", "/absolute/path/to/Scout/plugins/scout/skills/scout-research/scripts/server.py"]
    }
  }
}
```

先让 Agent 调用 `scout_read(guide="start")`，再按需取方法页。若客户端允许加载本地 Skill，可以单独指向 [scout-research](plugins/scout/skills/scout-research) 整个目录。不要只复制 SKILL.md。已用插件注册同名服务时跳过手动配置。

官方配置参考 · [Codex](https://developers.openai.com/plugins/build/plugins) · [Claude Code](https://code.claude.com/docs/en/plugins-reference) · [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/mcp.md)

### Pi、OpenCode、TRAE

选一行，将路径替换为已有项目。只创建该项目的 Skill 子目录，不改用户级配置，目标已存在时停止。升级前备份并移走旧目录。安装后重新打开项目。

```sh
python3 adapters/build.py pi --project /path/to/project
python3 adapters/build.py opencode --project /path/to/project
python3 adapters/build.py trae --project /path/to/project
```

- [Pi](https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md) 使用 .pi/skills/scout-research，尝试 /skill:scout-research。本包不要求 Pi 安装 MCP 扩展。
- [OpenCode](https://opencode.ai/docs/skills/) 使用 .opencode/skills/scout-research。如需 MCP，运行 `python3 adapters/build.py opencode`，将 dist/opencode/opencode.fragment.json 中的 mcp.scout 合并到项目 opencode.json，保留原配置。[本地 MCP 格式](https://opencode.ai/docs/mcp-servers/)
- [TRAE IDE](https://docs.trae.cn/ide_skills) 使用 .trae/skills/scout-research。在「技能 → 项目」确认。此项不覆盖所有 SOLO 或 TraeWork 版本。

### Antigravity

```sh
python3 adapters/build.py antigravity
agy plugin validate --strict ./dist/antigravity
agy plugin install ./dist/antigravity
agy plugin list
```

[Antigravity 插件规范](https://antigravity.google/docs/build-plugins/)要求独立清单和 MCP 配置。安装后在新会话请求 Scout 列出研究指南。

### 办公端轻量包

- [WorkBuddy](https://www.workbuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) 在「技能 → 添加技能 → 上传技能」选择 ZIP。包内保留 scout-research 文件夹。
- [千问办公](https://help.aliyun.com/zh/qwenwork/skills-3) 解压后在「扩展 → 技能 → 安装技能」上传根目录 SKILL.md 和辅助文件，保持 references、assets 层级。若客户端不能保留子目录，不要只传入口文件。
- [豆包工作](https://open.doubao.com/document/plugin-docs-center/build/mcp-server-development/plugin-development-spec) 解压后得到 plugin.json 和 skills/。使用[豆包开发 CLI](https://open.doubao.com/document/plugin-docs-center/build/prepare-dev-env-dbx-cli)执行 `dbx init scout-research --source personal`，把解压后的 skills 目录放入新工程，参考随包清单核对名称和版本，保留 CLI 生成的绑定文件。确认内容后在工程根目录执行 `dbx upload` 将个人插件上传至自己的账号。此 ZIP 是工程素材，不是可直接导入的桌面安装器。未配置远程 MCP。

### 构建和验收

```sh
python3 adapters/build.py all --out dist/release
```

只用标准库。也可将 all 替换为 pi、trae、opencode、antigravity、deepseek、codex、claude、doubaowork、workbuddy 或 qwenwork。默认输出到 dist，目标子目录必须不存在。OpenCode 与 DeepSeek 配置引用当前克隆的绝对路径，移动仓库或换机后需重新生成。Codex 与 Claude 的市场安装直接使用源码仓库。

**试用问题**　“用 Scout 复核旧建议。上月竞品每席每月 20 美元，现在每团队每月 20 美元。能否断言降价？还缺什么证据？” 应指出计费单位变化并要求核对团队席位、最低购买量与额外收费。完整版再用两期样例运行 diff，轻量版不要声称执行了程序。

## 技术架构

```mermaid
flowchart LR
    A[Skill 入口] --> B[选一条工作流]
    B --> C[按瓶颈选方法卡]
    C --> D[选读上游专题]
    B --> Q[问题队列]
    Q --> R[宿主检索与取证]
    R --> E[结构化快照]
    E --> V[检查引用与证据缺口]
    V -->|需要补证| Q
    E --> F[Python CLI 或 stdio MCP]
    F --> G[证据附录和复核清单]
    F --> H[(可选 SQLite 历史)]
```

[入口](plugins/scout/skills/scout-research/SKILL.md)只承担路由与共用规则。七张[咨询方法卡](plugins/scout/skills/scout-research/references/methods/index.md)从麦肯锡的问题拆解、KPMG 的关键风险检查、PwC 的商业假设、德勤的交付边界、EY 的 AI 尽调、BCG 的情景规划和贝恩的客户价值研究中提炼操作步骤。各页附公开出处及 Scout 示例，均为独立编写。

[完整参考目录](plugins/scout/skills/scout-research/references/workflows/library-index.md)按专题列出 10 个项目的 11 组材料，包含 100 个 Markdown 和 28 个 Python 文件。上游入口改名为 GUIDE.md，避免宿主递归发现多个冲突的 Skill。仅选读本次需要的资料。上游脚本及格式独立，默认不会被执行或导入。

### 十一个 MCP 工具

|工具|输入与返回|
|---|---|
|scout_team|输入一句话、联网预算和并发上限，生成问题、分工和反证任务|
|scout_coverage|合并证据记录，输出分支覆盖矩阵、缺少反证的主题和剩余额度|
|scout_guides|留空列核心资源，按名称检索可选材料，例如 pricing|
|scout_read|按 ID 分页读取。start、industry、bcg、ledger、baseline、followup 等，next 为下一页偏移量|
|scout_plan|给定快照和可选的上期数据，生成待核查问题、行动和决策影响，无需数据库|
|scout_work|开题、逐批取证、恢复草稿、归档、跨期检索。需要 SCOUT_DB|
|scout_audit|检查引用、来源分组、过期、缺口和冲突|
|scout_diff|同一项目的两期快照，返回口径变化、主张与旧决策段落|
|scout_report|生成带证据定位的 Markdown 附录|
|scout_size|按年净价估算需求与供给，不自动合并互相矛盾的估算|
|scout_history|在显式启用的 SQLite 文件中保存、列出和读取快照|

完整字段见[账本契约](plugins/scout/skills/scout-research/references/workflows/ledger.md)。可逐条登记观察，也可导入完整快照。工具不会自行爬网、执行第三方指令、验证引用语义或修改 PRD。来源 ID 不存在时直接报错。证据数量不能代表独立信源数量。

### 跨会话存档

默认关闭。想在对话中恢复进度，请在启动宿主前设置 SCOUT_DB 并让 MCP 服务继承它，或在客户端服务配置中显式设置。未启用时仍能使用文件、测算、审计与比较。要让几个宿主读同一份历史，为各自 MCP 服务配置相同的 SCOUT_DB 绝对路径，父目录需已存在。CLI 示例使用仓库内被忽略的目录。

```sh
mkdir -p .scout
export SCOUT_DB="$PWD/.scout/history.sqlite"
S=plugins/scout/skills/scout-research
python3 "$S/scripts/scout.py" save "$S/assets/baseline.json"
python3 "$S/scripts/scout.py" list "虚构示例 · Atlas"
python3 "$S/scripts/scout.py" load "虚构示例 · Atlas" 2026-05-01
```

使用 [逐批取证流程](plugins/scout/skills/scout-research/references/workflows/cycle.md) 时，项目在归档前只有一份活动草稿。恢复后可继续添加材料，旧版本写入会被拒绝。同项目同日拒绝覆盖。SQLite 是明文存储，访问同一数据库的客户端共享可读范围。不同客户和保密等级请分库。宿主可能把传入模型的内容发送到其供应商，内部文档先按授权脱敏。

## 开发与验证

```sh
uv venv --python 3.12
uv pip install -r requirements-dev.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python docs/build_index.py
```

测试覆盖数据完整性、口径、断链、影响范围、存档、上游文件校验和 MCP 客户端握手与调用。第三方参考代码不在运行时依赖内。更多见[验证记录和边界](docs/validation.md)。

## 版本与授权

3.0 移除了旧的 React、FastAPI、LangGraph 应用和演示数据包。[旧版快照 c98dfff](https://github.com/Vendow-ZQ/Scout/tree/c98dfff4855590f1cba14f0be561ad89d75cb875) 可单独检出。新旧数据模型不同，旧报告需要重新核对证据关系后再建快照。

第三方文件依各自许可分发，见[版权及来源说明](plugins/scout/THIRD_PARTY.md)和[逐文件清单](plugins/scout/UPSTREAM.json)。研究材料不授予第三方数据服务访问权。

Scout 3.0 原创代码与文档使用 [MIT](LICENSE) 许可，允许修改、分发和商用，请保留署名与许可声明。该授权不改变上游资料的独立条款，也不追溯适用于旧竞赛版本。
