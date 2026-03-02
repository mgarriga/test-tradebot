"""Tests for data loading and OHLCV fetching"""
import pytest
import pandas as pd
from datetime import datetime, timedelta
from src.data.ccxt_loader import CCXTDataLoader


class TestCCXTDataLoader:
    """Test CCXT data loader for fetching historical OHLCV data"""
    
    @pytest.fixture
    def loader(self):
        """Create data loader instance"""
        return CCXTDataLoader(exchange="binance", symbol="ETH/USDT")
    
    def test_loader_initialization(self, loader):
        """Test loader initializes correctly"""
        assert loader.exchange_name == "binance"
        assert loader.symbol == "ETH/USDT"
        
    def test_fetch_ohlcv_returns_dataframe(self, loader):
        """Test that fetching data returns a DataFrame"""
        # This test will use mock data since we may not have live API
        df = loader.fetch_ohlcv(timeframe="4h", days=2)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) > 0
        
    def test_ohlcv_dataframe_has_required_columns(self, loader):
        """Test DataFrame has all required OHLCV columns"""
        df = loader.fetch_ohlcv(timeframe="4h", days=2)
        
        required_columns = ['open', 'high', 'low', 'close', 'volume', 'timestamp']
        for col in required_columns:
            assert col in df.columns, f"Missing column: {col}"
            
    def test_ohlcv_data_integrity(self, loader):
        """Test OHLCV data has correct format and values"""
        df = loader.fetch_ohlcv(timeframe="4h", days=2)
        
        # Check that OHLC values are positive
        assert (df['open'] > 0).all()
        assert (df['high'] > 0).all()
        assert (df['low'] > 0).all()
        assert (df['close'] > 0).all()
        
        # Check that high >= low and high >= open/close
        assert (df['high'] >= df['low']).all()
        assert (df['high'] >= df['open']).all()
        assert (df['high'] >= df['close']).all()
        
    def test_ohlcv_timestamp_is_chronological(self, loader):
        """Test that timestamps are in chronological order"""
        df = loader.fetch_ohlcv(timeframe="4h", days=2)
        
        # Check that timestamps are in ascending order
        # compare to zero Timedelta for correct dtype handling
        assert (df['timestamp'].diff().dropna() > pd.Timedelta(0)).all()
        
    def test_fetch_respects_days_parameter(self, loader):
        """Test that approximately correct number of candles returned"""
        df = loader.fetch_ohlcv(timeframe="4h", days=2)
        
        # For 4h candles, 2 days should give ~12 candles (24h / 4h + buffer)
        # Allow some flexibility for API behavior
        assert len(df) >= 8  # At least 8 candles
        assert len(df) <= 20  # At most 20 candles (accounting for partial hours)
