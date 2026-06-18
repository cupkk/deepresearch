from .types import Tool, ToolResponse
from .context import ToolContextManager
from .server import TCPServer, tcp

_TOOL_CLASS_MODULES = {
    "WebFetcherTool": ".default_tools.web_fetcher",
    "WebSearcherTool": ".default_tools.web_searcher",
    "MdifyTool": ".default_tools.mdify",
    "DoneTool": ".default_tools.done",
    "TodoTool": ".workflow_tools.todo",
    "PythonInterpreterTool": ".default_tools.python_interpreter",
    "BashTool": ".default_tools.bash",
    "BrowserTool": ".workflow_tools.browser",
    "DeepResearcherTool": ".workflow_tools.deep_researcher",
    "DeepAnalyzerTool": ".workflow_tools.deep_analyzer",
    "SkillGeneratorTool": ".workflow_tools.skill_generator",
    "MCPImportTool": ".mcp_tools.importer",
    "RetrieverTool": ".esg_tools.retriever",
    "PlotterTool": ".esg_tools.plotter",
    "ReformulatorTool": ".other_tools.reformulator",
}


def __getattr__(name):
    if name in _TOOL_CLASS_MODULES:
        from importlib import import_module

        module = import_module(_TOOL_CLASS_MODULES[name], __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "Tool",
    "ToolResponse",
    "ToolContextManager",
    "TCPServer",
    "tcp",
    "WebFetcherTool",
    "WebSearcherTool",
    "MdifyTool",
    "DoneTool",
    "TodoTool",
    "PythonInterpreterTool",
    "BashTool",
    "BrowserTool",
    "DeepResearcherTool",
    "DeepAnalyzerTool",
    "SkillGeneratorTool",
    "MCPImportTool",
    "RetrieverTool",
    "PlotterTool",
    "ReformulatorTool",
]
