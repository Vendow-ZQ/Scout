# Scout 安装指南

[返回首页](../README.md) · [团队运行与预算](team.md)

除 Claude Code 远程市场安装和办公端下载外，先在终端取得仓库。

```sh
git clone https://github.com/Vendow-ZQ/Scout.git
cd Scout
```

宿主负责搜索、浏览器、模型推理和文件访问。Scout 的原生工具只在本地处理传入的数据。MCP 需要 [uv](https://docs.astral.sh/uv/) 和 Python 3.10+，首次启动会解析并安装 MCP SDK 依赖。离线使用可只复制 Skill 或预装依赖。用户需自行提供所用宿主、模型或付费数据服务的访问权限。

### 十个平台怎么选

从仓库根目录运行下列命令。**完整 Skill** 包含全部参考库与 Python CLI；**轻量包**保留七条流程、七张方法卡和 Markdown 表格，通过宿主研究和人工复核，不含上游脚本、Python、MCP 或 SQLite。Claude 指 Claude Code，Pi 指 Pi Coding Agent。

|宿主|交付路径|验证范围|
|---|---|---|
|Codex|原生插件与本地 MCP，见下方安装|隔离安装、工具发现及 CLI 团队实测|
|Claude Code|原生插件与本地 MCP|官方清单校验|
|Antigravity|原生插件与本地 MCP|agy 严格校验|
|Pi|项目级完整 Skill 与 CLI|目录安装测试|
|OpenCode|项目级完整 Skill，可选本地 MCP|目录和配置生成测试|
|TRAE IDE|项目级完整 Skill 与 CLI|目录安装测试|
|DeepSeek Harness|本地 stdio MCP、headless 执行器|协议测试，联网团队评测因并发和余额限制未完成|
|WorkBuddy|[下载轻量 Skill 包](../packages/scout-workbuddy.zip)|归档、入口和链接检查|
|豆包工作 DoubaoWork|[下载标准插件工程包](../packages/scout-doubaowork.zip)，仅含轻量 Skill|工程结构检查，未上传|
|千问办公 Qwen Work|[下载轻量 Skill 文件包](../packages/scout-qwenwork.zip)|归档、入口和链接检查|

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

运行 `python3 adapters/build.py deepseek` 可生成 dist/deepseek/mcp.json，使用其中的命令与参数在 MCP 设置里添加本地 stdio 服务。把示例路径换成克隆位置。本地执行器另见[团队指南](team.md)。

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

先让 Agent 调用 `scout_read(guide="start")`，再按需取方法页。若客户端允许加载本地 Skill，可以单独指向 [scout-research](../plugins/scout/skills/scout-research) 整个目录。不要只复制 SKILL.md。已用插件注册同名服务时跳过手动配置。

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
- [豆包工作](https://open.doubao.com/document/plugin-docs-center/build/mcp-server-development/plugin-development-spec) 解压后得到 plugin.json 和 skills/。使用[豆包开发 CLI](https://open.doubao.com/document/plugin-docs-center/build/prepare-dev-env-dbx-cli)执行 `dbx init scout-research --source personal`，把解压后的 skills 目录放入新工程，参考随包清单核对名称和版本，保留 CLI 生成的绑定文件。确认内容后在工程根目录执行 `dbx upload` 将个人插件上传至自己的账号。此 ZIP 用于创建工程，桌面端无法直接导入。未配置远程 MCP。

### 构建和验收

```sh
python3 adapters/build.py all --out dist/release
```

只用标准库。也可将 all 替换为 pi、trae、opencode、antigravity、deepseek、codex、claude、doubaowork、workbuddy 或 qwenwork。默认输出到 dist，目标子目录必须不存在。OpenCode 与 DeepSeek 配置引用当前克隆的绝对路径，移动仓库或换机后需重新生成。Codex 与 Claude 的市场安装直接使用源码仓库。

**试用问题**　“用 Scout 复核旧建议。上月竞品每席每月 20 美元，现在每团队每月 20 美元。能否断言降价？还缺什么证据？” 应指出计费单位变化并要求核对团队席位、最低购买量与额外收费。完整版再用两期样例运行 diff，轻量版不要声称执行了程序。
