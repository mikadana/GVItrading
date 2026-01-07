"""
Signal Generator
Combines technical analysis to generate actionable trading signals
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime


class SignalGenerator:
    """
    Generates comprehensive trading signals with entry/exit levels
    """

    def __init__(self, technical_analyzer):
        """
        Initialize signal generator

        Args:
            technical_analyzer: TechnicalAnalyzer instance
        """
        self.technical_analyzer = technical_analyzer

    def generate_signal(self, df: pd.DataFrame, asset: str) -> Optional[Dict[str, any]]:
        """
        Generate complete trading signal with all levels

        Args:
            df: DataFrame with OHLC data
            asset: Asset symbol

        Returns:
            Dictionary with complete signal information or None
        """
        if len(df) < 200:
            return None

        # Add all technical indicators
        df_analyzed = self.technical_analyzer.add_all_indicators(df)

        # Generate signal score
        signal_score = self.technical_analyzer.generate_signal_score(df_analyzed)

        # Only generate signals with confidence > 60%
        if signal_score['confidence'] < 60:
            return None

        current_price = df_analyzed['close'].iloc[-1]
        atr = df_analyzed['atr'].iloc[-1]

        # Determine entry price (slightly better than current for limit orders)
        if signal_score['action'] == 'BUY':
            entry_price = current_price * 0.998  # 0.2% below current
            stop_loss = self._calculate_stop_loss(df_analyzed, entry_price, 'BUY', atr)
            take_profit_levels = self._calculate_take_profit(entry_price, stop_loss, 'BUY')
        elif signal_score['action'] == 'SELL':
            entry_price = current_price * 1.002  # 0.2% above current
            stop_loss = self._calculate_stop_loss(df_analyzed, entry_price, 'SELL', atr)
            take_profit_levels = self._calculate_take_profit(entry_price, stop_loss, 'SELL')
        else:
            return None

        # Calculate risk/reward
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit_levels[0] - entry_price) if take_profit_levels else risk * 2
        rr_ratio = reward / risk if risk > 0 else 0

        # Get technical indicator values
        indicators = self._get_indicator_summary(df_analyzed)

        # Detect chart patterns
        patterns = self.technical_analyzer.detect_chart_patterns(df_analyzed)
        active_patterns = [pattern for pattern, detected in patterns.items() if detected]

        # Get support/resistance levels
        sr_levels = self.technical_analyzer.detect_support_resistance(df_analyzed)

        # Build comprehensive signal
        signal = {
            'asset': asset,
            'action': signal_score['action'],
            'confidence': signal_score['confidence'],
            'current_price': current_price,
            'entry_price': entry_price,
            'stop_loss': stop_loss,
            'take_profit_levels': take_profit_levels,
            'risk_reward_ratio': rr_ratio,
            'indicators': indicators,
            'reasoning': ', '.join(signal_score['reasons'][:3]),
            'patterns': active_patterns,
            'support_levels': sr_levels['support'],
            'resistance_levels': sr_levels['resistance'],
            'timestamp': datetime.now(),
            'timeframe_strength': self._assess_timeframe_strength(df_analyzed, signal_score['action'])
        }

        return signal

    def _calculate_stop_loss(self, df: pd.DataFrame, entry_price: float,
                            direction: str, atr: float) -> float:
        """
        Calculate intelligent stop loss using multiple methods

        Args:
            df: DataFrame with indicators
            entry_price: Entry price
            direction: 'BUY' or 'SELL'
            atr: Current ATR value

        Returns:
            Stop loss price
        """
        # Method 1: ATR-based (2x ATR)
        atr_stop = entry_price - (2 * atr) if direction == 'BUY' else entry_price + (2 * atr)

        # Method 2: Swing high/low
        if direction == 'BUY':
            swing_low = df['low'].tail(20).min()
            swing_stop = swing_low * 0.995  # 0.5% below swing low
        else:
            swing_high = df['high'].tail(20).max()
            swing_stop = swing_high * 1.005  # 0.5% above swing high

        # Method 3: Support/Resistance based
        sr_levels = self.technical_analyzer.detect_support_resistance(df)

        if direction == 'BUY' and sr_levels['support']:
            # Find nearest support below entry
            supports_below = [s for s in sr_levels['support'] if s < entry_price]
            sr_stop = supports_below[-1] * 0.995 if supports_below else atr_stop
        elif direction == 'SELL' and sr_levels['resistance']:
            # Find nearest resistance above entry
            resistances_above = [r for r in sr_levels['resistance'] if r > entry_price]
            sr_stop = resistances_above[0] * 1.005 if resistances_above else atr_stop
        else:
            sr_stop = atr_stop

        # Use the most conservative (furthest from entry) stop loss
        if direction == 'BUY':
            stop_loss = min(atr_stop, swing_stop, sr_stop)
            # But ensure stop loss is not too far (max 5%)
            max_stop = entry_price * 0.95
            stop_loss = max(stop_loss, max_stop)
        else:
            stop_loss = max(atr_stop, swing_stop, sr_stop)
            # But ensure stop loss is not too far (max 5%)
            max_stop = entry_price * 1.05
            stop_loss = min(stop_loss, max_stop)

        return stop_loss

    def _calculate_take_profit(self, entry_price: float, stop_loss: float,
                              direction: str, num_targets: int = 3) -> List[float]:
        """
        Calculate multiple take profit targets

        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            direction: 'BUY' or 'SELL'
            num_targets: Number of targets

        Returns:
            List of take profit prices
        """
        risk = abs(entry_price - stop_loss)

        targets = []
        risk_reward_ratios = [1.5, 2.5, 4.0]  # Multiple R:R levels

        for rr in risk_reward_ratios[:num_targets]:
            if direction == 'BUY':
                target = entry_price + (risk * rr)
            else:
                target = entry_price - (risk * rr)

            targets.append(target)

        return targets

    def _get_indicator_summary(self, df: pd.DataFrame) -> Dict[str, str]:
        """
        Get current values of key indicators

        Args:
            df: DataFrame with indicators

        Returns:
            Dictionary of indicator values
        """
        current = df.iloc[-1]

        indicators = {
            'RSI': f"{current['rsi']:.2f}",
            'MACD': 'Bullish' if current['macd'] > current['macd_signal'] else 'Bearish',
            'BB Position': self._calculate_bb_position(current),
            'Trend': self._determine_trend(df),
            'Stochastic': f"K={current['stoch_k']:.2f}",
            'Volume': 'High' if current['volume'] > df['volume'].tail(20).mean() else 'Normal'
        }

        return indicators

    def _calculate_bb_position(self, current: pd.Series) -> str:
        """Calculate position within Bollinger Bands"""
        if current['close'] < current['bb_lower']:
            return 'Below Lower Band'
        elif current['close'] > current['bb_upper']:
            return 'Above Upper Band'
        else:
            position = ((current['close'] - current['bb_lower']) /
                       (current['bb_upper'] - current['bb_lower']) * 100)
            return f"{position:.0f}% of range"

    def _determine_trend(self, df: pd.DataFrame) -> str:
        """Determine overall trend"""
        current = df.iloc[-1]

        if 'sma_50' in current and 'sma_200' in current:
            if current['close'] > current['sma_50'] > current['sma_200']:
                return 'Strong Uptrend'
            elif current['close'] > current['sma_50']:
                return 'Uptrend'
            elif current['close'] < current['sma_50'] < current['sma_200']:
                return 'Strong Downtrend'
            elif current['close'] < current['sma_50']:
                return 'Downtrend'

        return 'Ranging'

    def _assess_timeframe_strength(self, df: pd.DataFrame, direction: str) -> str:
        """
        Assess signal strength across multiple timeframes (simulated)

        Args:
            df: DataFrame with indicators
            direction: 'BUY' or 'SELL'

        Returns:
            Strength assessment
        """
        # Simulate multi-timeframe analysis using different period lookbacks
        short_term = self._analyze_period(df.tail(20), direction)
        medium_term = self._analyze_period(df.tail(50), direction)
        long_term = self._analyze_period(df.tail(100), direction)

        aligned_count = sum([short_term, medium_term, long_term])

        if aligned_count == 3:
            return 'All timeframes aligned'
        elif aligned_count == 2:
            return 'Multiple timeframes support'
        else:
            return 'Short-term signal only'

    def _analyze_period(self, df: pd.DataFrame, direction: str) -> bool:
        """
        Analyze if a period supports the direction

        Args:
            df: DataFrame subset
            direction: 'BUY' or 'SELL'

        Returns:
            True if period supports direction
        """
        if len(df) < 5:
            return False

        price_change = (df['close'].iloc[-1] - df['close'].iloc[0]) / df['close'].iloc[0]

        if direction == 'BUY':
            return price_change > 0
        else:
            return price_change < 0

    def generate_alert_priority(self, signals: List[Dict]) -> List[Dict]:
        """
        Prioritize signals for alert generation

        Args:
            signals: List of signal dictionaries

        Returns:
            Sorted list of signals by priority
        """
        def calculate_priority_score(signal):
            score = signal['confidence']

            # Boost for good risk/reward
            if signal['risk_reward_ratio'] > 3:
                score += 10
            elif signal['risk_reward_ratio'] > 2:
                score += 5

            # Boost for pattern detection
            if signal['patterns']:
                score += len(signal['patterns']) * 3

            # Boost for timeframe alignment
            if 'All timeframes' in signal['timeframe_strength']:
                score += 15
            elif 'Multiple timeframes' in signal['timeframe_strength']:
                score += 8

            return score

        # Add priority score to each signal
        for signal in signals:
            signal['priority_score'] = calculate_priority_score(signal)

        # Sort by priority score
        return sorted(signals, key=lambda x: x['priority_score'], reverse=True)

    def backtest_signal(self, df: pd.DataFrame, signal: Dict,
                       bars_forward: int = 50) -> Dict[str, any]:
        """
        Simple backtest of signal performance

        Args:
            df: Full DataFrame
            signal: Signal dictionary
            bars_forward: Bars to simulate forward

        Returns:
            Dictionary with backtest results
        """
        entry_price = signal['entry_price']
        stop_loss = signal['stop_loss']
        take_profit = signal['take_profit_levels'][0]

        # Get future prices
        future_prices = df['close'].tail(bars_forward)

        if len(future_prices) < 10:
            return {'status': 'Insufficient data'}

        hit_tp = False
        hit_sl = False
        bars_to_result = bars_forward

        for i, price in enumerate(future_prices):
            if signal['action'] == 'BUY':
                if price <= stop_loss:
                    hit_sl = True
                    bars_to_result = i
                    break
                elif price >= take_profit:
                    hit_tp = True
                    bars_to_result = i
                    break
            else:  # SELL
                if price >= stop_loss:
                    hit_sl = True
                    bars_to_result = i
                    break
                elif price <= take_profit:
                    hit_tp = True
                    bars_to_result = i
                    break

        if hit_tp:
            result = 'WIN'
            pnl_pct = abs(take_profit - entry_price) / entry_price * 100
        elif hit_sl:
            result = 'LOSS'
            pnl_pct = -abs(stop_loss - entry_price) / entry_price * 100
        else:
            result = 'PENDING'
            pnl_pct = (future_prices.iloc[-1] - entry_price) / entry_price * 100

        return {
            'status': result,
            'pnl_percentage': pnl_pct,
            'bars_to_result': bars_to_result,
            'hit_target': hit_tp,
            'hit_stop': hit_sl
        }

    def filter_signals_by_market_regime(self, signals: List[Dict],
                                       market_data: pd.DataFrame) -> List[Dict]:
        """
        Filter signals based on market regime

        Args:
            signals: List of signals
            market_data: Overall market data (e.g., SPY for stocks)

        Returns:
            Filtered list of signals
        """
        # Determine market regime
        if len(market_data) < 200:
            return signals  # Can't determine regime

        current_price = market_data['close'].iloc[-1]
        sma_200 = market_data['close'].rolling(200).mean().iloc[-1]

        if current_price > sma_200:
            market_regime = 'BULL'
        else:
            market_regime = 'BEAR'

        # Filter signals based on regime
        filtered_signals = []

        for signal in signals:
            # In bull markets, prefer BUY signals
            # In bear markets, prefer SELL signals
            if market_regime == 'BULL' and signal['action'] == 'BUY':
                signal['confidence'] += 5  # Boost confidence
                filtered_signals.append(signal)
            elif market_regime == 'BEAR' and signal['action'] == 'SELL':
                signal['confidence'] += 5  # Boost confidence
                filtered_signals.append(signal)
            elif signal['confidence'] >= 75:
                # Only include counter-trend signals if very strong
                filtered_signals.append(signal)

        return filtered_signals
