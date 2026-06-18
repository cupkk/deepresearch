"""
Agent Tools Module

This module contains tools that are specifically designed for agent workflows,
including browser automation and deep research capabilities.
"""
_WORKFLOW_TOOL_CLASS_MODULES = {
    "BrowserTool": ".browser",
    "DeepResearcherTool": ".deep_researcher",
    "DeepAnalyzerTool": ".deep_analyzer",
    "ReporterTool": ".reporter",
    "ToolGeneratorTool": ".tool_generator",
    "SkillGeneratorTool": ".skill_generator",
    "TodoTool": ".todo",
}


def __getattr__(name):
    if name in _WORKFLOW_TOOL_CLASS_MODULES:
        from importlib import import_module

        module = import_module(_WORKFLOW_TOOL_CLASS_MODULES[name], __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "BrowserTool",
    "DeepResearcherTool",
    "DeepAnalyzerTool",
    "ReporterTool",
    "ToolGeneratorTool",
    "SkillGeneratorTool",
    "TodoTool",
]
