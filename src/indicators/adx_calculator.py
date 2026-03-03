"""ADX (Average Directional Index) indicator calculator"""
import pandas as pd
import numpy as np


class ADXCalculator:
    """Calculate ADX (Average Directional Index) for trend strength"""
    
    def calculate(self, df, period=14):
        """
        Calculate ADX for a given DataFrame with OHLC data.
        
        Args:
            df (pd.DataFrame): DataFrame with 'high', 'low', 'close' columns
            period (int): ADX period (default 14)
            
        Returns:
            pd.Series: ADX values
        """
        high = df['high'].values
        low = df['low'].values
        close = df['close'].values
        
        # Calculate True Range (TR)
        tr1 = high - low
        tr2 = np.abs(high - np.roll(close, 1))
        tr3 = np.abs(low - np.roll(close, 1))
        
        tr = np.maximum(tr1, np.maximum(tr2, tr3))
        tr = tr.copy()  # Make a copy to allow modification
        tr[0] = tr1[0]  # First TR is just high - low
        
        # Calculate ATR (Average True Range) using SMA for simplicity
        atr = pd.Series(tr).rolling(window=period).mean().values.copy()
        atr[atr == 0] = 1e-10  # Avoid division by zero
        
        # Calculate Plus DM and Minus DM (directional movement)
        plus_dm = np.zeros_like(high)
        minus_dm = np.zeros_like(high)
        
        for i in range(1, len(high)):
            up = high[i] - high[i-1]
            dn = low[i-1] - low[i]
            
            if up > dn and up > 0:
                plus_dm[i] = up
            else:
                plus_dm[i] = 0
                
            if dn > up and dn > 0:
                minus_dm[i] = dn
            else:
                minus_dm[i] = 0
        
        # Smooth using SMA
        plus_dm_smooth = pd.Series(plus_dm).rolling(window=period).mean().values
        minus_dm_smooth = pd.Series(minus_dm).rolling(window=period).mean().values
        
        # Handle NaN values
        plus_dm_smooth = np.nan_to_num(plus_dm_smooth, nan=0.0)
        minus_dm_smooth = np.nan_to_num(minus_dm_smooth, nan=0.0)
        atr = np.nan_to_num(atr, nan=1.0)
        
        # Calculate DI+ and DI-
        di_plus = 100 * (plus_dm_smooth / atr)
        di_minus = 100 * (minus_dm_smooth / atr)
        
        # Replace inf with reasonable values
        di_plus = np.nan_to_num(di_plus, nan=0.0, posinf=50.0, neginf=0.0)
        di_minus = np.nan_to_num(di_minus, nan=0.0, posinf=50.0, neginf=0.0)
        
        # Calculate DX
        di_sum = di_plus + di_minus
        di_sum = np.where(di_sum == 0, 1e-10, di_sum)  # Avoid division by zero
        dx = 100 * np.abs(di_plus - di_minus) / di_sum
        dx = np.nan_to_num(dx, nan=0.0)
        
        # Calculate ADX as SMA of DX
        adx = pd.Series(dx).rolling(window=period).mean().values
        adx = np.nan_to_num(adx, nan=0.0)
        
        return pd.Series(adx, index=df.index)
