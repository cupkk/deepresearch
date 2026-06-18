# DeepResearchAgent 项目掌握手册

> 目标：把这个项目讲成你参与过的课题组项目，而不是“我看过一个开源仓库”。本文按“项目背景 -> 整体流程 -> 源码逻辑 -> 底层原理 -> 面试题库 -> 简历表述”组织，方便你复习和应对面试追问。

## 0. 你应该怎么概括这个项目

一句话版本：

> 我参与的是一个面向 LLM agent 的协议化运行时系统，核心目标是把 agent、tool、environment、memory、prompt 等资源统一注册、统一调度、统一追踪和版本化，让大模型可以在长任务中循环感知环境、规划动作、调用工具、记录轨迹，并为后续自进化优化提供基础。

更口语化版本：

> 传统 agent 很容易写成一堆 glue code：模型输出一段文本，开发者手动解析，再调用工具。我们这个项目做的是把这些部分协议化：工具怎么描述、环境状态怎么进入上下文、模型输出怎么变成动作、动作结果怎么写回记忆和 trace，都有统一接口。

你在面试里要反复抓住 5 个关键词：

- 协议化资源：agent、tool、environment、memory、prompt 都是注册资源。
- 结构化输出：模型输出 `ThinkOutput`，不是随便聊天。
- 手动工具调度：Python runtime 解析 `actions`，再分发到 TCP/SCP。
- 状态闭环：每一步都读取环境、历史和 todo，再执行动作。
- 可追踪可版本化：trace、memory、version 让 agent 行为可复盘、可优化。

## 1. 任务背景

### 1.1 为什么要做这个项目

LLM agent 要解决复杂任务时，通常会遇到几个问题：

1. 工具很多，但没有统一描述规范，模型容易乱调用。
2. 环境有状态，比如浏览器、文件系统、移动端界面，但普通 tool 只像一次性函数。
3. 长任务需要记忆，否则模型下一轮可能忘记前面做过什么。
4. prompt、tool、agent 都会迭代，如果没有版本记录，很难复盘哪次改动导致效果变化。
5. 不同模型 provider 的接口不一样，业务层如果直接依赖 SDK，会很难迁移。

DeepResearchAgent 的设计就是为了解决这些问题：它不是单个 agent，而是一个 agent runtime。

### 1.2 项目要解决的核心问题

```mermaid
flowchart LR
    A["复杂任务"] --> B["需要规划"]
    A --> C["需要工具"]
    A --> D["需要环境状态"]
    A --> E["需要长期记忆"]
    A --> F["需要可追踪"]

    B --> G["Agent"]
    C --> H["Tool / TCP"]
    D --> I["Environment / ECP"]
    E --> J["Memory"]
    F --> K["Tracer + Version"]

    G --> L["协议化 Agent Runtime"]
    H --> L
    I --> L
    J --> L
    K --> L
```

面试时可以说：

> 我们的目标不是单纯让模型回答问题，而是搭一个可扩展的 agent 运行框架。它能把复杂任务拆成多步，每一步都基于当前上下文做决策，再调用工具或环境接口，并把结果写回历史。

## 2. 整体架构

### 2.1 四个核心协议

```mermaid
flowchart TB
    User["用户任务"] --> ACP["ACP: Agent Context Protocol"]
    ACP --> Agent["ToolCallingAgent"]

    Agent --> TCP["TCP: Tool Context Protocol"]
    Agent --> ECP["ECP: Environment Context Protocol"]
    Agent --> SCP["SCP: Skill Context Protocol"]
    Agent --> Memory["Memory Manager"]
    Agent --> Model["Model Manager"]

    TCP --> Tools["bash / todo / done / skill_generator"]
    ECP --> Envs["file_system / browser / mobile"]
    SCP --> Skills["SKILL.md 工作流"]
    Model --> Providers["OpenAI / OpenRouter / Anthropic / Google"]
```

这四个缩写要背熟：

- ACP：统一管理和调用 agent。
- TCP：统一注册、描述、版本化和调用 tool。
- ECP：统一管理 environment 状态和环境动作。
- SCP：统一管理 skill，也就是更高层的可复用工作流。

### 2.2 RSPL 和 SEPL

README 中提到两层思想：

- RSPL：Resource Substrate Protocol Layer，资源基底协议层。
- SEPL：Self Evolution Protocol Layer，自进化协议层。

你可以这样理解：

```mermaid
flowchart TB
    subgraph RSPL["RSPL: 资源怎么被管理"]
        P["Prompt"]
        A["Agent"]
        T["Tool"]
        E["Environment"]
        M["Memory"]
        V["Version"]
    end

    subgraph SEPL["SEPL: 资源怎么被改进"]
        Propose["Propose: 提出改动"]
        Assess["Assess: 评估效果"]
        Commit["Commit: 提交新版本"]
        Rollback["Rollback: 回滚"]
    end

    RSPL --> SEPL
```

浅显解释：

- RSPL 解决“东西怎么放、怎么找、怎么调、怎么记录版本”。
- SEPL 解决“这些东西怎么根据反馈自动变好”。

当前我们最需要掌握的是 RSPL，因为 tool-calling agent 主线主要体现资源注册、上下文拼装、工具调用、trace 记录。

