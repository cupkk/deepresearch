from .server import ecp

_ENVIRONMENT_CLASS_MODULES = {
    "FileSystemEnvironment": ".file_system_environment",
    "GitHubEnvironment": ".github_environment",
    "InterdayTradingEnvironment": ".interday_trading_environment",
    "IntradayTradingEnvironment": ".intraday_trading_environment",
    "DatabaseEnvironment": ".database_environment",
    "FaissEnvironment": ".faiss_environment",
    "OperatorBrowserEnvironment": ".operator_browser_environment",
    "MobileEnvironment": ".mobile_environment",
    "AnthropicMobileEnvironment": ".anthropic_mobile_environment",
    "AlpacaEnvironment": ".alpaca_environment",
    "BinanceEnvironment": ".binance_environment",
    "OnlineHyperliquidEnvironment": ".hyperliquid_environment",
    "OfflineHyperliquidEnvironment": ".hyperliquid_environment",
    "QuickBacktestEnvironment": ".quickbacktest_environment",
    "SignalResearchEnvironment": ".signal_research_environment",
}


def __getattr__(name):
    if name in _ENVIRONMENT_CLASS_MODULES:
        from importlib import import_module

        module = import_module(_ENVIRONMENT_CLASS_MODULES[name], __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "FileSystemEnvironment",
    "GitHubEnvironment",
    "InterdayTradingEnvironment",
    "IntradayTradingEnvironment",
    "DatabaseEnvironment",
    "FaissEnvironment",
    "OperatorBrowserEnvironment",
    "MobileEnvironment",
    "AnthropicMobileEnvironment",
    "AlpacaEnvironment",
    "BinanceEnvironment",
    "OnlineHyperliquidEnvironment",
    "OfflineHyperliquidEnvironment",
    "QuickBacktestEnvironment",
    "SignalResearchEnvironment",
    "ecp",
]
