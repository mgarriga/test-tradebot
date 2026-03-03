"""Main backtest runner script"""
import sys
import os
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.config import *
from src.data.ccxt_loader import CCXTDataLoader
from src.strategy.factory import get_strategy
from src.backtesting.backtest_engine import BacktestEngine
from src.backtesting.performance_metrics import PerformanceMetrics
from tabulate import tabulate


def main():
    """Run backtest with the configured strategy"""
    
    print("=" * 80)
    print("TRADING BOT - BACKTESTING ENGINE")
    print("=" * 80)
    print(f"\nConfiguration:")
    print(f"  Symbol: {SYMBOL}")
    print(f"  Timeframe: {TIMEFRAME}")
    print(f"  Backtest Period: {BACKTEST_DAYS} days")
    print(f"  Initial Capital: ${INITIAL_CAPITAL:,.2f}")
    print(f"  Strategy: {SELECTED_STRATEGY}")
    print(f"  Stop Loss: {STOP_LOSS_PERCENT}%")
    print(f"  Take Profit: {TAKE_PROFIT_PERCENT}%")
    print(f"  Commission: {COMMISSION * 100}%")
    print(f"  Slippage: {SLIPPAGE * 100}%")
    
    # Load data (CSV override if provided)
    print(f"\n[1] Loading data...")
    if DATA_CSV and os.path.exists(DATA_CSV):
        print(f"    Loading data from CSV: {DATA_CSV}")
        ohlcv_df = pd.read_csv(DATA_CSV, parse_dates=['timestamp'])
    else:
        print(f"    Loading data from {EXCHANGE} via CCXT...")
        loader = CCXTDataLoader(exchange=EXCHANGE, symbol=SYMBOL)
        ohlcv_df = loader.fetch_ohlcv(timeframe=TIMEFRAME, days=BACKTEST_DAYS)
    num_candles = len(ohlcv_df)
    print(f"    Loaded {num_candles} candles")
    print(f"    Date range: {ohlcv_df['timestamp'].min()} to {ohlcv_df['timestamp'].max()}")
    # show a small sample so the user can verify dates
    print("    Sample rows (first 5):")
    print(ohlcv_df[['timestamp','open','high','low','close']].head().to_string(index=False))
    # compute approximate days covered by candles for context
    try:
        tf_hours = int(''.join(filter(str.isdigit, TIMEFRAME)))
    except Exception:
        tf_hours = 0
    if tf_hours > 0:
        days_covered = num_candles * tf_hours / 24
        print(f"    (~{days_covered:.1f} days of data based on {TIMEFRAME} candles)")
    
    # Generate signals
    print(f"\n[2] Generating trading signals...")
    # Strategy selection via factory
    if SELECTED_STRATEGY.lower() == 'auto':
        # Auto: decide based on SMA200 last price
        tmp = ohlcv_df.copy()
        tmp['sma200'] = tmp['close'].rolling(window=SMA_TREND).mean()
        latest = tmp.iloc[-1]
        mode = 'trend' if latest['close'] > latest['sma200'] else 'reversion'
        print(f"    Auto selected: {mode}")
        strategy = get_strategy(mode)
    else:
        strategy = get_strategy(SELECTED_STRATEGY)

    signals_df = strategy.generate_signals(ohlcv_df)
    
    buy_signals = (signals_df['signal'] == 1).sum()
    sell_signals = (signals_df['signal'] == -1).sum()
    print(f"    Buy signals (with filters): {buy_signals}")
    print(f"    Sell signals: {sell_signals}")
    
    # Show filter effectiveness
    print(f"\n[2b] Filter Statistics:")
    if 'sma_trend' in signals_df.columns and not signals_df['sma_trend'].isna().all():
        above_sma200 = (signals_df['close'] > signals_df['sma_trend']).sum()
        print(f"    Bars above SMA{SMA_TREND}: {above_sma200}/{len(signals_df)}")
    else:
        print(f"    SMA Trend Filter: NOT PRESENT")

    if 'adx' in signals_df.columns:
        strong_adx = (signals_df['adx'] > ADX_THRESHOLD).sum()
        print(f"    Bars with ADX > {ADX_THRESHOLD}: {strong_adx}/{len(signals_df)}")
    else:
        print(f"    ADX: NOT CALCULATED")
    
    # Run backtest
    print(f"\n[3] Running backtest...")
    backtester = BacktestEngine(
        initial_capital=INITIAL_CAPITAL,
        commission=COMMISSION,
        slippage=SLIPPAGE
    )
    backtester.stop_loss_percent = STOP_LOSS_PERCENT
    backtester.take_profit_percent = TAKE_PROFIT_PERCENT
    backtester.max_position_size_percent = MAX_POSITION_SIZE_PERCENT
    backtester.break_even_profit_percent = BREAK_EVEN_PROFIT_PERCENT
    
    results = backtester.run(ohlcv_df, signals_df)
    
    # Display results
    print("\n" + "=" * 80)
    print("BACKTEST RESULTS")
    print("=" * 80)
    
    metrics = results['metrics']
    
    summary_data = [
        ["Initial Capital", f"${INITIAL_CAPITAL:,.2f}"],
        ["Final Value", f"${metrics.get('final_value', 0):,.2f}"],
        ["Total Return", f"${metrics.get('total_return', 0):,.2f}"],
        ["Return %", f"{metrics.get('total_return_percent', 0):.2f}%"],
        ["Total Trades", f"{metrics.get('total_trades', 0)}"],
        ["Winning Trades", f"{metrics.get('winning_trades', 0)}"],
        ["Losing Trades", f"{metrics.get('losing_trades', 0)}"],
        ["Win Rate", f"{metrics.get('win_rate', 0):.2f}%"],
        ["Profit Factor", f"{metrics.get('profit_factor', 0):.2f}"],
        ["Max Drawdown", f"{metrics.get('max_drawdown', 0):.2f}%"],
        ["Sharpe Ratio", f"{metrics.get('sharpe_ratio', 0):.2f}"],
    ]
    
    print("\nPerformance Summary:")
    print(tabulate(summary_data, headers=["Metric", "Value"], tablefmt="grid"))
    
    # Display trades
    if results['trades']:
        print("\nTrade History:")
        trade_data = []
        for i, trade in enumerate(results['trades'], 1):
            entry = trade.get('entry_time', 'N/A')
            exit_t = trade.get('exit_time', 'N/A')
            # convert numeric timestamps back to datetime if possible
            try:
                if isinstance(entry, (int, float)):
                    entry = pd.to_datetime(entry, unit='ms')
            except Exception:
                pass
            try:
                if isinstance(exit_t, (int, float)):
                    exit_t = pd.to_datetime(exit_t, unit='ms')
            except Exception:
                pass
            trade_data.append([
                i,
                entry,
                f"{trade.get('entry_price', 0):.2f}",
                f"{trade.get('exit_price', 0):.2f}",
                f"{trade.get('quantity', 0):.4f}",
                f"${trade.get('pnl', 0):.2f}",
                f"{trade.get('pnl_percent', 0):.2f}%"
            ])
        
        print(tabulate(
            trade_data,
            headers=["#", "Entry Time", "Entry Price", "Exit Price", "Quantity", "P&L", "P&L %"],
            tablefmt="grid"
        ))
    else:
        print("\nNo trades executed during backtest period.")
    
    print("\n" + "=" * 80)
    print("Backtest completed successfully!")
    print("=" * 80)
    
    return results


if __name__ == "__main__":
    results = main()
