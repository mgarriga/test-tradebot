"""EMA Crossover Trading Strategy"""
import pandas as pd
from src.indicators.ema_calculator import EMACalculator


class EMACrossoverStrategy:
    """
    Simple EMA Crossover Strategy.
    
    Signals:
    - BUY (1): When fast EMA crosses above slow EMA
    - SELL (-1): When fast EMA crosses below slow EMA
    - HOLD (0): No signal
    """
    
    def __init__(self, ema_fast=9, ema_slow=21):
        """
        Initialize the strategy.
        
        Args:
            ema_fast (int): Period for fast EMA
            ema_slow (int): Period for slow EMA
        """
        self.ema_fast = ema_fast
        self.ema_slow = ema_slow
        self.calculator = EMACalculator()
        
    def generate_signals(self, df):
        """
        Generate trading signals based on EMA crossover.
        
        Args:
            df (pd.DataFrame): DataFrame with 'close' column and required OHLC data
            
        Returns:
            pd.DataFrame: DataFrame with additional columns [ema_fast, ema_slow, signal]
                         signal: 1=buy, -1=sell, 0=hold
        """
        result = df.copy()
        
        # Calculate EMAs
        result['ema_fast'] = self.calculator.calculate(result['close'], self.ema_fast)
        result['ema_slow'] = self.calculator.calculate(result['close'], self.ema_slow)
        
        # Generate signals
        result['signal'] = 0  # Default no signal
        
        # Find crossovers
        # Bullish crossover: fast crosses above slow
        bullish = (result['ema_fast'] > result['ema_slow']) & \
                  (result['ema_fast'].shift(1) <= result['ema_slow'].shift(1))
        
        # Bearish crossover: fast crosses below slow
        bearish = (result['ema_fast'] < result['ema_slow']) & \
                  (result['ema_fast'].shift(1) >= result['ema_slow'].shift(1))
        
        result.loc[bullish, 'signal'] = 1   # BUY
        result.loc[bearish, 'signal'] = -1  # SELL
        
        return result
