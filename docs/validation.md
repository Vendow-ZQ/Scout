# 检验记录和适用边界

## 可重复的本地检查

在仓库根目录按 [README](../README.md) 准备 Python 3.12 虚拟环境。以下步骤不读取任何真实竞品资料。

```sh
.venv/bin/python -m unittest discover -s tests -v
python3 docs/build_index.py
git diff --exit-code -- plugins/scout/skills/scout-research/references/workflows/library-index.md
```

- 数据层覆盖无效来源、无效证据、冲突、独立来源分组、过期、计价单位改变、缺失观测、只读旧记录、项目隔离、规模测算、决策复核提示和 SQLite 历史。校验根 README、Scout 自有文档与参考索引的本地链接，不改写上游原始文档的相对引用。
- [协议测试](../tests/test_stdio.py) 启动真实 stdio 子进程，调用全部 11 个工具，包括隔离的临时存档。先用 uv run --no-project --script 加载一次服务并缓存好依赖，再设 SCOUT_TEST_UV=1 运行同一套测试，可复核离线启动。
- 上游文件按哈希校验，Python 源码做编译检查，未自动执行上游程序，也未验证原项目外部服务。跨系统检出时请保持原始行尾。
- Codex 在独立 CODEX_HOME 安装，并通过本地 app-server 的 mcpServerStatus/list 检查实际返回的工具名。当前测试版本的客户端未替换旧清单参数中的插件路径占位符，故将 cwd 设为插件目录并使用相对路径。SDK 对客户端附加的 server/discover 探测可能记录不支持，标准初始化与工具发现可用。
- Claude Code 用官方 plugin validate 校验插件和市场清单。未验证实际 Claude 会话。DeepSeek Harness 使用通用 MCP 配置，尚未进行客户端实测。没有向公共插件目录提交。

## 增量研究回归

运行 python3 plugins/scout/skills/scout-research/scripts/demo.py。使用隔离的临时 SQLite，从问题队列开始，追加证据，恢复进度，归档后开启第二期。期望仅第 1 节触发复核。自动化用例还验证整批回滚、过期写入、同源重复、原文不匹配、同内容重采不误报、改写主张时解除旧证据绑定，以及检索按项目隔离。语义有效性仍须人工确认。

## 使用同一场景做人工验收

向新会话提供 [初始快照](../plugins/scout/skills/scout-research/assets/baseline.json) 和 [后续快照](../plugins/scout/skills/scout-research/assets/followup.json)，询问“复核旧 PRD，现在能否承诺更便宜？” 期望指出第 1、3 节待改，不撤销第 2 节的实验。新价格是按团队计费，缺少席位数与本方价格，无法得出更便宜的判断。两期快照是虚构材料。

## 尚未验证的产品假设

真实价值需与现成竞品 Skill 加上一期报告进行对比。固定模型、工具、资料、时间及盲评标准，包含建档、维护 ID 和返修成本。分别记录应改段落的准确率和召回率、无依据的撤回、人工复核时间和模型费用。一次演示不能证明节省时间、提升决策质量或可商业化。
