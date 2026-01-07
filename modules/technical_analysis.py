"""
Technical Analysis Engine
Implements RSI, MACD, Moving Averages, Bollinger Bands, and pattern recognition
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple


class TechnicalAnalyzer:
    """
    Comprehensive technical analysis engine for generating trading signals
    """

    def __init__(self, rsi_period: int = 14,
                 macd_params: Tuple[int, int, int] = (12, 26, 9),
                 bb_params: Tuple[int, float] = (20, 2.0)):
        """
        Initialize technical analyzer with customizable parameters

        Args:
            rsi_period: Period for RSI calculation
            macd_params: (fast, slow, signal) periods for MACD
            bb_params: (period, std_dev) for Bollinger Bands
        """
        self.rsi_period = rsi_period
        self.macd_fast, self.macd_slow, self.macd_signal = macd_params
        self.bb_period, self.bb_std = bb_params

    def calculate_rsi(self, df: pd.DataFrame, period: Optional[int] = None) -> pd.Series:
        """
        Calculate Relative Strength Index (RSI)

        Args:
            df: DataFrame with 'close' column
            period: RSI period (defaults to instance setting)

        Returns:
            Series with RSI values
        """
        period = period or self.rsi_period
        delta = df['close'].diff()

        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi

    def calculate_macd(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """
        Calculate MACD (Moving Average Convergence Divergence)

        Args:
            df: DataFrame with 'close' column

        Returns:
            Dictionary with 'macd', 'signal', and 'histogram' series
        """
        exp1 = df['close'].ewm(span=self.macd_fast, adjust=False).mean()
        exp2 = df['close'].ewm(span=self.macd_slow, adjust=False).mean()

        macd = exp1 - exp2
        signal = macd.ewm(span=self.macd_signal, adjust=False).mean()
        histogram = macd - signal

        return {
            'macd': macd,
            'signal': signal,
            'histogram': histogram
        }

    def calculate_bollinger_bands(self, df: pd.DataFrame) -> Dict[str, pd.Series]:
        """
        Calculate Bollinger Bands

        Args:
            df: DataFrame with 'close' column

        Returns:
            Dictionary with 'upper', 'middle', 'lower' bands
        """
        middle = df['close'].rolling(window=self.bb_period).mean()
        std = df['close'].rolling(window=self.bb_period).std()

        upper = middle + (std * self.bb_std)
        lower = middle - (std * self.bb_std)

        return {
            'upper': upper,
            'middle': middle,
            'lower': lower
        }

    def calculate_moving_averages(self, df: pd.DataFrame,
                                  periods: List[int] = [20, 50, 200]) -> Dict[str, pd.Series]:
        """
        Calculate Simple Moving Averages (SMA)

        Args:
            df: DataFrame with 'close' column
            periods: List of MA periods

        Returns:
            Dictionary with SMA series for each period
        """
        mas = {}
        for period in periods:
            mas[f'sma_{period}'] = df['close'].rolling(window=period).mean()

        return mas

    def calculate_ema(self, df: pd.DataFrame,
                     periods: List[int] = [12, 26, 50]) -> Dict[str, pd.Series]:
        """
        Calculate Exponential Moving Averages (EMA)

        Args:
            df: DataFrame with 'close' column
            periods: List of EMA periods

        Returns:
            Dictionary with EMA series for each period
        """
        emas = {}
        for period in periods:
            emas[f'ema_{period}'] = df['close'].ewm(span=period, adjust=False).mean()

        return emas

    def calculate_atr(self, df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Calculate Average True Range (ATR)

        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            period: ATR period

        Returns:
            Series with ATR values
        """
        high_low = df['high'] - df['low']
        high_close = np.abs(df['high'] - df['close'].shift())
        low_close = np.abs(df['low'] - df['close'].shift())

        ranges = pd.concat([high_low, high_close, low_close], axis=1)
        true_range = np.max(ranges, axis=1)

        atr = true_range.rolling(window=period).mean()

        return atr

    def calculate_stochastic(self, df: pd.DataFrame,
                            k_period: int = 14,
                            d_period: int = 3) -> Dict[str, pd.Series]:
        """
        Calculate Stochastic Oscillator

        Args:
            df: DataFrame with 'high', 'low', 'close' columns
            k_period: %K period
            d_period: %D period

        Returns:
            Dictionary with '%K' and '%D' series
        """
        low_min = df['low'].rolling(window=k_period).min()
        high_max = df['high'].rolling(window=k_period).max()

        k = 100 * ((df['close'] - low_min) / (high_max - low_min))
        d = k.rolling(window=d_period).mean()

        return {
            'stoch_k': k,
            'stoch_d': d
        }

    def detect_support_resistance(self, df: pd.DataFrame,
                                  window: int = 20,
                                  num_levels: int = 3) -> Dict[str, List[float]]:
        """
        Detect support and resistance levels using local extrema

        Args:
            df: DataFrame with 'high' and 'low' columns
            window: Window for finding local extrema
            num_levels: Number of levels to return

        Returns:
            Dictionary with 'support' and 'resistance' lists
        """
        # Find local maxima (resistance)
        resistance_points = []
        for i in range(window, len(df) - window):
            if df['high'].iloc[i] == df['high'].iloc[i - window:i + window + 1].max():
                resistance_points.append(df['high'].iloc[i])

        # Find local minima (support)
        support_points = []
        for i in range(window, len(df) - window):
            if df['low'].iloc[i] == df['low'].iloc[i - window:i + window + 1].min():
                support_points.append(df['low'].iloc[i])

        # Cluster and select top levels
        resistance = self._cluster_levels(resistance_points, num_levels)
        support = self._cluster_levels(support_points, num_levels)

        return {
            'resistance': sorted(resistance, reverse=True)[:num_levels],
            'support': sorted(support)[:num_levels]
        }

    def _cluster_levels(self, levels: List[float], num_clusters: int) -> List[float]:
        """
        Cluster price levels using simple grouping

        Args:
            levels: List of price levels
            num_clusters: Number of clusters to return

        Returns:
            List of clustered levels
        """
        if not levels:
            return []

        levels = sorted(levels)
        if len(levels) <= num_clusters:
            return levels

        # Simple clustering by proximity
        clusters = []
        current_cluster = [levels[0]]

        threshold = (max(levels) - min(levels)) * 0.02  # 2% threshold

        for level in levels[1:]:
            if level - current_cluster[-1] <= threshold:
                current_cluster.append(level)
            else:
                clusters.append(np.mean(current_cluster))
                current_cluster = [level]

        clusters.append(np.mean(current_cluster))

        # Return top num_clusters by frequency (approximated by cluster size)
        return clusters[-num_clusters:]

    def detect_chart_patterns(self, df: pd.DataFrame) -> Dict[str, bool]:
        """
        Detect common chart patterns (Murphy/Bulkowski)

        Args:
            df: DataFrame with OHLC data

        Returns:
            Dictionary of detected patterns
        """
        patterns = {}

        # Double bottom/top detection
        patterns['double_bottom'] = self._detect_double_bottom(df)
        patterns['double_top'] = self._detect_double_top(df)

        # Head and shoulders
        patterns['head_shoulders'] = self._detect_head_shoulders(df)
        patterns['inverse_head_shoulders'] = self._detect_inverse_head_shoulders(df)

        # Triangle patterns
        patterns['ascending_triangle'] = self._detect_ascending_triangle(df)
        patterns['descending_triangle'] = self._detect_descending_triangle(df)

        # Bullish/Bearish flags
        patterns['bullish_flag'] = self._detect_bullish_flag(df)
        patterns['bearish_flag'] = self._detect_bearish_flag(df)

        return patterns

    def _detect_double_bottom(self, df: pd.DataFrame, tolerance: float = 0.02) -> bool:
        """Detect double bottom pattern"""
        if len(df) < 50:
            return False

        recent = df.tail(50)
        lows = recent['low'].values

        # Find two significant lows
        local_mins = []
        for i in range(5, len(lows) - 5):
            if lows[i] == min(lows[i - 5:i + 5]):
                local_mins.append((i, lows[i]))

        if len(local_mins) >= 2:
            last_two = local_mins[-2:]
            diff = abs(last_two[0][1] - last_two[1][1]) / last_two[0][1]
            return diff <= tolerance

        return False

    def _detect_double_top(self, df: pd.DataFrame, tolerance: float = 0.02) -> bool:
        """Detect double top pattern"""
        if len(df) < 50:
            return False

        recent = df.tail(50)
        highs = recent['high'].values

        # Find two significant highs
        local_maxs = []
        for i in range(5, len(highs) - 5):
            if highs[i] == max(highs[i - 5:i + 5]):
                local_maxs.append((i, highs[i]))

        if len(local_maxs) >= 2:
            last_two = local_maxs[-2:]
            diff = abs(last_two[0][1] - last_two[1][1]) / last_two[0][1]
            return diff <= tolerance

        return False

    def _detect_head_shoulders(self, df: pd.DataFrame) -> bool:
        """Detect head and shoulders pattern"""
        if len(df) < 60:
            return False

        recent = df.tail(60)
        highs = recent['high'].values

        # Simplified detection: look for three peaks with middle one highest
        local_maxs = []
        for i in range(10, len(highs) - 10):
            if highs[i] == max(highs[i - 10:i + 10]):
                local_maxs.append((i, highs[i]))

        if len(local_maxs) >= 3:
            last_three = local_maxs[-3:]
            # Check if middle peak is highest
            if last_three[1][1] > last_three[0][1] and last_three[1][1] > last_three[2][1]:
                # Check if shoulders are roughly equal
                shoulder_diff = abs(last_three[0][1] - last_three[2][1]) / last_three[0][1]
                return shoulder_diff <= 0.05

        return False

    def _detect_inverse_head_shoulders(self, df: pd.DataFrame) -> bool:
        """Detect inverse head and shoulders pattern"""
        if len(df) < 60:
            return False

        recent = df.tail(60)
        lows = recent['low'].values

        # Simplified detection: look for three troughs with middle one lowest
        local_mins = []
        for i in range(10, len(lows) - 10):
            if lows[i] == min(lows[i - 10:i + 10]):
                local_mins.append((i, lows[i]))

        if len(local_mins) >= 3:
            last_three = local_mins[-3:]
            # Check if middle trough is lowest
            if last_three[1][1] < last_three[0][1] and last_three[1][1] < last_three[2][1]:
                # Check if shoulders are roughly equal
                shoulder_diff = abs(last_three[0][1] - last_three[2][1]) / last_three[0][1]
                return shoulder_diff <= 0.05

        return False

    def _detect_ascending_triangle(self, df: pd.DataFrame) -> bool:
        """Detect ascending triangle pattern"""
        if len(df) < 40:
            return False

        recent = df.tail(40)

        # Check for flat resistance and rising support
        highs = recent['high'].tail(20)
        lows = recent['low'].tail(20)

        # Resistance should be relatively flat
        high_std = highs.std() / highs.mean()

        # Support should be rising
        support_trend = np.polyfit(range(len(lows)), lows, 1)[0]

        return high_std < 0.02 and support_trend > 0

    def _detect_descending_triangle(self, df: pd.DataFrame) -> bool:
        """Detect descending triangle pattern"""
        if len(df) < 40:
            return False

        recent = df.tail(40)

        # Check for flat support and falling resistance
        highs = recent['high'].tail(20)
        lows = recent['low'].tail(20)

        # Support should be relatively flat
        low_std = lows.std() / lows.mean()

        # Resistance should be falling
        resistance_trend = np.polyfit(range(len(highs)), highs, 1)[0]

        return low_std < 0.02 and resistance_trend < 0

    def _detect_bullish_flag(self, df: pd.DataFrame) -> bool:
        """Detect bullish flag pattern"""
        if len(df) < 30:
            return False

        recent = df.tail(30)

        # Strong uptrend followed by slight downward consolidation
        first_half = recent.head(15)
        second_half = recent.tail(15)

        first_trend = (first_half['close'].iloc[-1] - first_half['close'].iloc[0]) / first_half['close'].iloc[0]
        second_trend = (second_half['close'].iloc[-1] - second_half['close'].iloc[0]) / second_half['close'].iloc[0]

        # First half should show strong uptrend, second half slight downtrend
        return first_trend > 0.05 and -0.03 < second_trend < 0

    def _detect_bearish_flag(self, df: pd.DataFrame) -> bool:
        """Detect bearish flag pattern"""
        if len(df) < 30:
            return False

        recent = df.tail(30)

        # Strong downtrend followed by slight upward consolidation
        first_half = recent.head(15)
        second_half = recent.tail(15)

        first_trend = (first_half['close'].iloc[-1] - first_half['close'].iloc[0]) / first_half['close'].iloc[0]
        second_trend = (second_half['close'].iloc[-1] - second_half['close'].iloc[0]) / second_half['close'].iloc[0]

        # First half should show strong downtrend, second half slight uptrend
        return first_trend < -0.05 and 0 < second_trend < 0.03

    def add_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add all technical indicators to DataFrame

        Args:
            df: DataFrame with OHLC data

        Returns:
            DataFrame with all indicators added
        """
        df = df.copy()

        # RSI
        df['rsi'] = self.calculate_rsi(df)

        # MACD
        macd = self.calculate_macd(df)
        df['macd'] = macd['macd']
        df['macd_signal'] = macd['signal']
        df['macd_hist'] = macd['histogram']

        # Bollinger Bands
        bb = self.calculate_bollinger_bands(df)
        df['bb_upper'] = bb['upper']
        df['bb_middle'] = bb['middle']
        df['bb_lower'] = bb['lower']

        # Moving Averages
        mas = self.calculate_moving_averages(df, [20, 50, 200])
        for key, value in mas.items():
            df[key] = value

        # EMAs
        emas = self.calculate_ema(df, [12, 26, 50])
        for key, value in emas.items():
            df[key] = value

        # ATR
        df['atr'] = self.calculate_atr(df)

        # Stochastic
        stoch = self.calculate_stochastic(df)
        df['stoch_k'] = stoch['stoch_k']
        df['stoch_d'] = stoch['stoch_d']

        return df

    def generate_signal_score(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Generate comprehensive signal score based on all indicators

        Args:
            df: DataFrame with all indicators

        Returns:
            Dictionary with signal information
        """
        if len(df) < 200:
            return {'action': 'HOLD', 'confidence': 0, 'reason': 'Insufficient data'}

        current = df.iloc[-1]
        prev = df.iloc[-2]

        bullish_signals = 0
        bearish_signals = 0
        total_signals = 0

        reasons = []

        # RSI Analysis
        total_signals += 1
        if current['rsi'] < 30:
            bullish_signals += 1
            reasons.append('RSI oversold (<30)')
        elif current['rsi'] > 70:
            bearish_signals += 1
            reasons.append('RSI overbought (>70)')
        elif 30 <= current['rsi'] < 50:
            bullish_signals += 0.5
        elif 50 < current['rsi'] <= 70:
            bearish_signals += 0.5

        # MACD Analysis
        total_signals += 1
        if current['macd'] > current['macd_signal'] and prev['macd'] <= prev['macd_signal']:
            bullish_signals += 1
            reasons.append('MACD bullish crossover')
        elif current['macd'] < current['macd_signal'] and prev['macd'] >= prev['macd_signal']:
            bearish_signals += 1
            reasons.append('MACD bearish crossover')
        elif current['macd'] > current['macd_signal']:
            bullish_signals += 0.5
        else:
            bearish_signals += 0.5

        # Bollinger Bands
        total_signals += 1
        if current['close'] < current['bb_lower']:
            bullish_signals += 1
            reasons.append('Price below lower BB')
        elif current['close'] > current['bb_upper']:
            bearish_signals += 1
            reasons.append('Price above upper BB')

        # Moving Average Trend
        total_signals += 1
        if 'sma_50' in current and 'sma_200' in current:
            if current['close'] > current['sma_50'] > current['sma_200']:
                bullish_signals += 1
                reasons.append('Golden cross formation')
            elif current['close'] < current['sma_50'] < current['sma_200']:
                bearish_signals += 1
                reasons.append('Death cross formation')

        # Stochastic
        total_signals += 1
        if current['stoch_k'] < 20:
            bullish_signals += 1
            reasons.append('Stochastic oversold')
        elif current['stoch_k'] > 80:
            bearish_signals += 1
            reasons.append('Stochastic overbought')

        # Price momentum
        total_signals += 1
        price_change = (current['close'] - df.iloc[-20]['close']) / df.iloc[-20]['close']
        if price_change > 0.05:
            bullish_signals += 0.5
            reasons.append('Strong upward momentum')
        elif price_change < -0.05:
            bearish_signals += 0.5
            reasons.append('Strong downward momentum')

        # Calculate confidence
        if bullish_signals > bearish_signals:
            action = 'BUY'
            confidence = (bullish_signals / total_signals) * 100
        elif bearish_signals > bullish_signals:
            action = 'SELL'
            confidence = (bearish_signals / total_signals) * 100
        else:
            action = 'HOLD'
            confidence = 50

        return {
            'action': action,
            'confidence': round(confidence, 2),
            'reasons': reasons,
            'bullish_signals': bullish_signals,
            'bearish_signals': bearish_signals
        }