## 3. 一次任务的完整运行流程

### 3.1 从用户任务到工具调用

```mermaid
sequenceDiagram
    participant U as User
    participant Entry as run_tool_calling_agent.py
    participant ACP as ACP Server
    participant Agent as ToolCallingAgent
    participant Prompt as PromptManager
    participant Model as ModelManager
    participant TCP as TCP Server
    participant ECP as ECP Server
    participant Mem as Memory/Tracer

    U->>Entry: 输入 task
    Entry->>ACP: acp(name="tool_calling", input, ctx)
    ACP->>Agent: 调用 ToolCallingAgent.__call__
    Agent->>ECP: 读取 environment state
    Agent->>TCP: 读取 tool contract
    Agent->>Mem: 读取历史 memory/todo
    Agent->>Prompt: 拼装 system + agent message
    Prompt-->>Agent: messages
    Agent->>Model: response_format=ThinkOutput
    Model-->>Agent: thinking + actions
    Agent->>TCP: 执行 action
    TCP-->>Agent: ToolResponse
    Agent->>Mem: 写入 TOOL_STEP + tracer
    Agent->>Agent: 如果不是 done，进入下一轮
```

### 3.2 每轮循环做了什么

```mermaid
flowchart TD
    Start["开始一轮 step"] --> Ctx["拼装上下文"]
    Ctx --> LLM["LLM 输出 ThinkOutput"]
    LLM --> Parse["解析 actions"]
    Parse --> Route{"action.type?"}
    Route -->|"tool"| TCP["调用 TCP tool"]
    Route -->|"skill"| SCP["调用 SCP skill"]
    TCP --> Result["得到执行结果"]
    SCP --> Result
    Result --> Record["写 memory + tracer"]
    Record --> Done{"是否调用 done?"}
    Done -->|"是"| End["任务结束"]
    Done -->|"否"| Ctx
```

你要能说清楚：

- agent 不是一次性回答，而是循环执行。
- 每轮都重新拼上下文，因为环境和历史会变。
- `done` 是结束信号，不是普通工具。

## 4. 源码逻辑详解

### 4.1 入口文件：`examples/run_tool_calling_agent.py`

它做的是初始化所有 manager/server，然后通过 ACP 调用 agent。

核心顺序：

```text
config.initialize
logger.initialize
model_manager.initialize
prompt_manager.initialize
memory_manager.initialize
tcp.initialize
scp.initialize
ecp.initialize
acp.initialize
version_manager.initialize
acp(name="tool_calling", input={task, files}, ctx=ctx)
```

为什么顺序重要：

- config 决定加载哪些 agent/tool/env/memory。
- tool/env/agent 必须先注册，后面 agent 才能调用。
- version manager 放在资源初始化后，可以记录当前资源版本。

### 4.2 Agent 主逻辑：`src/agent/tool_calling_agent.py`

核心函数是 `_think_and_tool()`。

伪代码：

```python
think_output = await model_manager(
    model=self.model_name,
    messages=messages,
    response_format=ThinkOutput,
)

for action in think_output.actions:
    if action.type == "skill":
        response = await scp(name=action.name, input=args, ctx=ctx)
    else:
        response = await tcp(name=action.name, input=args, ctx=ctx)

    if action.name == "done":
        break
```

你要记住这里的关键点：

- LLM 输出的是结构化对象 `ThinkOutput`。
- Python 代码再执行工具，不是模型自己执行工具。
- `action.type` 决定走 TCP 还是 SCP。
- `done` 决定循环是否结束。

### 4.3 结构化输出：`src/agent/types.py`

`ThinkOutput` 包含：

- `thinking`：当前推理。
- `evaluation_previous_goal`：对上一步的评价。
- `memory`：本轮要记住的信息。
- `next_goal`：下一步目标。
- `actions`：要执行的工具或 skill 列表。

```mermaid
classDiagram
    class ThinkOutput {
        string thinking
        string evaluation_previous_goal
        string memory
        string next_goal
        List~ActionInputArgs~ actions
    }

    class ActionInputArgs {
        string type
        string name
        string args
    }

    ThinkOutput --> ActionInputArgs
```

为什么 `args` 是字符串？

因为 prompt 里要求模型输出 JSON 字符串，运行时再用 `parse_tool_args` 转成 Python dict。这样 prompt 层和执行层边界更清晰。

### 4.4 Prompt 模板：`src/prompt/template/tool_calling.py`

prompt 分两部分：

- system prompt：稳定规则，比如必须输出 JSON、能用哪些上下文。
- agent message：动态上下文，比如当前任务、环境状态、工具列表、历史记忆。

```mermaid
flowchart LR
    A["system prompt: 规则"] --> C["messages"]
    B["agent message: 动态上下文"] --> C
    C --> D["LLM"]
    D --> E["ThinkOutput JSON"]
```

这就是 context engineering：

> 不是简单问模型“你下一步做什么”，而是把任务、历史、环境、工具 contract 和输出格式一起组织好，让模型在一个受约束的空间里做决策。

### 4.5 工具管理：`src/tool/context.py`

`ToolContextManager` 负责：

