"""ReversionMode strategy: RSI < 25 AND SMA200 condition"""
import pandas as pd
import numpy as np


class ReversionMode:
    """Mean-reversion strategy: buy when RSI < threshold and (optional) below SMA200"""

    def __init__(self, rsi_period=14, rsi_threshold=25, sma_trend=200, require_below_sma=True):
        self.rsi_period = rsi_period
        self.rsi_threshold = rsi_threshold
        self.sma_trend = sma_trend
        self.require_below_sma = require_below_sma

    def _rsi(self, series: pd.Series) -> pd.Series:
        delta = series.diff()
        up = delta.clip(lower=0)
        down = -1 * delta.clip(upper=0)

        ma_up = up.rolling(window=self.rsi_period).mean()
        ma_down = down.rolling(window=self.rsi_period).mean()
        rs = ma_up / ma_down.replace(0, 1e-10)
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        result = df.copy()
        result['rsi'] = self._rsi(result['close'])

        if self.sma_trend is not None:
            result['sma_trend'] = result['close'].rolling(window=self.sma_trend).mean()
        else:
            result['sma_trend'] = np.nan

        result['signal'] = 0

        # Buy when RSI < threshold and (optionally) price below SMA200
        cond_rsi = result['rsi'] < self.rsi_threshold
        if self.require_below_sma and self.sma_trend is not None:
            cond_sma = result['close'] < result['sma_trend']
            buy = cond_rsi & cond_sma
        else:
            buy = cond_rsi

        # Sell when RSI recovers above 50 or crosses above SMA
        sell = (result['rsi'] > 50) | (result['close'] > result['sma_trend'])

        result.loc[buy, 'signal'] = 1
        result.loc[sell, 'signal'] = -1

        return result
