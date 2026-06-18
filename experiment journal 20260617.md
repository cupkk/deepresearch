# 研究进展总览

## 项目目标

复现并深入理解 SkyworkAI/DeepResearchAgent 项目，将其作为多模态大模型实习简历项目素材。当前阶段优先使用官方源码完成本地复现、梳理代码结构、理解底层原理，并给新手需要重点掌握的代码补充详细中文注释，方便后续应对面试追问。

## 研究方向

- 先获取官方源码与可能存在的论文、技术报告或项目文档。
- 明确项目的整体架构、依赖、运行入口、配置方式与最小复现路径。
- 找出与多模态大模型岗位最相关的模块：agent workflow、tool use、retrieval/research pipeline、LLM/VLM 调用、规划与执行、结果生成与评估。
- 在核心代码旁补充中文注释，解释“这段代码解决什么问题、为什么这样设计、面试时可能怎么问”。

## 已完成工作

- 确认当前工作区 `D:\github\deepresearch` 基本为空，仅有 `.git` 目录。
- 确认当前 git 远端为 `https://github.com/cupkk/deepresearch.git`，还没有本地提交。
- 确认本机 `rg` 命令当前被系统拒绝执行，后续使用 PowerShell 文件枚举与 `Select-String` 作为替代检索方式。

## 当前阻塞与风险

- 尚未获取官方 `SkyworkAI/DeepResearchAgent` 源码，需先确认导入方式，避免破坏当前空仓库的远端配置。
- 复现可能依赖外部模型 API、浏览器自动化、搜索 API、Python/Node 环境或 GPU/多模态模型权重，需阅读官方文档后再判断最小可跑路径。

## 下一步

- 获取官方源码到当前工作区或子目录。
- 查找 README、requirements、配置模板、论文链接和核心入口脚本。
- 下载论文/技术报告到本地。
- 尝试安装依赖并运行官方最小示例。
- 对核心源码补充中文注释，并持续更新本日志。

# 2026-06-17 工作记录

## 初始化记录

- 工作内容：根据用户要求开始对 `SkyworkAI/DeepResearchAgent` 做复现与源码学习准备。
- 检查结果：当前目录 `D:\github\deepresearch` 只有 `.git`，无源码文件；`git status` 显示当前仓库尚无提交。
- 决策：先保留当前 git 仓库配置，后续通过添加 upstream 或复制官方源码的方式导入，避免直接删除 `.git` 或覆盖用户远端。
- 待办：获取官方源码、建立复现路径、下载论文资料、补充代码中文注释。

## 导入官方源码与下载论文

- 工作内容：将官方仓库 `https://github.com/SkyworkAI/DeepResearchAgent.git` 添加为 `upstream`，执行 `git fetch upstream main`，并基于 `upstream/main` 创建工作分支 `codex/deepresearchagent-study`。
- 涉及文件：官方源码已展开到 `D:\github\deepresearch`；新增本日志文件 `experiment journal 20260617.md`；新增论文目录 `papers/`。
- 结果：当前代码分支跟踪 `upstream/main`，保留原有 `origin=https://github.com/cupkk/deepresearch.git` 不变。
- 论文资料：已下载两个相关 arXiv PDF 到本地：
  - `papers/2604.15034.pdf`：Autogenesis: A Self-Evolving Agent Protocol。注意：本条在后续核查中确认，早前“AgentOrchestra”归属写反。
  - `papers/2506.12508.pdf`：AgentOrchestra: Orchestrating Multi-Agent Intelligence with the Tool-Environment-Agent(TEA) Protocol。注意：本条在后续核查中确认，早前“Autogenesis”归属写反。
- 发现的问题：仓库 README_zh.md 在当前终端显示为乱码，英文 README 正常；后续中文说明以新建文档和注释为准。
- 决策：本次复现优先走 README 明示的 `examples/run_tool_calling_agent.py --config configs/tool_calling_agent.py` 路线；移动端、交易、ESG 等复杂场景先作为扩展模块，不作为第一阶段最小复现目标。

## 环境验证与 Windows 复现坑