- 从 registry 加载工具类。
- 根据 config 过滤工具。
- build 工具实例。
- 生成 tool contract。
- 统一调用工具。
- 记录工具版本。

```mermaid
flowchart TB
    Config["config.tool_names"] --> Import["按配置 import 工具模块"]
    Import --> Registry["TOOL registry"]
    Registry --> ToolConfig["生成 ToolConfig"]
    ToolConfig --> Build["build 实例"]
    Build --> Contract["生成 contract.md"]
    Contract --> Prompt["进入 tool_context"]
    Build --> Call["tcp(name,input,ctx) 调用"]
```

面试重点：

> tool 不只是 Python 函数。它有 name、description、args schema、version、source code、instance 和 contract。模型看到的是 contract，运行时执行的是 instance。

### 4.6 模型管理：`src/model/manager.py`

`ModelManager` 把不同 provider 统一成一个调用接口：

```python
await model_manager(
    model="openrouter/gemini-2.5-flash",
    messages=messages,
    response_format=ThinkOutput,
)
```

它内部再根据 provider/model_type 选择不同 client：

- OpenAI chat/completions
- OpenAI responses
- OpenRouter chat/completions
- Anthropic
- Google Gemini
- transcription
- embedding

为什么重要：

> agent 层不用关心底层 SDK 差异，只要传统一的 messages 和 response_format。

### 4.7 Environment：`file_system_environment.py`

Environment 和 Tool 的区别：

- Tool：一次性动作，比如 bash、done、todo。
- Environment：有状态的外部世界，比如文件系统、浏览器、移动端。

文件系统环境的 `get_state()` 会把目录树描述写进 `<environment_context>`，让模型知道当前环境里有什么。

```mermaid
flowchart LR
    FS["FileSystemEnvironment"] --> State["get_state()"]
    State --> Tree["目录树摘要"]
    Tree --> EnvCtx["environment_context"]
    EnvCtx --> Prompt["进入下一轮 prompt"]
```

多模态扩展时，browser/mobile environment 可以把 screenshot 路径也放进 environment_context。

## 5. 底层理论和数学原理

这个项目不是训练大模型，数学重点不是梯度推导，而是 agent decision process、结构化输出、检索相似度、版本优化闭环。

### 5.1 Agent 可以抽象成 MDP

一次 agent 运行可以看成马尔可夫决策过程：

```text
state s_t = 当前任务 + 历史 memory + 环境状态 + 工具 contract
action a_t = 模型选择的 tool/skill 调用
transition = 工具执行后环境和 memory 改变
reward/feedback = 工具结果、任务完成情况、人类评价或自动评估
```

公式化：

```text
a_t ~ pi_theta(a | s_t)
s_{t+1} = T(s_t, a_t)
```

浅显解释：

- `s_t` 是“当前局面”。
- `a_t` 是“下一步做什么”。
- LLM 就是策略函数 `pi_theta`。
- 工具执行会改变环境，所以得到新状态 `s_{t+1}`。

### 5.2 ReAct 思想

DeepResearchAgent 的 tool-calling 主线和 ReAct 思想很接近：

```text
Reason -> Act -> Observe -> Reason -> Act -> Observe ...
```

对应到代码：

- Reason：`thinking`
- Act：`actions`
- Observe：`ToolResponse` / `environment state`
- Memory：写入 memory/tracer，下一轮继续用

### 5.3 结构化输出约束

LLM 原始输出空间非常大，容易乱说。项目用 `ThinkOutput` 把输出空间缩小：

```text
free-form text
    ↓ schema constraint
ThinkOutput {
  thinking,
  evaluation_previous_goal,
  memory,
  next_goal,
  actions
}
```

这相当于给模型一个语法约束，使它的输出更容易被程序解析和执行。

### 5.4 Tool selection 本质

模型选择工具可以理解为：

```text
给定上下文 x 和工具集合 T = {t1, t2, ..., tn}
选择最合适的 action = (tool_name, args)
```

模型不是通过传统分类器显式算概率，而是通过 prompt 中的 tool contract 理解每个工具的用途，然后生成动作。

面试回答：

> 这里的 tool selection 不是单独训练一个工具分类模型，而是通过 context engineering 把工具描述注入 prompt，让 LLM 根据语义选择工具。工程上再用 schema 校验和运行时分发保证可执行。

### 5.5 FAISS / embedding 检索原理

`ToolContextManager` 中有 FAISS service，用于相似资源检索。基本思想：

1. 把 tool 描述转成向量 `v_tool`。
2. 把查询转成向量 `v_query`。
3. 用相似度找最相关工具。

常见余弦相似度：

```text
cos(q, d) = (q · d) / (||q|| ||d||)
```

浅显解释：

> 文本相似就意味着向量方向接近。FAISS 做的是快速近邻搜索，让系统能从大量工具或资源里找最相关的几个。

### 5.6 Self-evolution 闭环

自进化可以抽象为：

```text
artifact_v = 当前 prompt/tool/agent 版本
trajectory = 本次运行轨迹
feedback = 成功/失败/评分/人类评价
artifact_{v+1} = optimizer(artifact_v, trajectory, feedback)
```

