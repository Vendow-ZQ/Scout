# Scout

**Research workflows and evidence tools for AI agents** · [试跑](#五分钟试跑) · [安装](#安装) · [方法库](plugins/scout/skills/scout-research/references/workflows/catalog.md) · [上游与许可](plugins/scout/THIRD_PARTY.md)

Scout 帮产品经理和研究者完成行业研究、竞品比较与深度调研。每次研究都可以留下带日期的证据快照。下次竞品发生变化时，Scout 会沿着证据、主张和决策的关联，指出旧报告中需要复核的段落。

> **竞品 A 上线了任务恢复。上个月的 PRD 要改哪几段？**

用仓库内两期虚构数据，可以得到下面的复核结果。

|原来的产品判断|新材料|应对|
|---|---|---|
|§1 宣传相对 A 免费版的独家能力|A 新版套餐表列出了任务恢复|复核独家表述，对比实际恢复范围|
|§2 保留中断恢复实验|用户返工记录仍在|未检测到依赖变化，保留实验|
|§3 用 20 美元作为每席价格基线|数字仍为 20，计费单位从席变成团队|暂停直接比价，补查团队包含人数|

程序识别变更和受影响段落。表中行动建议需要结合原文与业务背景判断。查看[初始快照](plugins/scout/skills/scout-research/assets/baseline.json)、[更新快照](plugins/scout/skills/scout-research/assets/followup.json)和[程序实际生成的证据附录](docs/example-report.md)。

## 五分钟试跑

克隆后在仓库根目录运行。CLI 仅需 Python 3.10+ 标准库，无须模型或搜索 API Key。

```sh
git clone https://github.com/Vendow-ZQ/Scout.git
cd Scout
S=plugins/scout/skills/scout-research
python3 "$S/scripts/scout.py" diff "$S/assets/baseline.json" "$S/assets/followup.json"
python3 "$S/scripts/scout.py" audit "$S/assets/followup.json"
python3 "$S/scripts/scout.py" report "$S/assets/followup.json"
python3 "$S/scripts/scout.py" size "$S/assets/size.json"
```

预期 D1、D3 为 review，D2 为 no_change_detected，M1 的 unit 不可比。规模示例的需求侧估算为 120 万，供给侧为 125 万，差额应回到假设核对。

## 安装

宿主负责搜索、浏览器、模型推理和文件访问。Scout 的原生工具只在本地处理传入的数据。MCP 需要 [uv](https://docs.astral.sh/uv/) 和 Python 3.10+，首次启动会解析并安装 MCP SDK 依赖。离线使用可只复制 Skill 或预装依赖。用户需自行提供所用宿主、模型或付费数据服务的访问权限。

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

在 MCP 设置里添加本地 stdio 服务。把示例路径换成克隆位置。此方式不依赖原生 Cordis 插件。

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

## 怎么用

|从这里开始|可以直接发给 Agent 的问题|
|---|---|
|[深度调研](plugins/scout/skills/scout-research/references/workflows/deep.md)|为什么两份 AI 采用率调查结论相反？追溯问卷、样本和加权方式，给出能同时解释两份结果的假设。|
|[行业研究](plugins/scout/skills/scout-research/references/workflows/industry.md)|按付费席位和厂商收入双算某地区 AI 编程助手年市场规模，剔除捆绑和渠道重复。|
|[竞品实测](plugins/scout/skills/scout-research/references/workflows/compete.md)|比较三个工具在同一代码修复任务中的断点恢复、接管成本和套餐限制。不能实测的单列。|
|[商业决策](plugins/scout/skills/scout-research/references/workflows/decision.md)|下一季度应该自建、采购还是维持现状？先找一个足以终止项目的假设。|
|[证据审计](plugins/scout/skills/scout-research/references/workflows/audit.md)|逐条检查这份报告中影响决策的数字，保留原文位置和能被支持的最窄说法。|
|[历史更新](plugins/scout/skills/scout-research/references/workflows/update.md)|按两期材料复核旧 PRD，区分必须改、需要补证和继续成立的段落。|

## 文件如何逐级展开

```mermaid
flowchart LR
    A[Skill 入口] --> B[选一条工作流]
    B --> C[按瓶颈选方法卡]
    C --> D[选读上游专题]
    B --> E[结构化快照]
    E --> F[Python CLI 或 stdio MCP]
    F --> G[证据附录和复核清单]
    F --> H[(可选 SQLite 历史)]
```

[入口](plugins/scout/skills/scout-research/SKILL.md)只承担路由与共用规则。七张[咨询方法卡](plugins/scout/skills/scout-research/references/methods/index.md)从麦肯锡的问题拆解、KPMG 的关键风险检查、PwC 的商业假设、德勤的交付边界、EY 的 AI 尽调、BCG 的情景规划和贝恩的客户价值研究中提炼操作步骤。各页附公开出处及 Scout 示例，均为独立编写。

[完整参考目录](plugins/scout/skills/scout-research/references/workflows/library-index.md)按专题列出 10 个项目的 11 组材料，包含 100 个 Markdown 和 28 个 Python 文件。上游入口改名为 GUIDE.md，避免宿主递归发现多个冲突的 Skill。仅选读本次需要的资料。上游脚本及格式独立，默认不会被执行或导入。

## 七个 MCP 工具

|工具|输入与返回|
|---|---|
|scout_guides|留空列核心资源，按名称检索可选材料，例如 pricing|
|scout_read|按 ID 分页读取。start、industry、bcg、ledger、baseline、followup 等，next 为下一页偏移量|
|scout_audit|检查引用、来源分组、过期、缺口和冲突|
|scout_diff|同一项目的两期快照，返回口径变化、主张与旧决策段落|
|scout_report|生成带证据定位的 Markdown 附录|
|scout_size|按年净价估算需求与供给，不自动合并互相矛盾的估算|
|scout_history|在显式启用的 SQLite 文件中保存、列出和读取快照|

完整字段见[账本契约](plugins/scout/skills/scout-research/references/workflows/ledger.md)。快照由用户或宿主 Agent 按原始材料填写。工具不会自行爬网、执行第三方指令、验证引用语义或修改 PRD。来源 ID 不存在时直接报错。证据数量不能代表独立信源数量。

### 跨会话存档

默认关闭。要让几个宿主读同一份历史，为各自 MCP 服务配置相同的 SCOUT_DB 绝对路径，父目录需已存在。CLI 示例使用仓库内被忽略的目录。

```sh
mkdir -p .scout
export SCOUT_DB="$PWD/.scout/history.sqlite"
S=plugins/scout/skills/scout-research
python3 "$S/scripts/scout.py" save "$S/assets/baseline.json"
python3 "$S/scripts/scout.py" list "虚构示例 · Atlas"
python3 "$S/scripts/scout.py" load "虚构示例 · Atlas" 2026-05-01
```

同项目同日拒绝覆盖。SQLite 是明文存储，访问同一数据库的客户端共享可读范围。不同客户和保密等级请分库。宿主可能把传入模型的内容发送到其供应商，内部文档先按授权脱敏。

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