- 工作内容：创建仓库内隔离环境 `.venv`，优先安装 tool-calling agent 主线所需依赖，而不是一次性安装完整 `requirements.txt`。
- 涉及文件/环境：新增 `.venv/` 本地虚拟环境；未纳入 git；源码暂改 `src/utils/__init__.py` 与 `src/utils/screenshot_utils.py`。
- 结果：主线依赖已安装到 `.venv`，包括 `mmengine`、`openai`、`anthropic`、`google-generativeai`、`faiss-cpu`、`langchain-core`、`langgraph`、`crawl4ai`、`firecrawl`、`torch` 等。
- 问题 1：全局 Anaconda 环境已有大量依赖冲突，不适合继续污染；后续复现默认使用 `.venv\Scripts\python.exe`。
- 问题 2：`src/utils/__init__.py` 顶层导入 `ScreenshotService`，进而导入 `cairosvg`，Windows 若缺 Cairo 系统动态库会导致普通 agent 导入失败。
- 修复 1：将 `ScreenshotService` 改为 `src/utils/__init__.py` 中的 `__getattr__` 懒加载；将 `cairosvg` 导入移动到 `ScreenshotService.draw_cursor()` 内部，仅在真的绘制 SVG cursor 时才需要 Cairo。
- 问题 3：继续验证时发现 `src/environment/__init__.py` 全量导入交易环境，导致 tool-calling 主线因为缺 `akshare` 被阻塞。该问题本质仍是“包初始化时导入过多扩展场景依赖”。
- 下一步：检查 `src/environment/__init__.py`、`src/tool/__init__.py`、`src/agent/__init__.py` 的注册方式，尽量改成按需导入，让第一阶段只加载配置中声明的 agent/tool/environment。

## 按配置懒加载与初始化验证

- 工作内容：延续 Windows 最小复现问题排查，对 agent、tool、environment、prompt 的包级导入方式做了按配置懒加载处理，避免启动 tool-calling 主线时导入交易、移动端、浏览器、ESG 等无关扩展依赖。
- 涉及文件：
  - `src/utils/__init__.py`：将 `ScreenshotService` 改成 `__getattr__` 懒加载。
  - `src/utils/screenshot_utils.py`：将 `cairosvg` 延迟到 `draw_cursor()` 内部导入。
  - `src/agent/__init__.py`、`src/agent/context.py`：按 `config.agent_names` 精确导入 agent 模块。
  - `src/environment/__init__.py`、`src/environment/context.py`：按 `config.env_names` 精确导入 environment 模块。
  - `src/tool/__init__.py`、`src/tool/default_tools/__init__.py`、`src/tool/workflow_tools/__init__.py`、`src/tool/context.py`：按 `config.tool_names` 精确导入 tool 模块。
  - `src/prompt/__init__.py`、`src/prompt/template/__init__.py`、`src/prompt/context.py`：按目标 prompt 名称加载模板，避免导入所有 prompt 场景。
  - `examples/run_tool_calling_agent.py`：初始化 prompt manager 时显式传入 `prompt_names=["tool_calling"]`。
- 结果：在不调用真实模型 API 的情况下，完整 manager/server 初始化链路已通过，覆盖 model、prompt、memory、tool、skill、environment、agent、version manager。
- 验证命令：
  ```powershell
  @'
  import sys, asyncio
  from argparse import Namespace
  sys.path.append(r'D:\github\deepresearch')
  from src.config import config
  from src.logger import logger
  from src.model import model_manager
  from src.prompt import prompt_manager
  from src.memory import memory_manager
  from src.tool import tcp
  from src.skill import scp
  from src.environment import ecp
  from src.agent import acp
  from src.version import version_manager

  async def main():
      config.initialize(config_path=r'D:\github\deepresearch\configs\tool_calling_agent.py', args=Namespace())
      logger.initialize(config=config)
      await model_manager.initialize()
      await prompt_manager.initialize(prompt_names=['tool_calling'])
      await memory_manager.initialize(memory_names=config.memory_names)
      await tcp.initialize(tool_names=config.tool_names)
      await scp.initialize(skill_names=getattr(config, 'skill_names', None))
      await ecp.initialize(config.env_names)
      await acp.initialize(agent_names=config.agent_names)
      await version_manager.initialize()
      print('ok')

  asyncio.run(main())
  '@ | .\.venv\Scripts\python.exe -
  ```