```mermaid
flowchart LR
    A["当前版本 v"] --> B["运行任务"]
    B --> C["收集 trajectory"]
    C --> D["评估 feedback"]
    D --> E["optimizer 生成改进"]
    E --> F["版本 v+1"]
    F --> B
```

项目中的 version manager 和 tracer 就是为了支撑这个闭环。

## 6. 你需要掌握的八股知识点

### 6.1 Agent 基础

你要能解释：

- 什么是 LLM agent？
- agent 和普通 chatbot 的区别？
- tool calling 是什么？
- ReAct 是什么？
- planning、memory、reflection 分别解决什么问题？

标准回答：

> LLM agent 是把大模型从“文本生成器”扩展成“任务执行器”的系统。它不仅回答问题，还能基于上下文规划下一步、调用外部工具、观察工具结果，并继续迭代。普通 chatbot 多数是一轮输入输出，而 agent 是多轮状态闭环。

### 6.2 Tool calling

必须会讲：

- 工具描述怎么给模型？
- 模型怎么选择工具？
- 工具参数怎么校验？
- 工具失败怎么办？
- 如何避免模型幻觉工具？

标准回答：

> 工具通过 contract 暴露给模型，包括工具名、描述和参数 schema。模型输出结构化 action，运行时校验工具名和参数，再调用真实工具。如果工具不存在或参数错误，runtime 返回失败信息，下一轮 prompt 会带着失败结果继续修正。为了避免幻觉工具，prompt 里明确要求只能使用 available_tools，代码层也会检查注册表。

### 6.3 Memory

必须会讲：

- short-term memory 和 long-term memory 区别？
- 为什么长任务需要 memory？
- memory 写什么？
- memory 怎么进入下一轮 prompt？

标准回答：

> memory 解决长任务上下文断裂问题。短期 memory 记录最近几步的动作和结果，长期 memory 可以保存总结和 insight。项目里每个 tool step 会写入事件，包括 thinking、上一步评价、memory、next_goal 和 actions，下一轮 `_get_agent_context()` 再把这些事件组织成 `<agent_history>` 放回 prompt。

### 6.4 Environment

必须会讲：

- 为什么 environment 不等于 tool？
- browser/mobile/file_system 为什么适合做 environment？
- 多模态环境怎么接入？

标准回答：

> tool 更像一次性函数，environment 更像有状态世界。比如浏览器当前页面、移动端截图、文件系统目录结构都会随动作变化。agent 每一步要先观察环境状态，再决定动作。多模态场景中，environment 可以把截图路径、视觉描述等放进 environment_context，再由支持 vision 的模型处理。

### 6.5 Structured output

必须会讲：

- 为什么要结构化输出？
- Pydantic schema 有什么作用？
- 和 native function calling 的区别？

标准回答：

> 结构化输出让模型的结果可解析、可校验、可执行。Pydantic schema 定义了模型必须输出哪些字段，代码可以直接拿到 parsed model。native function calling 是 provider 提供的工具调用协议；本项目用自定义 `ThinkOutput` 手动调度工具，好处是跨 provider 更统一，也方便记录 thinking、memory、next_goal 等中间状态。

### 6.6 Versioning / Tracing

必须会讲：

- 为什么 agent 系统需要 trace？
- 为什么 prompt/tool 要版本化？
- trace 对 debug 有什么帮助？

标准回答：

> agent 失败时，只看最终答案不够，需要知道每一步看到了什么、想了什么、调了什么工具、工具返回什么。tracer 记录完整轨迹，方便 debug 和复盘。prompt、tool、agent 版本化可以定位是哪次改动影响了效果，也为自进化里的 commit/rollback 提供基础。

### 6.7 多模态岗位相关

必须会讲：

- 项目和多模态有什么关系？
- 如果要扩展到 VLM/browser/mobile，你会怎么做？

标准回答：

> 当前最小主线是文本工具调用，但架构支持多模态扩展。environment_context 已经支持截图路径，model manager 也记录了 supports_vision，browser/mobile/operator 环境可以把页面截图或移动端截图作为观察输入。扩展时我会让 environment 输出截图和结构化 UI tree，再让 VLM 基于视觉状态生成 action。

## 7. 模拟面试题库与标准答案

### Q1：你用一句话介绍这个项目。

答：

> 这是一个协议化 LLM agent runtime，把 agent、tool、environment、memory、prompt 等资源统一注册和版本管理，让模型可以循环观察环境、结构化生成动作、调用工具并记录轨迹，为复杂任务执行和后续自进化优化提供基础。

### Q2：你主要参与了什么？

答：

> 我主要参与 tool-calling agent 主线的复现和源码剖析，包括梳理 ACP/TCP/ECP/SCP 的调用关系、分析 `ThinkOutput` 结构化输出如何驱动工具调度、补充 Windows 最小复现下的按配置懒加载，以及整理 memory、tracer、version manager 在长任务闭环里的作用。

### Q3：项目最核心的技术难点是什么？

答：

> 核心难点是把大模型的不确定文本输出变成稳定可执行的系统动作。我们通过 prompt 约束、Pydantic 结构化输出、tool contract、运行时工具注册表和 trace/memory 闭环，把“模型想做什么”变成“系统可以验证并执行的 action”。

