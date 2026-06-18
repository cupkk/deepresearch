"""Prompt templates package.

模板模块由 `PromptContextManager` 按配置名称导入。这里不再全量导入，
避免最小 tool-calling 复现时加载交易、移动端、优化器等无关模板。
"""
