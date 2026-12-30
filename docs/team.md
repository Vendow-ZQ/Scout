# 从一句话到研究团队

## 怎样使用

安装完整 Skill 后问“调研 2026 年 AI 行业趋势，找出 2027 年业务、产品、Agent、LLM 和 Infra 的机会”。Skill 引导支持委派的宿主调用 scout_team、按批次委派、最后调用 scout_coverage。仅接 MCP 的客户端可直接要求先调用 scout_team。宿主可能不执行委派，查看实际工具记录；需要明确的进程并发和时间上限时选下方本地命令。轻量包只提供方法。

使用已登录且支持实时搜索的本地 CLI，从仓库根目录选择一个入口。每个研究员会使用你的模型额度，材料与交接文本会发送给所选模型。仅使用允许提交的研究问题和资料。输出目录须为新路径。

```sh
S=plugins/scout/skills/scout-research/scripts
python3 "$S/codex_team.py" "调研2026年全球 AI 趋势与2027年机会" --out .scout/ai --budget 60 --parallel 3 --seconds 900
```

```sh
python3 plugins/scout/skills/scout-research/scripts/dsh_team.py "比较三款编程助手的定价与迁移成本" --out .scout/pricing --budget 36 --parallel 2
```

需 Python 3.10+。Codex 入口使用当前 CLI 默认模型或 --model。每分支一个独立只读进程，禁用嵌套子 Agent。DSH 使用已有 headless 配置，支持 --cli 指定可执行文件和 --patch 指定你信任的临时配置。桌面登录默认可能不会传给 headless，请参考[官方说明](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/bundle/headless/README.md)。--parallel 1 时 DSH 逐步恢复同一会话，Codex 串行执行独立进程。请按账号实际并发额度降低并发；平台限额与宿主权限优先。

## 分工与交接

[主题路由](../plugins/scout/skills/scout-research/scripts/team.py)用关键词选择竞品、科研、AI 产业或一般市场的预设问题和候选来源。宿主结合原题细化检索，自动选路有局限。可用 scout_team 的 profile 覆盖。确认优先级后再扩大预算。没有针对某个公司或行业建立私有索引。

|阶段|实际执行内容|应核对的文件|
|---|---|---|
|计划|按预算选择活跃分支、并发波次和暂缓任务|evidence.json 的 schedule|
|取证|独立查证，返回原始来源、时间、定位、主张、证据方向|分支目录的 result.json|
|反证|只看首轮主张与缺口，独立寻找相反证据和口径问题|challenge/result.json|
|审核|比对分支读取过的 URL，去重并记录未接受行；按视角和主题轴统计|evidence.json 的 trace、audit|
|合成|主编只接收审核后的证据和缺口，不另行搜索|report.md 和 final/result.json|

同源转述须使用原发布机构。每轴至少两条来自不同分支、不同 URL、不同机构的支持，以及一条反证，才没有结构缺口。这不保证两个来源独立、证据支持同一主张或语义正确。核对发布日期、数据期、单位、分母及流向。缺口保留在记录中。MCP 单独运行时只检查提交的记录和已报用量，不能独立证明打开了原文。

## 预算与失败

- --budget 是允许的联网工具批次数，范围 2–300。搜索可含多个词。Codex 以 CLI 的工具事件边界估算批次，另报页面事件。DSH 按 web_search 和 web_fetch 计次。约两成预留反证，分支配额不转借。超过限额时终止该进程，触发超限的请求可能已发出，不能保证实际账单封顶。
- --parallel 为并发上限 1–8。--seconds 为整轮墙钟上限，首轮和反证共享前 85%，其余留给合成。启动与退出可能有额外开销。限制作用于显式运行器，宿主自行按 Skill 委派时需由宿主管理。
- 分支失败或缺证时按现有材料降级。全无可接收证据不生成报告。CLI 读到的页面记录是 URL 级线索，Codex 用行数元数据，DSH 用至少 500 字符的 HTTP 成功正文估算。菜单、跳转和截断会影响匹配。不要把量表当成事实验证器。
- 模型调用量依赖分支和输出长度。Codex 的分支记录保留最终 usage，只有完整会话才能准确计量；DSH 的用量需从宿主会话统计。这里没有令牌或金额硬上限。不自动修改配置、安装新的模型或启用历史库。并行记录留在指定目录，分享前检查查询词及材料。

## 如何理解覆盖达标

[五组评测](team-eval.md)中自动团队用掉 60 批里的 33 批，五类证据齐全，但七家咨询机构只引用了 BCG。程序按计划执行一次反证并提交审核，剩余预算不会触发逐机构补搜。机构名单属于检索建议。需要逐项覆盖时，在题目中写明必查名单，并逐项核对最终引用与访问记录。
