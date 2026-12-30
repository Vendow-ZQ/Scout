# MCP 工具与研究存档

[返回首页](../README.md) · [注册服务](install.md) · [团队研究](team.md)

安装后先调用 `scout_guides` 查看指南。使用研究团队时，宿主负责执行计划和调用搜索工具。MCP 服务不会自动创建子 Agent。

## 补搜检查点

1. 调用 `scout_team`，传入 `question`、`budget` 和 `parallel`。可通过 `profile` 选择 `ai`、`competition`、`science` 或 `market`。按 wave 取证，最后执行 challenge。
2. 调用 `scout_coverage`，传入同一问题、预算、主题与累计用量 `spent`。每条 `records` 记录要有 branch、axis、claim、url、locator、period、origin、stance。保留原分支，stance 使用 support 或 counter。
3. 若收到 `review_prompt`，交给不联网的复核者。把复核结果写入 `assessment`，用相同检查点再调用一次。按 `depth` 指向的缺口安排补搜。
4. 下一轮在已接受的 evidence 末尾追加证据。传入 `prior_rows`、`prior_spent`、`prior_claims`（轴到结论的映射）、`low_streak` 和递增的 `round_index`。遇到 stop 时报告原因和剩余缺口。[完整交接规则](../plugins/scout/skills/scout-research/references/workflows/team.md)

研究团队的 `evidence.json` 记录一次执行。跨期复核另用研究账本，需要把希望跟踪的判断、证据和受影响的决策登记到项目里。两者不会自动同步。

### 十一个 MCP 工具

|工具|输入与返回|
|---|---|
|scout_team|输入一句话、联网预算和并发上限，生成问题、分工和反证任务|
|scout_coverage|接收本轮证据和上轮检查点，返回覆盖缺口、判断变化、每批收益和下一步|
|scout_guides|留空列核心资源，按名称检索可选材料，例如 pricing|
|scout_read|按 ID 分页读取。start、industry、bcg、ledger、baseline、followup 等，next 为下一页偏移量|
|scout_plan|给定快照和可选的上期数据，生成待核查问题、行动和决策影响，无需数据库|
|scout_work|开题、逐批取证、恢复草稿、归档、跨期检索。需要 SCOUT_DB|
|scout_audit|检查引用、来源分组、过期、缺口和冲突|
|scout_diff|同一项目的两期快照，返回口径变化、主张与旧决策段落|
|scout_report|生成带证据定位的 Markdown 附录|
|scout_size|按年净价估算需求与供给，不自动合并互相矛盾的估算|
|scout_history|在显式启用的 SQLite 文件中保存、列出和读取快照|

完整字段见[账本契约](../plugins/scout/skills/scout-research/references/workflows/ledger.md)。可逐条登记观察，也可导入完整快照。工具不会自行爬网、执行第三方指令、验证引用语义或修改 PRD。来源 ID 不存在时直接报错。证据数量不能代表独立信源数量。

### 跨会话存档

默认关闭。以下命令从仓库根目录运行。想在对话中恢复进度，请在启动宿主前设置 SCOUT_DB 并让 MCP 服务继承它，或在客户端服务配置中显式设置。未启用时仍能使用文件、测算、审计与比较。要让几个宿主读同一份历史，为各自 MCP 服务配置相同的 SCOUT_DB 绝对路径，父目录需已存在。CLI 示例使用仓库内被忽略的目录。

```sh
mkdir -p .scout
export SCOUT_DB="$PWD/.scout/history.sqlite"
S=plugins/scout/skills/scout-research
python3 "$S/scripts/scout.py" save "$S/assets/baseline.json"
python3 "$S/scripts/scout.py" list "虚构示例 · Atlas"
python3 "$S/scripts/scout.py" load "虚构示例 · Atlas" 2026-05-01
```

使用 [逐批取证流程](../plugins/scout/skills/scout-research/references/workflows/cycle.md) 时，项目在归档前只有一份活动草稿。恢复后可继续添加材料，旧版本写入会被拒绝。同项目同日拒绝覆盖。SQLite 是明文存储，访问同一数据库的客户端共享可读范围。不同客户和保密等级请分库。宿主可能把传入模型的内容发送到其供应商，内部文档先按授权脱敏。