- 决策：这些改动不改变官方核心逻辑，只是让最小复现不被 optional dependency 阻塞；后续学习时可把它解释为“核心协议层与扩展场景插件的依赖隔离”。

## 核心代码中文注释与学习路线文档

- 工作内容：为新手优先掌握的 tool-calling 主线补充中文注释，并新建面向复现、源码阅读和面试表述的学习路线文档。
- 新增文件：`docs/DeepResearchAgent_学习路线.md`。
- 已补充注释的文件：
  - `examples/run_tool_calling_agent.py`：解释初始化顺序、`SessionContext` 和 `acp` 统一入口。
  - `src/agent/types.py`：解释 `ActionInputArgs`、`ThinkOutput`、agent context、memory、todo 与 message 拼装。
  - `src/agent/tool_calling_agent.py`：解释 environment/tool context、`response_format=ThinkOutput`、TCP/SCP 分发、`done` 停止信号与主循环。
  - `src/tool/context.py`：解释 tool 作为 RSPL 注册资源、按配置导入、build 实例化、contract 与统一 timeout 调用入口。
  - `src/model/manager.py`：解释多 provider client 适配、`response_format` 与 native tools 互斥、fallback model。
  - `src/prompt/template/tool_calling.py`：解释 system prompt 如何约束模型输出 actions，以及动态 agent message 如何随每一步更新。
- 重要发现：通过 arXiv 查询确认 `2604.15034` 是 Autogenesis，`2506.12508` 是 AgentOrchestra；早前日志中的归属已在“导入官方源码与下载论文”段落纠正。
- 下一步：
  1. 重新跑语法检查和最小初始化验证。
  2. 若用户提供或本地存在可用 API key，再运行完整 `examples/run_tool_calling_agent.py`，观察 `workdir/tool_calling_agent/tracer.json`。
  3. 后续可以继续为 `done`、`todo`、`bash`、`file_system_environment` 补注释，形成更完整的面试讲解链路。

## 验证结果与当前状态

- 工作内容：对新增注释、懒加载改动和学习文档做基础验证。
- 验证结果：
  - `.\.venv\Scripts\python.exe -m compileall examples\run_tool_calling_agent.py src\agent\types.py src\agent\tool_calling_agent.py src\tool\context.py src\model\manager.py src\prompt\template\tool_calling.py` 通过。
  - `git diff --check` 通过，仅保留 Windows 换行提示，不是代码错误。
  - 不调用真实模型 API 的完整初始化脚本再次通过，终端打印 `ok`。
- 当前未做完整 agent 任务运行的原因：仓库根目录目前不存在 `.env`，无法确认 `OPENROUTER_API_KEY` 或其他 provider key 是否可用；直接运行 `examples/run_tool_calling_agent.py` 大概率会在模型调用阶段失败。
- 当前生成物状态：
  - `.venv/`、`workdir/`、`__pycache__/` 均为本地生成物，其中 `.venv`、`workdir/`、`__pycache__/` 已被 `.gitignore` 忽略。
  - `papers/`、`docs/`、`experiment journal 20260617.md` 是本次研究交付内容，应保留。
- 下一位 agent 续做建议：
  1. 先读 `experiment journal 20260617.md` 和 `docs/DeepResearchAgent_学习路线.md`。
  2. 如果要跑完整 agent，先创建 `.env` 并设置 `OPENROUTER_API_KEY`，再用 `--cfg-options model_name=openrouter/gemini-2.5-flash` 覆盖默认模型。
  3. 跑完后重点查看 `workdir/tool_calling_agent/tracer.json`、`workdir/tool_calling_agent/tool/contract.md`、`workdir/tool_calling_agent/agent/agent.json`，把运行轨迹和资源版本讲清楚。

## 基础工具与文件系统环境补充注释

