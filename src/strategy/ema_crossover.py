"""EMA Crossover Trading Strategy with Trend & Strength Filters"""
import pandas as pd
import numpy as np
from src.indicators.ema_calculator import EMACalculator
from src.indicators.adx_calculator import ADXCalculator


class EMACrossoverStrategy:
    """
    Enhanced EMA Crossover Strategy with Trend and Strength Filters.
    
    Filters:
    - Trend Filter: Price must be above SMA 200 for long trades
    - Strength Filter: ADX must be > 25 for strong trend confirmation
    - Break-even: Move SL to entry price when profit reaches +4%
    
    Signals:
    - BUY (1): When fast EMA crosses above slow EMA AND price > SMA200 AND ADX > 25
    - SELL (-1): When fast EMA crosses below slow EMA
    - HOLD (0): No signal
    """
    
    def __init__(self, ema_fast=9, ema_slow=21, sma_trend=200, adx_period=14, adx_threshold=25):
        """
        Initialize the strategy.
        
        Args:
            ema_fast (int): Period for fast EMA
            ema_slow (int): Period for slow EMA
            sma_trend (int): Period for trend SMA (200)
            adx_period (int): Period for ADX calculation
            adx_threshold (float): Minimum ADX for strong trend (25)
        """
        self.ema_fast = ema_fast
        self.ema_slow = ema_slow
        self.sma_trend = sma_trend
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold
        self.ema_calculator = EMACalculator()
        self.adx_calculator = ADXCalculator()
        
    def generate_signals(self, df):
        """
        Generate trading signals based on EMA crossover with filters.
        
        Args:
            df (pd.DataFrame): DataFrame with 'close', 'high', 'low' columns
            
        Returns:
            pd.DataFrame: DataFrame with additional columns [ema_fast, ema_slow, sma_trend, adx, signal]
        """
        result = df.copy()
        
        # Calculate EMAs
        result['ema_fast'] = self.ema_calculator.calculate(result['close'], self.ema_fast)
        result['ema_slow'] = self.ema_calculator.calculate(result['close'], self.ema_slow)
        
        # Calculate SMA 200 (trend filter) only if enabled
        if self.sma_trend is not None:
            result['sma_trend'] = result['close'].rolling(window=self.sma_trend).mean()
        else:
            result['sma_trend'] = np.nan
        
        # Calculate ADX (strength filter)
        result['adx'] = self.adx_calculator.calculate(result, period=self.adx_period)
        
        # Generate signals
        result['signal'] = 0  # Default no signal
        
        # Find crossovers
        # Bullish crossover: fast crosses above slow
        bullish = (result['ema_fast'] > result['ema_slow']) & \
                  (result['ema_fast'].shift(1) <= result['ema_slow'].shift(1))
        
        # Bearish crossover: fast crosses below slow
        bearish = (result['ema_fast'] < result['ema_slow']) & \
                  (result['ema_fast'].shift(1) >= result['ema_slow'].shift(1))
        
        # Apply filters for BUY signals
        # Trend filter: only apply if SMA_TREND is configured
        if self.sma_trend is not None:
            trend_filter = result['close'] > result['sma_trend']  # Price above SMA200
        else:
            trend_filter = pd.Series(True, index=result.index)  # Disable trend filter
            
        strength_filter = result['adx'] > self.adx_threshold  # ADX > 20
        
        # BUY: Bullish crossover + trend filter (if enabled) + strong ADX
        buy_signal = bullish & trend_filter & strength_filter
        result.loc[buy_signal, 'signal'] = 1
        
        # SELL: Bearish crossover (no filters for exit)
        result.loc[bearish, 'signal'] = -1
        
        return result

