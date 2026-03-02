"""Performance metrics calculation for backtests"""
import pandas as pd
import numpy as np
from typing import List, Dict


class PerformanceMetrics:
    """Calculate performance metrics from backtest results"""
    
    def __init__(self, trades: List[Dict], equity_curve: List[float], initial_capital: float):
        """
        Initialize metrics calculator.
        
        Args:
            trades: List of trade dictionaries
            equity_curve: List of account balance over time
            initial_capital: Starting capital
        """
        self.trades = trades
        self.equity_curve = equity_curve
        self.initial_capital = initial_capital
        
        # Calculate basic metrics
        self.final_value = equity_curve[-1] if equity_curve else initial_capital
        self.total_return = self.final_value - initial_capital
        self.total_return_percent = (self.total_return / initial_capital) * 100
        
        # Win/Loss stats
        self.winning_trades = sum(1 for t in trades if t.get('pnl', 0) > 0)
        self.losing_trades = sum(1 for t in trades if t.get('pnl', 0) < 0)
        self.win_rate = (self.winning_trades / len(trades) * 100) if trades else 0
        
        # Profit factor
        total_profit = sum(t.get('pnl', 0) for t in trades if t.get('pnl', 0) > 0)
        total_loss = abs(sum(t.get('pnl', 0) for t in trades if t.get('pnl', 0) < 0))
        self.profit_factor = (total_profit / total_loss) if total_loss > 0 else 0
        
        # Precompute max drawdown as a positive percentage
        self.max_drawdown = self.calculate_max_drawdown()
    
    def calculate_max_drawdown(self) -> float:
        """
        Calculate maximum drawdown as percentage.
        
        Returns:
            float: Maximum drawdown percentage
        """
        if not self.equity_curve or len(self.equity_curve) < 2:
            return 0
        
        equity_array = np.array(self.equity_curve)
        running_max = np.maximum.accumulate(equity_array)
        # drawdown as positive fraction
        drawdown = (running_max - equity_array) / running_max

        return float(np.max(drawdown) * 100)  # Return as positive percentage
    
    def calculate_sharpe_ratio(self, risk_free_rate=0.02) -> float:
        """
        Calculate Sharpe Ratio.
        
        Args:
            risk_free_rate: Annual risk-free rate (default 2%)
            
        Returns:
            float: Sharpe ratio
        """
        if not self.equity_curve or len(self.equity_curve) < 2:
            return 0
        
        # Calculate returns
        equity_array = np.array(self.equity_curve)
        returns = np.diff(equity_array) / equity_array[:-1]
        
        # Annualize metrics (assuming 252 trading days, 4h candles = 6 per day)
        periods_per_year = 252 * 6 / 4  # For 4h candles
        annualized_return = np.mean(returns) * periods_per_year
        annualized_std = np.std(returns) * np.sqrt(periods_per_year)
        
        if annualized_std == 0:
            return 0
        
        sharpe = (annualized_return - risk_free_rate) / annualized_std
        
        return float(sharpe)
    
    def calculate_calmar_ratio(self) -> float:
        """
        Calculate Calmar Ratio (Return / Max Drawdown).
        
        Returns:
            float: Calmar ratio
        """
        max_dd = self.calculate_max_drawdown()
        
        if max_dd == 0:
            return 0
        
        return abs(self.total_return_percent / max_dd)
    
    def get_summary(self) -> Dict:
        """
        Get summary of all metrics.
        
        Returns:
            Dict: Dictionary of all metrics
        """
        return {
            'initial_capital': self.initial_capital,
            'final_value': self.final_value,
            'total_return': self.total_return,
            'total_return_percent': self.total_return_percent,
            'total_trades': len(self.trades),
            'winning_trades': self.winning_trades,
            'losing_trades': self.losing_trades,
            'win_rate': self.win_rate,
            'profit_factor': self.profit_factor,
            'max_drawdown': self.calculate_max_drawdown(),
            'sharpe_ratio': self.calculate_sharpe_ratio(),
            'calmar_ratio': self.calculate_calmar_ratio(),
        }
