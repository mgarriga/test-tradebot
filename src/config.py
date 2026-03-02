"""
Global configuration for the trading bot
"""

# ============ TRADING PARAMETERS ============
SYMBOL = "ETH/USDT"
TIMEFRAME = "4h"
EXCHANGE = "binance"

# ============ BACKTESTING PARAMETERS ============
BACKTEST_DAYS = 90
INITIAL_CAPITAL = 1000.0
COMMISSION = 0.001  # 0.1% per trade (typical for spot trading)
SLIPPAGE = 0.0005  # 0.05% slippage

# ============ RISK MANAGEMENT PARAMETERS ============
STOP_LOSS_PERCENT = 3.0  # 3%
TAKE_PROFIT_PERCENT = 8.0  # 8%
MAX_POSITION_SIZE_PERCENT = 5.0  # 5% of total balance per trade

# ============ STRATEGY PARAMETERS ============
EMA_FAST = 9
EMA_SLOW = 21

# ============ DATABASE ============
DB_PATH = "trades.db"