### Q4：为什么不用直接调用 OpenAI function calling？

答：

> 因为项目希望跨 provider 统一运行，并且不只需要工具名和参数，还要记录 thinking、上一步评价、memory、next_goal 等 agent 状态。自定义 `ThinkOutput` 更容易把这些状态纳入统一 schema，再由 Python runtime 手动分发到 TCP/SCP。

### Q5：`ThinkOutput` 里每个字段有什么用？

答：

> `thinking` 是当前推理，`evaluation_previous_goal` 用来复盘上一步，`memory` 写本轮需要保留的信息，`next_goal` 明确下一步目标，`actions` 是真正要执行的工具或 skill。这样每一步既有思考，也有可执行动作，还有能进入下一轮的历史。

### Q6：工具是怎么注册和暴露给模型的？

答：

> 工具类通过 `@TOOL.register_module` 进入全局 registry。`ToolContextManager` 按 config 导入工具模块，生成 `ToolConfig`，再 build 成实例，同时生成 contract.md。agent 拼 prompt 时会把 contract 放进 `<available_tools>`，模型只能根据这份说明选择工具。

### Q7：agent 每一步如何决定下一步？

答：

> 每一步先拼上下文，包括任务、历史 memory、todo、environment state、tool contract、skill context。然后调用 model manager，让模型输出 `ThinkOutput`。代码解析其中 actions 后顺序执行工具，再把结果写回 memory/tracer，下一轮重新拼上下文。

### Q8：`done` 工具为什么重要？

答：

> `done` 是停止协议。普通工具只是返回结果，但 `ToolCallingAgent` 里如果发现 action_name 是 `done`，就把 `done=True` 并退出循环。没有 done，agent 会继续执行直到 max_steps。

### Q9：memory 和 tracer 的区别？

答：

> memory 是给模型下一轮看的，帮助模型记住进度；tracer 是给开发者复盘看的，记录观察、工具调用和任务轨迹。一个偏在线决策上下文，一个偏离线 debug 和分析。

### Q10：项目怎么支持自进化？

答：

> 自进化需要三个基础：可追踪轨迹、可评估反馈、可版本化资源。项目里 tracer 记录 trajectory，memory 保存总结和 insight，version manager 管理 prompt/tool/agent 版本，optimizer 可以基于反馈生成新版本，再通过 commit/rollback 管理改动。

### Q11：这个项目的数学原理是什么？

答：

> 可以把 agent 过程抽象成 MDP：状态是任务、历史、环境和工具集合，动作是模型选择的工具调用，转移是工具执行后环境和记忆变化，反馈来自任务完成情况。LLM 扮演策略函数，结构化输出把策略的动作空间约束到可执行 action 上。

### Q12：如果工具调用失败怎么办？

答：

> 工具失败会返回 `ToolResponse(success=False, message=...)`，这会被记录进 memory 和 tracer。下一轮模型能看到失败信息，然后换策略、改参数或调用其他工具。工程上还可以加 retry、参数校验、JSON repair 和 fallback model。

### Q13：为什么要把 environment 单独抽象出来？

答：

> 因为 environment 有持续状态。比如文件系统当前目录树、浏览器页面、移动端截图都不是一次性函数结果。agent 每轮要观察状态，再决定动作。单独抽象 environment 能把状态获取、动作接口和规则说明统一管理。

### Q14：多模态怎么扩展？

答：

> 我会从 environment 入手，比如 browser/mobile environment 输出 screenshot、UI tree 和当前页面状态；prompt 中把 screenshot 路径放入 environment_context；model manager 选择 supports_vision 的 VLM；agent 输出点击、输入、滑动等 action，再由 environment 执行。

### Q15：项目有什么不足？

答：

> 一是结构化 JSON 仍可能解析失败，需要更强的 retry 和 repair；二是 prompt 太长时成本和延迟会上升；三是工具权限需要更细粒度安全控制；四是自进化部分需要可靠评估指标，否则可能越改越差。

### Q16：如果让你优化这个项目，你会做什么？

答：

> 我会先做三点：第一，给 `ThinkOutput` 解析失败加自动修复和重试；第二，给工具权限和文件操作加安全策略；第三，把 tracer 可视化成 step-by-step 面板，方便分析 agent 为什么失败。

## 8. 面试背诵稿：30 秒版和 1 分钟版

这一节是给你现场面试用的。30 秒版用于面试官快速追问，1 分钟版用于你主动展开。回答时不要像背论文，要像“我确实做过，所以能讲清楚”。

### Q1：你用一句话介绍这个项目。

30 秒版：

> 这个项目是一个面向 LLM agent 的协议化运行框架。它不是单纯调一个大模型 API，而是把 agent、tool、environment、memory、prompt 都抽象成可注册、可追踪、可版本化的资源。模型每一步会看当前任务、历史、环境状态和工具说明，然后输出结构化 action，系统再去执行工具并把结果写回记忆。

1 分钟版：

