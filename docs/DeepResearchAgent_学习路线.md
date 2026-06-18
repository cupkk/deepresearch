# DeepResearchAgent 复现与面试学习路线

## 1. 项目一句话定位

DeepResearchAgent 是一个面向 LLM agent 的协议化运行时：它把 prompt、agent、tool、environment、memory、version、optimizer 都当作可注册、可追踪、可版本化的资源，并在此基础上实现一个能循环思考、调用工具、记录轨迹、后续自进化的 agent 系统。

对多模态大模型实习岗位来说，这个项目可以作为“agent runtime + tool use + context engineering + 多 provider 模型接入 + 可追踪实验系统”的简历项目，而不只是“调 API 做聊天机器人”。

## 2. 先跑通的最小复现路线

当前工作区：`D:\github\deepresearch`

已完成：

- 官方源码已导入当前仓库，分支为 `codex/deepresearchagent-study`。
- 本地论文目录已建立：`D:\github\deepresearch\papers`
- 已下载论文：
  - `D:\github\deepresearch\papers\2604.15034.pdf`：Autogenesis: A Self-Evolving Agent Protocol
  - `D:\github\deepresearch\papers\2506.12508.pdf`：AgentOrchestra: Orchestrating Multi-Agent Intelligence with the Tool-Environment-Agent(TEA) Protocol
- 本地虚拟环境为 `D:\github\deepresearch\.venv`
- 已验证 manager 初始化链路可以完成，不需要实际调用模型 API。

推荐复现命令：

```powershell
cd D:\github\deepresearch
copy .env.template .env
# 在 .env 里填写 OPENROUTER_API_KEY 或你要使用的 provider key
.\.venv\Scripts\python.exe examples\run_tool_calling_agent.py --config configs\tool_calling_agent.py --cfg-options model_name=openrouter/gemini-2.5-flash
```

说明：

- `configs/tool_calling_agent.py` 默认模型是 `openrouter/gemini-3-flash-preview`，账号不一定能访问；复现阶段建议用 `--cfg-options model_name=...` 显式覆盖成你可用的模型。
- 如果没有 API key，先不要跑完整 agent；可以只跑初始化验证，确认源码依赖和注册链路没有问题。

## 3. 核心运行链路

最重要的主线是：

```text
examples/run_tool_calling_agent.py
  -> config.initialize(...)
  -> model_manager / prompt_manager / memory_manager 初始化
  -> tcp 初始化 tools
  -> scp 初始化 skills
  -> ecp 初始化 environments
  -> acp 初始化 agents
  -> acp(name="tool_calling", input={task, files}, ctx=...)
  -> ToolCallingAgent.__call__()
  -> Agent._get_messages()
  -> model_manager(..., response_format=ThinkOutput)
  -> ToolCallingAgent._think_and_tool()
  -> 按 action.type 分发到 TCP tool 或 SCP skill
  -> 写入 memory 和 tracer
  -> 下一轮重新拼装上下文
```

可以把它理解为一个闭环：

1. 读取任务、历史、todo、环境状态、工具说明。
2. 把这些内容填进 prompt。
3. LLM 输出结构化 `ThinkOutput`。
4. Python 运行时解析 `actions`。
5. 执行工具或 skill。
6. 把结果写入 memory/tracer。
7. 继续下一步，直到调用 `done` 或达到 `max_steps`。

## 4. 必读源码顺序

建议按这个顺序读，不要一上来钻 600 多个 Python 文件。

1. `D:\github\deepresearch\examples\run_tool_calling_agent.py`
   - 看初始化顺序。
   - 理解为什么先 config，再 manager/server，最后 acp。

2. `D:\github\deepresearch\configs\tool_calling_agent.py`
   - 看本次复现加载了哪些 agent、tool、env、memory。
   - 注意 `model_name`、`tool_names`、`env_names`、`memory_names`。

3. `D:\github\deepresearch\src\agent\tool_calling_agent.py`
   - 看 agent 主循环。
   - 重点看 `_think_and_tool()` 如何把 LLM 的 actions 变成真实工具调用。

4. `D:\github\deepresearch\src\agent\types.py`
   - 看 `ThinkOutput` 和 `ActionInputArgs`。
   - 这是“结构化输出驱动工具调用”的核心 schema。

5. `D:\github\deepresearch\src\prompt\template\tool_calling.py`
   - 看 system prompt 如何约束模型输出 JSON。
   - 理解 `<agent_context>`、`<environment_context>`、`<tool_context>`、`<skill_context>` 的作用。

6. `D:\github\deepresearch\src\tool\context.py`
   - 看工具注册、build、contract、版本化、调用入口。
   - 这部分体现工程架构能力。

7. `D:\github\deepresearch\src\model\manager.py`
   - 看多 provider 模型接入。
   - 理解为什么上层 agent 可以统一调用 OpenAI/OpenRouter/Anthropic/Google。

## 5. 关键概念解释

### ACP / TCP / ECP / SCP

