from .server import acp

_AGENT_CLASS_MODULES = {
    "ToolCallingAgent": ".tool_calling_agent",
    "PlanningAgent": ".planning_agent",
    "InterdayTradingAgent": ".interday_trading_agent",
    "IntradayTradingAgent": ".intraday_trading_agent",
    "SimpleChatAgent": ".simple_chat_agent",
    "DebateManagerAgent": ".debate_manager",
    "OperatorBrowserAgent": ".operator_browser_agent",
    "MobileAgent": ".mobile_agent",
    "AnthropicMobileAgent": ".anthropic_mobile_agent",
    "OnlineTradingAgent": ".online_trading_agent",
    "OfflineTradingAgent": ".offline_trading_agent",
    "TradingStrategyAgent": ".trading_strategy_agent",
    "ESGAgent": ".esg_agent",
}


def __getattr__(name):
    if name in _AGENT_CLASS_MODULES:
        from importlib import import_module

        module = import_module(_AGENT_CLASS_MODULES[name], __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "ToolCallingAgent",
    "PlanningAgent",
    "InterdayTradingAgent",
    "IntradayTradingAgent",
    "SimpleChatAgent",
    "DebateManagerAgent",
    "OperatorBrowserAgent",
    "MobileAgent",
    "AnthropicMobileAgent",
    "OnlineTradingAgent",
    "OfflineTradingAgent",
    "TradingStrategyAgent",
    "ESGAgent",
    "acp",
]
