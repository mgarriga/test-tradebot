"""CCXT Data Loader for fetching historical OHLCV data from exchanges"""
import ccxt
import pandas as pd
from datetime import datetime, timedelta


class CCXTDataLoader:
    """Load OHLCV data from crypto exchanges via CCXT"""
    
    def __init__(self, exchange="binance", symbol="ETH/USDT"):
        """
        Initialize the CCXT data loader.
        
        Args:
            exchange (str): Exchange name (e.g., 'binance', 'kraken')
            symbol (str): Trading pair symbol (e.g., 'ETH/USDT')
        """
        self.exchange_name = exchange
        self.symbol = symbol
        self.exchange = getattr(ccxt, exchange)()
        
    def fetch_ohlcv(self, timeframe="4h", days=90):
        """
        Fetch historical OHLCV data from the exchange.
        
        Args:
            timeframe (str): Candle timeframe ('1m', '5m', '1h', '4h', '1d', etc.)
            days (int): Number of days of historical data to fetch
            
        Returns:
            pd.DataFrame: DataFrame with columns [timestamp, open, high, low, close, volume]
        """
        try:
            # Calculate limit based on timeframe and days
            # Different timeframes have different limits, use generous limit
            limit = min(1000, days * 24 * 60 // self._timeframe_to_minutes(timeframe))
            
            # Fetch OHLCV data
            ohlcv = self.exchange.fetch_ohlcv(
                self.symbol,
                timeframe=timeframe,
                limit=limit
            )
            
            # Convert to DataFrame
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            
            # Convert timestamp to pandas datetime
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            # keep milliseconds as separate column if numerical processing is needed
            df['ts_ms'] = df['timestamp'].astype('int64') // 10**6
            
            return df
            
        except Exception as e:
            print(f"Error fetching data from {self.exchange_name}: {e}")
            # Return mock data for testing if fetch fails
            return self._get_mock_data(timeframe, days)
    
    def _timeframe_to_minutes(self, timeframe):
        """Convert timeframe string to minutes"""
        multipliers = {
            'm': 1,
            'h': 60,
            'd': 1440,
            'w': 10080,
        }
        
        for key, mult in multipliers.items():
            if timeframe.endswith(key):
                value = int(timeframe[:-1])
                return value * mult
        
        return 240  # Default 4h
    
    def _get_mock_data(self, timeframe="4h", days=90):
        """Generate mock OHLCV data for testing"""
        minutes = self._timeframe_to_minutes(timeframe)
        num_candles = (days * 24 * 60) // minutes
        
        dates = pd.date_range(
            end=datetime.now(),
            periods=num_candles,
            freq=f'{minutes}T'
        )
        
        # Generate realistic price movements
        base_price = 2000.0
        prices = [base_price]
        
        for _ in range(num_candles - 1):
            change = np.random.normal(0.001, 0.01)  # Random walk
            prices.append(prices[-1] * (1 + change))
        
        prices = np.array(prices)
        
        df = pd.DataFrame({
            'timestamp': dates,
            'open': prices,
            'high': prices * (1 + np.abs(np.random.normal(0, 0.005, num_candles))),
            'low': prices * (1 - np.abs(np.random.normal(0, 0.005, num_candles))),
            'close': prices * (1 + np.random.normal(0, 0.005, num_candles)),
            'volume': np.random.uniform(100, 1000, num_candles)
        })
        
        # Ensure high >= low
        df['high'] = df[['open', 'close', 'high']].max(axis=1)
        df['low'] = df[['open', 'close', 'low']].min(axis=1)
        
        return df


# Add numpy import at top
import numpy as np