- ACP：Agent Context Protocol，统一管理和调用 agent。
- TCP：Tool Context Protocol，统一注册、描述、版本化和调用工具。
- ECP：Environment Context Protocol，统一提供外部环境状态和环境动作。
- SCP：Skill Context Protocol，统一管理可复用 skill。

面试时可以这样说：

> 这个项目把 agent 系统拆成 agent、tool、environment、skill 等协议层资源。agent 不直接依赖某个工具类，而是通过 TCP/SCP/ECP 读取 contract 和状态，再由统一 server 分发调用。这样做的好处是可插拔、可追踪、可版本化，也方便后续自进化。

### 为什么不是 native function calling

在 `ToolCallingAgent` 主线里，项目不是直接把 tools 传给 OpenAI native function calling。它要求模型输出符合 `ThinkOutput` 的 JSON：

- `thinking`
- `evaluation_previous_goal`
- `memory`
- `next_goal`
- `actions`

然后 Python 代码解析 `actions`，再手动分发：

- `type="tool"` -> `tcp(...)`
- `type="skill"` -> `scp(...)`
- `name="done"` -> 停止循环

这让项目可以跨 provider 复用同一套工具协议，也更容易记录和优化每一步轨迹。

### RSPL 和 SEPL 怎么理解

README 里提到：

- RSPL：Resource Substrate Protocol Layer，把 prompt、agent、tool、environment、memory 建模为带状态、生命周期和版本的资源。
- SEPL：Self Evolution Protocol Layer，定义 propose、assess、commit、rollback 这类自进化闭环接口。

当前最小复现主要覆盖 RSPL 的运行时部分：注册资源、生成 contract、调用资源、记录版本和轨迹。SEPL 更偏后续 optimizer、自进化实验部分，可以等 tool-calling 主线跑熟后再读。

## 6. 面试高频追问

### Q1：这个项目和普通 LangChain agent 有什么区别？

普通 agent 框架通常强调 chain/tool 调度；DeepResearchAgent 更强调协议化资源管理。它把 agent、tool、environment、memory、prompt 都抽象成可注册、可持久化、可版本化对象，并且有 tracer 和 version manager 记录运行轨迹。

### Q2：LLM 输出不合法 JSON 怎么办？

这条主线依赖 `response_format=ThinkOutput` 和底层 client 的结构化输出解析。如果解析失败，`_think_and_tool()` 会捕获异常并记录错误。工程上可以继续增强：增加 retry、JSON repair、fallback prompt 或降低一次输出动作数量。

### Q3：为什么要有 environment，而不是都做成 tool？

tool 是“动作能力”，environment 是“外部世界状态”。例如文件系统、浏览器、移动端、交易环境都有持续状态。agent 每一步需要读取状态，再决定下一步动作。如果都塞进 tool，会丢失环境状态建模和状态 contract。

### Q4：memory 在这里解决什么问题？

memory 把每一步的 task start、tool step、task end 变成可回看的历史、summary 和 insight。长任务里 agent 不能只靠当前 prompt 猜测进度，需要把上一步结果、失败原因和下一步目标写回上下文。

### Q5：多模态相关性在哪里？

当前最小复现偏文本工具调用，但架构已经支持多模态环境输入：

- `environment_context` 可以带 screenshot 路径。
- message 类型和 model manager 支持 vision/audio/transcription/embedding 类模型。
- browser/mobile/operator 环境是扩展方向。

面试时不要夸大成“训练了多模态大模型”，应该说“复现并理解了一个可接入多模态环境状态的 agent runtime，重点掌握工具调用、上下文组织和多 provider 模型调度”。

## 7. 简历表述草稿

可以写成：

> 复现并剖析 SkyworkAI DeepResearchAgent：基于官方源码搭建 Windows 本地运行环境，梳理 ACP/TCP/ECP/SCP 协议化 agent runtime，完成 tool-calling agent 最小链路初始化验证；重点分析结构化 `ThinkOutput` 驱动的手动工具调度、tool contract 生成、memory/tracer 轨迹记录与多 provider LLM 接入机制，并针对 Windows optional dependency 问题实现按配置懒加载，提升最小复现稳定性。

更偏多模态岗位可以写成：

> 基于 DeepResearchAgent 复现可接入多模态环境状态的 LLM agent 框架，理解 agent 如何将任务、历史、工具说明、环境截图/状态拼装为上下文，并通过结构化输出调度工具、skill 和环境接口，为后续 browser/mobile/VLM agent 扩展打基础。

## 8. 下一阶段建议

1. 先用真实 API key 跑通一个简单任务，让 agent 至少调用一次 `todo`、`bash` 或 `done`。
2. 查看 `workdir/tool_calling_agent/tracer.json`，把每一步 actions 和结果画成流程图。
3. 读 `src/environment/file_system_environment.py`，理解 environment 状态怎么进入 prompt。
4. 读 `src/tool/default_tools/done.py`、`src/tool/workflow_tools/todo.py`、`src/tool/default_tools/bash.py`，理解工具接口怎么写。
5. 再扩展到 browser/mobile 环境，补多模态截图输入和 VLM 推理链路。
