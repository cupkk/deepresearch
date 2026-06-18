_DEFAULT_TOOL_CLASS_MODULES = {
    "BashTool": ".bash",
    "PythonInterpreterTool": ".python_interpreter",
    "DoneTool": ".done",
    "WebFetcherTool": ".web_fetcher",
    "WebSearcherTool": ".web_searcher",
    "MdifyTool": ".mdify",
    "LeetCodeTool": ".leetcode",
    "FileReaderTool": ".file_reader",
    "FileEditorTool": ".file_editor",
}


def __getattr__(name):
    if name in _DEFAULT_TOOL_CLASS_MODULES:
        from importlib import import_module

        module = import_module(_DEFAULT_TOOL_CLASS_MODULES[name], __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "BashTool",
    "PythonInterpreterTool",
    "DoneTool",
    "WebFetcherTool",
    "WebSearcherTool",
    "MdifyTool",
    "LeetCodeTool",
    "FileReaderTool",
    "FileEditorTool",
]