> 我理解这个项目的核心是把 LLM agent 从“写一堆脚本胶水代码”变成一个更工程化的 runtime。传统做法可能是模型输出文本，然后人工解析、调用工具、拼下一轮 prompt，很难维护。DeepResearchAgent 把这些东西协议化了：agent 通过 ACP 调用，tool 通过 TCP 管理，environment 通过 ECP 提供状态，skill 通过 SCP 复用工作流。这样模型不是自由聊天，而是在一个有工具、有环境、有历史、有版本记录的闭环里执行任务。

### Q2：你主要参与了什么？

30 秒版：

> 我主要参与的是 tool-calling agent 主线的复现和源码剖析。我重点梳理了 ACP/TCP/ECP/SCP 的调用关系，分析 `ThinkOutput` 怎么把模型输出变成可执行 actions，以及 actions 怎么被分发到工具或 skill。同时我也整理了 memory、tracer、version manager 在长任务闭环里的作用。

1 分钟版：

> 我的工作重点不是训练模型，而是理解和整理 agent runtime 的核心执行链路。具体来说，我先从 `run_tool_calling_agent.py` 看初始化流程，再读 `ToolCallingAgent._think_and_tool()`，弄清楚模型输出的 `ThinkOutput` 如何被解析成工具调用。然后我继续看 `ToolContextManager`，理解工具怎么注册、怎么生成 contract、怎么被调用。最后我把 memory、tracer、version manager 串起来，解释 agent 为什么能多步执行、能复盘轨迹、能支持后续自进化。

### Q3：项目最核心的技术难点是什么？

30 秒版：

> 难点是把大模型不稳定的文本输出，变成程序可以稳定执行的动作。项目用 prompt 约束、Pydantic schema、tool contract 和运行时分发，把模型的“想法”转成 `actions`，再由 Python 去执行真实工具。

1 分钟版：

> 我觉得核心难点有两个。第一是大模型输出本身不稳定，如果直接让它生成自然语言，很难可靠执行。所以项目定义了 `ThinkOutput`，要求模型必须输出 thinking、memory、next_goal 和 actions。第二是工具和环境很多，如果没有统一协议，agent 会和具体工具强耦合。所以项目用 TCP 管 tool、ECP 管 environment、SCP 管 skill。这样模型只需要基于 contract 选择 action，执行细节交给 runtime。

### Q4：为什么不用直接调用 OpenAI function calling？

30 秒版：

> 因为这个项目希望跨 provider，而且它不只需要工具名和参数，还要记录 thinking、上一步评价、memory 和 next_goal。自定义 `ThinkOutput` 更适合表达 agent 的完整状态，再由 runtime 手动调工具。

1 分钟版：

> OpenAI function calling 当然能做工具调用，但它更像某个 provider 的接口能力。这个项目想做的是更统一的 agent runtime，需要支持 OpenAI、OpenRouter、Anthropic、Google 等不同模型。更重要的是，agent 每一步不只是调用函数，还要记录它为什么这么做、上一步效果如何、下一步目标是什么、哪些内容要写入 memory。所以它用 `ThinkOutput` 做统一 schema，再手动把 actions 分发给 TCP 或 SCP，这样可控性和可追踪性更强。

### Q5：`ThinkOutput` 里每个字段有什么用？

30 秒版：

> `thinking` 是当前推理，`evaluation_previous_goal` 是复盘上一步，`memory` 是本轮要留下的信息，`next_goal` 是下一步目标，`actions` 是真正要执行的工具或 skill。它把“思考”和“行动”都结构化了。

1 分钟版：

> `ThinkOutput` 是这个项目 tool-calling 主线的核心 schema。它里面的 `thinking` 让模型说明当前判断，`evaluation_previous_goal` 让模型检查上一轮是否有效，`memory` 负责把重要信息写回后续上下文，`next_goal` 明确下一步要做什么，最后的 `actions` 才是真正执行的工具调用。这样一轮 agent 不只是输出一个答案，而是形成“推理、复盘、记忆、计划、行动”的结构化记录。

### Q6：工具是怎么注册和暴露给模型的？

30 秒版：

> 工具类通过 `@TOOL.register_module` 注册到 registry。`ToolContextManager` 按 config 加载工具，生成 `ToolConfig` 和 contract.md。agent 拼 prompt 时把 contract 放进 `<available_tools>`，模型根据这份说明选择工具。

1 分钟版：

> 工具不是随便 import 一个 Python 函数。每个工具有 name、description、参数 schema、version、source code 和 instance。启动时 `ToolContextManager` 会按配置导入工具模块，从 registry 里拿到工具类，生成 `ToolConfig`，然后 build 成可调用实例。同时它会生成 contract，这个 contract 会进入 prompt 里的 tool_context。模型只能看到这些工具说明，然后输出 action，runtime 再根据 action.name 找到真实工具执行。

### Q7：agent 每一步如何决定下一步？

30 秒版：

> 每一步先拼上下文，包括任务、历史、todo、环境状态、工具说明和 skill 说明。然后模型输出 `ThinkOutput`，代码解析 actions，执行工具，再把结果写入 memory 和 tracer，下一轮重新拼上下文。

1 分钟版：

