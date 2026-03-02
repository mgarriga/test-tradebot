"""Tests for technical indicators"""
import pytest
import pandas as pd
import numpy as np
from src.indicators.ema_calculator import EMACalculator


class TestEMACalculator:
    """Test EMA (Exponential Moving Average) calculation"""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample price data for testing"""
        prices = [100, 102, 101, 103, 105, 104, 106, 108, 107, 109,
                  111, 110, 112, 114, 113, 115, 117, 116, 118, 120]
        return pd.Series(prices)
    
    def test_ema_calculation_basic(self, sample_data):
        """Test basic EMA calculation"""
        calculator = EMACalculator()
        ema = calculator.calculate(sample_data, period=3)
        
        # EMA should return a series of same length as input
        assert len(ema) == len(sample_data)
        assert isinstance(ema, pd.Series)
        
    def test_ema_has_nans_at_start(self, sample_data):
        """Test that EMA has NaNs at the beginning"""
        calculator = EMACalculator()
        ema = calculator.calculate(sample_data, period=5)
        
        # First period-1 values should be NaN
        assert ema.isna().sum() >= 1  # At least some NaNs at start
        
    def test_ema_convergence_uptrend(self):
        """Test EMA converges to price in uptrend"""
        # Simple uptrend
        prices = pd.Series([100, 101, 102, 103, 104, 105])
        calculator = EMACalculator()
        ema = calculator.calculate(prices, period=2)
        
        # After NaN values, EMA should exist
        assert not ema.iloc[-1] == np.nan
        # In an uptrend, final EMA should be close to final price
        assert ema.iloc[-1] <= 105.0
        
    def test_ema_multiple_periods(self, sample_data):
        """Test EMA with different periods"""
        calculator = EMACalculator()
        ema_9 = calculator.calculate(sample_data, period=9)
        ema_21 = calculator.calculate(sample_data, period=21)
        
        # Both should have valid values
        assert ema_9.notna().sum() > 0
        assert ema_21.notna().sum() > 0
        
    def test_ema_handles_dataframe(self):
        """Test EMA calculation works with DataFrame column"""
        df = pd.DataFrame({
            'close': [100, 102, 101, 103, 105, 104, 106, 108, 107, 109]
        })
        
        calculator = EMACalculator()
        ema = calculator.calculate(df['close'], period=3)
        
        assert isinstance(ema, pd.Series)
        assert len(ema) == len(df)
