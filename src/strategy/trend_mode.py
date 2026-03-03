"""TrendMode strategy: SMA 9/26 crossover"""
import pandas as pd
import numpy as np


class TrendMode:
    """SMA crossover trend-following strategy (SMA short crosses above SMA long)

    Buy signal: SMA_short crosses above SMA_long
    Sell signal: SMA_short crosses below SMA_long
    """

    def __init__(self, sma_short=9, sma_long=26):
        self.sma_short = sma_short
        self.sma_long = sma_long

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        result['sma_short'] = result['close'].rolling(window=self.sma_short).mean()
        result['sma_long'] = result['close'].rolling(window=self.sma_long).mean()

        result['signal'] = 0

        bullish = (result['sma_short'] > result['sma_long']) & (
            result['sma_short'].shift(1) <= result['sma_long'].shift(1)
        )
        bearish = (result['sma_short'] < result['sma_long']) & (
            result['sma_short'].shift(1) >= result['sma_long'].shift(1)
        )

        result.loc[bullish, 'signal'] = 1
        result.loc[bearish, 'signal'] = -1

        return result