> 它是一个循环，不是一问一答。每一轮开始时，agent 会调用 `_get_messages()` 拼 prompt，把当前 task、agent history、memory、todo、environment state、tool contract、skill context 都放进去。模型基于这些内容输出 `ThinkOutput`。然后 `_think_and_tool()` 解析 actions，如果是 tool 就走 TCP，如果是 skill 就走 SCP。执行结果会写回 memory 和 tracer，下一轮模型就能看到之前发生了什么。

### Q8：`done` 工具为什么重要？

30 秒版：

> `done` 是结束信号。普通工具只是返回结果，但 agent 如果看到 action_name 是 `done`，就会把任务标记完成并退出循环。

1 分钟版：

> 在这个项目里，agent 不会因为生成一段文本就自动结束。它是在 while loop 里反复推理和调用工具。什么时候结束？就是模型调用 `done` 工具的时候。`done` 的返回里有 result 和 reasoning，`ToolCallingAgent` 检测到 `action_name == "done"` 后，会设置 `done=True`，保存最终结果，然后跳出循环。所以 `done` 实际上是协议层的停止动作。

### Q9：memory 和 tracer 的区别？

30 秒版：

> memory 是给下一轮模型看的，帮助模型记住进度；tracer 是给开发者看的，用来复盘每一步观察、工具调用和结果。

1 分钟版：

> memory 和 tracer 都记录过程，但用途不一样。memory 是在线决策的一部分，它会把最近几步 task start、tool step、task end 组织成 agent_history，下一轮塞回 prompt。tracer 更像调试日志，记录 observation、tool、task_id、ctx 等信息，方便我们离线分析 agent 为什么这么做、哪里失败了。一个服务模型继续推理，一个服务开发者复盘调试。

### Q10：项目怎么支持自进化？

30 秒版：

> 自进化需要轨迹、反馈和版本。项目用 tracer 记录轨迹，用 memory 保存经验，用 version manager 管理 prompt/tool/agent 版本，optimizer 可以基于反馈生成新版本。

1 分钟版：

> 我理解自进化不是凭空让模型变聪明，而是一个工程闭环。先运行任务，tracer 记录完整 trajectory；然后根据任务结果或评价得到 feedback；optimizer 再根据失败原因修改 prompt、tool 或 agent 代码；最后 version manager 记录新版本，必要时还能 rollback。也就是说，项目先把资源和轨迹管理好，后面才有可能做可靠的自进化。

### Q11：这个项目的数学原理是什么？

30 秒版：

> 可以把它抽象成 MDP。状态是任务、历史、环境和工具集合，动作是模型选择的工具调用，状态转移是工具执行后环境和记忆变化，LLM 相当于策略函数。

1 分钟版：

> 从数学上看，它不像训练模型那样重点在梯度推导，而更像一个决策过程。每一步的 state 包括 task、memory、environment state、tool contract；action 是模型输出的 tool 或 skill 调用；执行动作后，环境和记忆会变化，形成下一步 state。所以可以写成 `a_t ~ pi(a|s_t)`，`s_{t+1}=T(s_t,a_t)`。LLM 扮演策略函数，runtime 负责执行动作和更新状态。

### Q12：如果工具调用失败怎么办？

30 秒版：

> 工具失败会返回失败的 `ToolResponse`，这个结果会写进 memory 和 tracer。下一轮模型能看到失败原因，然后换参数、换工具或调整计划。

1 分钟版：

> 工具失败不是直接崩掉。统一入口会返回 `ToolResponse(success=False, message=...)`。这个失败信息会被记录到本轮 action result 里，再进入 memory 和 tracer。下一轮 prompt 里模型能看到上一步失败了，原因是什么，然后重新规划。工程上还可以继续增强，比如 JSON repair、参数校验、retry、fallback model 或工具超时控制。

### Q13：为什么要把 environment 单独抽象出来？

30 秒版：

> 因为 environment 有状态，tool 更像一次性函数。比如文件系统目录、浏览器页面、移动端截图都会随动作变化，agent 每一步需要先观察状态再行动。

1 分钟版：

> 如果所有东西都做成 tool，会丢失“外部世界当前是什么样”的概念。environment 的作用是提供持续状态，比如 file_system environment 会返回当前目录树，browser environment 可以返回页面状态或截图，mobile environment 可以返回屏幕状态。agent 每一轮会把 environment state 放进 prompt，再决定下一步工具或环境动作。这个抽象对多模态尤其重要，因为截图、UI tree 这类观察天然属于环境状态。

### Q14：多模态怎么扩展？

30 秒版：

> 我会从 environment 扩展。让 browser/mobile environment 输出 screenshot 和 UI tree，把它们放进 environment_context，再用支持 vision 的模型生成点击、输入、滑动等 action。

1 分钟版：

> 多模态扩展不一定要改 agent 主循环，更多是扩展 environment 和 model manager。比如在 browser 或 mobile 环境里，每一轮 `get_state()` 返回截图路径、页面结构、当前焦点元素等信息。prompt 把这些信息放进 environment_context，model manager 选择支持 vision 的 VLM。然后模型输出 action，比如 click、type、scroll，runtime 再调用对应环境动作执行。这样文本工具调用主线就可以自然扩展到视觉界面操作。

### Q15：项目有什么不足？

30 秒版：