- 工作内容：继续为最小复现最常用的基础工具和环境补充中文解释性注释，帮助从协议层落到具体执行点。
- 涉及文件：
  - `src/tool/default_tools/done.py`：补充 `done` 是 ToolCallingAgent 主循环停止信号，不只是普通文本回复工具。
  - `src/tool/workflow_tools/todo.py`：补充 `SessionContext.id` 隔离 todo、`asyncio.Lock` 保证同一会话 todo 串行写入。
  - `src/tool/default_tools/bash.py`：补充 bash 工具使用异步子进程、强调绝对路径和双层 timeout 的原因。
  - `src/environment/file_system_environment.py`：补充 environment 与 tool 的区别、`additional_rules` 如何进入 contract、`get_state()` 如何把目录树状态放进下一轮 prompt。
- 验证结果：
  - `.\.venv\Scripts\python.exe -m compileall src\tool\default_tools\done.py src\tool\workflow_tools\todo.py src\tool\default_tools\bash.py src\environment\file_system_environment.py` 通过。
  - `git diff --check` 通过，仅有 Windows 换行提示。
- 下一步：如果继续深入，可读 `src/environment/filesystem/service.py` 和 `src/model/openrouter/chat.py`，分别理解文件系统安全边界与 OpenRouter structured output 解析细节。

## 项目掌握手册与面试材料整理

- 用户新目标：不再以真实 API 复现为主，而是把项目整理成“能讲清楚、能写进简历、能应对面试追问”的课题组项目材料。
- 工作内容：新建完整掌握手册，围绕项目背景、整体流程、源码逻辑、底层理论、数学抽象、面试题库和简历表述进行系统整理。
- 新增文件：`docs/DeepResearchAgent_项目掌握手册.md`。
- 文档包含内容：
  - 项目一句话介绍和面试口语版概括。
  - 任务背景与痛点：复杂 agent 的工具、环境、记忆、版本和 provider 适配问题。
  - 多张 Mermaid 图：整体依赖图、ACP/TCP/ECP/SCP 架构图、RSPL/SEPL 图、任务执行 sequence diagram、agent step 循环图、`ThinkOutput` 类图、工具注册流程图、文件系统环境状态图、自进化闭环图。
  - 源码逻辑：入口初始化、`ToolCallingAgent._think_and_tool()`、`ThinkOutput`、prompt 模板、`ToolContextManager`、`ModelManager`、`FileSystemEnvironment`。
  - 底层理论：MDP 抽象、ReAct、结构化输出、tool selection、embedding/FAISS 相似度、自进化闭环。
  - 八股知识点：agent、tool calling、memory、environment、structured output、versioning/tracing、多模态扩展。
  - 模拟面试题库：16 个高频问题与浅显标准答案。
  - 简历内容：按“任务背景 -> 方法/实现 -> 实验结果/产出”三段式整理，并附 bullet 版和面试自我介绍版。
- 决策：保留 `docs/DeepResearchAgent_学习路线.md` 作为快速版，`docs/DeepResearchAgent_项目掌握手册.md` 作为主复习文档。
- 下一步建议：如果继续深入，可以把手册中的 Mermaid 图进一步导出为 PNG/PDF，或者拆成“面试问答卡片”和“一页项目讲解稿”。

## 面试背诵稿升级

- 用户新要求：将掌握手册继续升级成“更像面试背诵稿”的版本，每个问题给出口语化 30 秒版和 1 分钟版回答。
- 工作内容：在 `docs/DeepResearchAgent_项目掌握手册.md` 中新增“面试背诵稿：30 秒版和 1 分钟版”章节。
- 覆盖问题：沿用原有 16 个高频面试问题，包括项目介绍、个人参与、技术难点、为什么不用 native function calling、`ThinkOutput` 字段、工具注册、agent 每步决策、`done` 工具、memory/tracer、自进化、数学原理、工具失败、environment 抽象、多模态扩展、项目不足和后续优化。
- 产出特点：
  - 30 秒版用于快速追问，强调短、准、可背。
  - 1 分钟版用于主动展开，语气更接近现场回答，不像论文说明。
  - 同步调整后续章节编号：简历内容变为第 9 节，复习路线变为第 10 节。
- 检查结果：手册标题结构已检查，新增章节位于“模拟面试题库与标准答案”和“简历内容”之间，便于先看标准答案再背口语版本。
