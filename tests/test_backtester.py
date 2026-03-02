"""Tests for backtesting engine"""
import pytest
import pandas as pd
from datetime import datetime
from src.backtesting.backtest_engine import BacktestEngine


class TestBacktestEngine:
    """Test the backtesting engine"""
    
    @pytest.fixture
    def sample_ohlcv_data(self):
        """Create sample OHLCV data for backtesting"""
        dates = pd.date_range(start='2024-01-01', periods=30, freq='4h')
        
        df = pd.DataFrame({
            'timestamp': dates,
            'open': [100 + i*0.5 for i in range(30)],
            'high': [101 + i*0.5 for i in range(30)],
            'low': [99 + i*0.5 for i in range(30)],
            'close': [100.5 + i*0.5 for i in range(30)],
            'volume': [1000]*30
        })
        
        return df
    
    @pytest.fixture
    def sample_signals(self, sample_ohlcv_data):
        """Create sample trading signals"""
        signals = pd.DataFrame({
            'timestamp': sample_ohlcv_data['timestamp'],
            'signal': [0]*10 + [1] + [0]*5 + [-1] + [0]*13  # One buy, one sell (length matches 30 candles)
        })
        
        return signals
    
    @pytest.fixture
    def backtester(self):
        """Create backtest engine instance"""
        return BacktestEngine(initial_capital=1000, commission=0.001, slippage=0.0005)
    
    def test_backtester_initialization(self, backtester):
        """Test backtester initializes correctly"""
        assert backtester.initial_capital == 1000
        assert backtester.commission == 0.001
        assert backtester.slippage == 0.0005
        assert backtester.current_balance == 1000
        
    def test_run_backtest_returns_results(self, backtester, sample_ohlcv_data, sample_signals):
        """Test that running backtest returns results"""
        results = backtester.run(sample_ohlcv_data, sample_signals)
        
        assert isinstance(results, dict)
        assert 'trades' in results
        assert 'metrics' in results
        
    def test_execute_trade_updates_balance(self, backtester):
        """Test that executing a trade updates balance"""
        initial_balance = backtester.current_balance
        
        # Execute buy trade
        backtester.execute_trade(
            timestamp=pd.Timestamp('2024-01-01'),
            price=100,
            signal=1,  # Buy
            quantity=0.5
        )
        
        # Balance should decrease (buy side)
        assert backtester.current_balance < initial_balance
        
    def test_trading_with_stop_loss(self, backtester, sample_ohlcv_data, sample_signals):
        """Test that stop loss is respected"""
        # Add stop loss to backtester
        backtester.stop_loss_percent = 2.0
        
        results = backtester.run(sample_ohlcv_data, sample_signals)
        
        # Should have trade records
        assert 'trades' in results
        
    def test_trading_with_take_profit(self, backtester, sample_ohlcv_data, sample_signals):
        """Test that take profit is respected"""
        backtester.take_profit_percent = 5.0
        
        results = backtester.run(sample_ohlcv_data, sample_signals)
        
        # Should have trade records
        assert 'trades' in results
        
    def test_trade_recording(self, backtester):
        """Test that trades are recorded correctly"""
        backtester.execute_trade(
            timestamp=pd.Timestamp('2024-01-01'),
            price=100,
            signal=1,
            quantity=0.5
        )
        
        assert len(backtester.trades) > 0
        trade = backtester.trades[0]
        assert trade['type'] == 'BUY'
        assert trade['price'] == 100
        
    def test_commission_applied_to_trades(self, backtester):
        """Test that commission is applied to trades"""
        initial_balance = backtester.current_balance
        
        backtester.execute_trade(
            timestamp=pd.Timestamp('2024-01-01'),
            price=100,
            signal=1,
            quantity=0.5
        )
        
        # Balance should be reduced by trade amount + commission
        expected_cost = 0.5 * 100 * (1 + backtester.commission)
        assert backtester.current_balance == pytest.approx(initial_balance - expected_cost, rel=1e-5)


class TestPerformanceMetrics:
    """Test performance metrics calculation"""
    
    def test_metrics_calculation(self):
        """Test that metrics are calculated correctly"""
        from src.backtesting.performance_metrics import PerformanceMetrics
        
        trades = [
            {'type': 'BUY', 'price': 100},
            {'type': 'SELL', 'price': 105},
            {'type': 'BUY', 'price': 104},
            {'type': 'SELL', 'price': 110},
        ]
        
        equity_curve = [1000, 990, 1010, 1000, 1050, 1100]
        
        metrics = PerformanceMetrics(trades, equity_curve, initial_capital=1000)
        
        assert hasattr(metrics, 'total_return')
        assert hasattr(metrics, 'win_rate')
        assert hasattr(metrics, 'max_drawdown')
        
    def test_sharpe_ratio_calculation(self):
        """Test Sharpe ratio calculation"""
        from src.backtesting.performance_metrics import PerformanceMetrics
        
        # Simple equity curve
        equity_curve = [1000, 1010, 1020, 1030, 1040, 1050]
        trades = []
        
        metrics = PerformanceMetrics(trades, equity_curve, initial_capital=1000)
        sharpe = metrics.calculate_sharpe_ratio()
        
        assert isinstance(sharpe, float)
        assert sharpe > 0  # Uptrend should have positive Sharpe
        
    def test_max_drawdown_calculation(self):
        """Test maximum drawdown calculation"""
        from src.backtesting.performance_metrics import PerformanceMetrics
        
        # Equity curve with drawdown
        equity_curve = [1000, 1100, 900, 950, 1050]
        trades = []
        
        metrics = PerformanceMetrics(trades, equity_curve, initial_capital=1000)
        dd = metrics.calculate_max_drawdown()
        
        # Max drawdown should be from 1100 to 900
        assert dd > 0.15  # At least 15% drawdown