> 主要不足是结构化输出仍可能解析失败，prompt 太长会增加成本，工具权限需要更细粒度控制，自进化也需要可靠评估指标，否则可能越改越差。

1 分钟版：

> 我觉得不足主要有四类。第一是稳定性，模型输出 JSON 可能不合法，需要 retry 或 repair。第二是成本，长任务里 memory、tool contract、environment state 都放进 prompt，token 会变长。第三是安全，bash、文件操作这类工具必须有权限边界。第四是自进化，如果没有可靠 evaluation，optimizer 可能生成看似合理但实际更差的版本。所以工程上还需要评估、沙箱和可视化调试。

### Q16：如果让你优化这个项目，你会做什么？

30 秒版：

> 我会先做三件事：结构化输出失败自动修复，工具权限和文件沙箱，tracer 可视化面板。

1 分钟版：

> 如果继续做，我会优先从稳定性、安全性和可解释性三方面优化。稳定性上，加 `ThinkOutput` 解析失败后的 retry、JSON repair 和 fallback prompt；安全性上，对 bash 和文件系统工具加白名单、路径限制和危险命令拦截；可解释性上，把 tracer 做成 step-by-step 可视化面板，让我们能看到每一步模型看到了什么、想了什么、调用了什么、结果如何。这样更利于调试和面试展示。

## 9. 简历内容

### 9.1 三段式版本

任务背景：

> 课题组希望构建一个可扩展的 LLM agent runtime，用于复杂长任务中的多步推理、工具调用、环境交互与自进化优化。传统 agent 实现中 prompt、tool、environment、memory 耦合严重，缺少统一生命周期、状态管理、版本追踪和运行轨迹复盘能力。

方法/实现：

> 参与 DeepResearchAgent 的 tool-calling agent 主线设计与源码剖析，围绕 ACP/TCP/ECP/SCP 协议抽象梳理 agent、tool、environment、skill 的注册与调用链路；实现和分析基于 `ThinkOutput` 的结构化输出机制，将 LLM 推理结果解析为可执行 actions，并由 runtime 分发到 TCP tool 或 SCP skill；整理 tool contract 生成、memory 事件写入、tracer 轨迹记录、version manager 资源版本管理和多 provider model manager 的统一调用逻辑；针对 Windows 环境下 optional dependency 影响最小运行链路的问题，补充按配置懒加载，使核心 agent 主线与交易、移动端、浏览器等扩展模块解耦。

实验结果/产出：

> 完成 DeepResearchAgent 核心运行链路复现与源码级注释，验证 model/prompt/memory/tool/skill/environment/agent/version manager 初始化链路可正常启动；沉淀项目架构图、运行流程图、源码阅读路线、面试题库与简历材料，明确该框架如何支撑长任务 agent 的结构化工具调用、状态闭环、轨迹复盘和后续自进化优化。

### 9.2 简历 bullet 版本

- 参与构建/复现 DeepResearchAgent 协议化 LLM agent runtime，梳理 ACP/TCP/ECP/SCP 四层协议，将 agent、tool、environment、skill、memory 抽象为可注册、可追踪、可版本化资源。
- 设计并分析基于 `ThinkOutput` 的结构化 tool-calling 流程，使 LLM 输出 `thinking / memory / next_goal / actions`，再由 Python runtime 分发至 TCP tools 或 SCP skills，提升跨 provider 可移植性与可调试性。
- 梳理 tool contract、memory event、tracer trajectory、version manager 的闭环机制，支持长任务中的状态回写、失败复盘和后续 self-evolution 优化。
- 针对 Windows 本地环境 optional dependency 干扰核心链路的问题，补充按配置懒加载逻辑，降低最小运行链路对交易、浏览器、移动端等扩展模块依赖。

### 9.3 面试自我介绍版

> 我做的部分主要是 DeepResearchAgent 的核心 agent runtime 梳理和 tool-calling 主线实现分析。这个项目把 LLM agent 拆成 agent、tool、environment、memory、prompt 等协议化资源。我的重点是理解并整理模型如何基于 prompt 输出结构化 `ThinkOutput`，runtime 如何解析 actions 并调用工具，以及工具结果如何写回 memory 和 tracer，形成多步闭环。这个项目让我比较系统地掌握了 agent 的工具调用、上下文工程、多 provider 模型适配和可追踪实验设计。

## 10. 复习路线

第一轮：会讲流程。

- 背第 0 节的一句话介绍。
- 画出第 3 节的 sequence diagram。
- 能解释 ACP/TCP/ECP/SCP。

第二轮：会讲代码。

- 读 `run_tool_calling_agent.py`。
- 读 `ToolCallingAgent._think_and_tool()`。
- 读 `ThinkOutput`。
- 读 `ToolContextManager.initialize()` 和 `__call__()`。

第三轮：会答八股。

- 背 Q1-Q10。
- 尤其准备：为什么不用 native function calling、为什么要 environment、memory/tracer 区别。

第四轮：会讲扩展。

- 多模态扩展：browser/mobile screenshot + VLM。
- 安全扩展：工具权限、文件沙箱、命令白名单。
- 稳定性扩展：JSON repair、retry、fallback model。
