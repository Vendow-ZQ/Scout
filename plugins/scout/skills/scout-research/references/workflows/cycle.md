# 从研究问题到下次复查

在原有流程中按需使用。先拿到保存许可并配置 SCOUT_DB，再调用 scout_work。没有数据库时，保留用户允许的 JSON 文件，使用 scout_plan 或 python3 scripts/scout.py plan snapshot.json 生成待查清单。纯方法模式直接给出表格，不能声称已经存档。

## 逐步运行

下列每个 JSON 都可直接作为 scout_work 参数，或另存文件后执行 python3 scripts/scout.py work 请求.json。使用虚构项目，操作前确认演示不会接触生产库。完整的自动演示见 [demo.py](../../scripts/demo.py)。

**1. 接续或开题。** 先 resume。若没有历史，按研究目标拆成可验证陈述，给关键问题稳定 ID。若有历史，start 选择较晚截止日，自动带入最近归档，可不传 changes。继承只代表上期记录，需核查本期是否仍成立。

```json
{"project":"试验","action":"start","as_of":"2026-06-01","changes":{"claims":[{"id":"C1","text":"产品 A 免费版允许恢复","question":"免费版能恢复任务吗？","min_origins":1}],"decisions":[{"id":"D1","document":"PRD","section":"2","action":"不再宣传独家","depends":["C1"]}]}}
```

**2. 跟随 next 取证。** 使用宿主获授权的检索工具。先看涉及已登记决策的缺口，再看冲突、过期、来源不足和未核对原文。next 是建议，不要循环重试同一条无可得资料的任务。必要时转入访谈或实测。每取得一批材料就 record，不用从头组装全量快照。

```json
{"project":"试验","action":"record","as_of":"2026-06-01","revision":1,"changes":{"observations":[{"claim":"C1","relation":"support","origin":"A 产品团队","location":"https://example.org/pricing","observed":"2026-06-01","locator":"套餐表第2行","excerpt":"免费版可恢复","content":"套餐表：免费版可恢复，最多一次。"}]}}
```

content 是可选的已授权原文上下文，会随快照明文保存。不要把摘录复制成原文来冒充验证。检查仅忽略连续空白，不能识别否定、遗漏限定条件或原文真伪。上例还必须补写“最多一次”。来源组 origin 由研究者判定。重新采集同一来源组、地址、位置和摘录时更新活动引用，不因编号变化要求重审。不同地址的同源转述仍需检查。

**3. 处理冲突并恢复。** 返回 added 中的来源和证据 ID 可用于后续补丁。每次 record 以最新 revision 和本期日期提交，失败时本批全部回滚。用 resume 取回版本、证据、queue 和 delta。changes 可按 ID 局部更新 claims、decisions、metrics；数组整体替换。修改主张文本会先清空旧支持、反驳和指标，需重绑。旧摘录仍保留，不能改写。证据字段见[账本契约](ledger.md)。

```json
{"project":"试验","action":"resume"}
```

**4. 交付。** 对照新旧材料，核实来源适用期。先用 scout_report(snapshot) 生成附录，再在正文中解释待改、保留与无法判断的段落。next 为空也要独立核验语义。finish 保存带缺口的研究，不等于审核通过。项目有草稿时，直接 save 被拒绝；同日只能归档一次。

```json
{"project":"试验","action":"finish","as_of":"2026-06-01","revision":2}
```

**5. 下期复用。** search 在同项目已归档记录的字段和内容中做子串搜索，最多返回最近 50 个匹配位置。用 scout_history 的 load 按日期回看原始材料。版本较多时优先指定更具体的关键词。草稿未开启前 resume 返回最近归档。

```json
{"project":"试验","action":"search","query":"免费版"}
```
