"""
Risk Management Calculator
Implements VaR calculations, position sizing, and portfolio risk analysis
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from scipy import stats


class RiskManager:
    """
    Comprehensive risk management system with VaR and position sizing
    """

    def __init__(self, account_size: float, risk_per_trade: float,
                 var_confidence: int = 95, var_horizon: int = 1):
        """
        Initialize risk manager

        Args:
            account_size: Total account size in dollars
            risk_per_trade: Maximum risk per trade as percentage
            var_confidence: Confidence level for VaR (90, 95, 99)
            var_horizon: Time horizon for VaR in days
        """
        self.account_size = account_size
        self.risk_per_trade = risk_per_trade
        self.var_confidence = var_confidence
        self.var_horizon = var_horizon

        # Z-scores for confidence levels
        self.z_scores = {
            90: 1.645,
            95: 1.96,
            99: 2.576
        }

    def calculate_var(self, df: pd.DataFrame, method: str = 'historical',
                     position_value: Optional[float] = None) -> Dict[str, float]:
        """
        Calculate Value at Risk (VaR)

        Args:
            df: DataFrame with price data
            method: 'historical', 'parametric', or 'monte_carlo'
            position_value: Position size (defaults to account_size)

        Returns:
            Dictionary with VaR calculations
        """
        if position_value is None:
            position_value = self.account_size

        # Calculate returns
        returns = df['close'].pct_change().dropna()

        if method == 'historical':
            var_result = self._var_historical(returns, position_value)
        elif method == 'parametric':
            var_result = self._var_parametric(returns, position_value)
        elif method == 'monte_carlo':
            var_result = self._var_monte_carlo(returns, position_value)
        else:
            raise ValueError(f"Unknown VaR method: {method}")

        # Add additional risk metrics
        var_result['volatility'] = returns.std() * np.sqrt(252)  # Annualized
        var_result['max_drawdown'] = self._calculate_max_drawdown(df)
        var_result['sharpe_ratio'] = self._calculate_sharpe_ratio(returns)

        return var_result

    def _var_historical(self, returns: pd.Series, position_value: float) -> Dict[str, float]:
        """
        Historical VaR calculation

        Args:
            returns: Series of returns
            position_value: Position size

        Returns:
            Dictionary with VaR amount and percentage
        """
        # Adjust returns for time horizon
        if self.var_horizon > 1:
            returns = returns.rolling(window=self.var_horizon).sum().dropna()

        # Calculate VaR at confidence level
        var_percentile = 100 - self.var_confidence
        var_return = np.percentile(returns, var_percentile)

        var_amount = abs(var_return * position_value)
        var_percentage = abs(var_return)

        return {
            'var_amount': var_amount,
            'var_percentage': var_percentage,
            'method': 'historical',
            'confidence': self.var_confidence,
            'horizon': self.var_horizon
        }

    def _var_parametric(self, returns: pd.Series, position_value: float) -> Dict[str, float]:
        """
        Parametric (Variance-Covariance) VaR calculation

        Args:
            returns: Series of returns
            position_value: Position size

        Returns:
            Dictionary with VaR amount and percentage
        """
        # Calculate mean and standard deviation
        mean_return = returns.mean()
        std_return = returns.std()

        # Adjust for time horizon
        horizon_mean = mean_return * self.var_horizon
        horizon_std = std_return * np.sqrt(self.var_horizon)

        # Calculate VaR using normal distribution
        z_score = self.z_scores[self.var_confidence]
        var_return = horizon_mean - (z_score * horizon_std)

        var_amount = abs(var_return * position_value)
        var_percentage = abs(var_return)

        return {
            'var_amount': var_amount,
            'var_percentage': var_percentage,
            'method': 'parametric',
            'confidence': self.var_confidence,
            'horizon': self.var_horizon
        }

    def _var_monte_carlo(self, returns: pd.Series, position_value: float,
                        num_simulations: int = 10000) -> Dict[str, float]:
        """
        Monte Carlo VaR calculation

        Args:
            returns: Series of returns
            position_value: Position size
            num_simulations: Number of Monte Carlo simulations

        Returns:
            Dictionary with VaR amount and percentage
        """
        # Calculate parameters
        mean_return = returns.mean()
        std_return = returns.std()

        # Run Monte Carlo simulations
        simulated_returns = np.random.normal(
            mean_return * self.var_horizon,
            std_return * np.sqrt(self.var_horizon),
            num_simulations
        )

        # Calculate VaR at confidence level
        var_percentile = 100 - self.var_confidence
        var_return = np.percentile(simulated_returns, var_percentile)

        var_amount = abs(var_return * position_value)
        var_percentage = abs(var_return)

        return {
            'var_amount': var_amount,
            'var_percentage': var_percentage,
            'method': 'monte_carlo',
            'confidence': self.var_confidence,
            'horizon': self.var_horizon,
            'simulations': num_simulations
        }

    def calculate_position_size(self, entry_price: float, stop_loss: float,
                               custom_risk: Optional[float] = None) -> Dict[str, float]:
        """
        Calculate optimal position size based on risk parameters

        Args:
            entry_price: Entry price for the position
            stop_loss: Stop loss price
            custom_risk: Custom risk percentage (overrides default)

        Returns:
            Dictionary with position sizing details
        """
        risk_percentage = custom_risk or self.risk_per_trade
        risk_amount = self.account_size * (risk_percentage / 100)

        # Calculate risk per share/unit
        risk_per_unit = abs(entry_price - stop_loss)

        if risk_per_unit == 0:
            return {
                'shares': 0,
                'position_value': 0,
                'risk_amount': 0,
                'error': 'Entry and stop loss cannot be the same'
            }

        # Calculate number of shares
        shares = risk_amount / risk_per_unit

        # Calculate position value
        position_value = shares * entry_price

        # Check if position exceeds account size
        if position_value > self.account_size:
            shares = self.account_size / entry_price
            position_value = self.account_size
            actual_risk = shares * risk_per_unit
            warning = 'Position size limited by account size'
        else:
            actual_risk = risk_amount
            warning = None

        return {
            'shares': shares,
            'position_value': position_value,
            'risk_amount': actual_risk,
            'risk_percentage': (actual_risk / self.account_size) * 100,
            'risk_per_unit': risk_per_unit,
            'warning': warning
        }

    def calculate_portfolio_var(self, assets: List[str], data_fetcher,
                               timeframe: str, lookback_days: int) -> Dict[str, any]:
        """
        Calculate portfolio-level VaR with correlation analysis

        Args:
            assets: List of asset symbols
            data_fetcher: DataFetcher instance
            timeframe: Timeframe for data
            lookback_days: Lookback period

        Returns:
            Dictionary with portfolio VaR and correlation analysis
        """
        # Fetch data for all assets
        returns_dict = {}

        for asset in assets:
            try:
                df = data_fetcher.get_market_data(asset, timeframe, lookback_days)
                if df is not None and len(df) > 20:
                    returns = df['close'].pct_change().dropna()
                    returns_dict[asset] = returns
            except Exception:
                continue

        if len(returns_dict) < 2:
            return {
                'total_var': 0,
                'diversification_benefit': 0,
                'correlation_level': 'N/A',
                'error': 'Insufficient assets for portfolio analysis'
            }

        # Create returns DataFrame
        returns_df = pd.DataFrame(returns_dict)
        returns_df = returns_df.dropna()

        # Calculate correlation matrix
        correlation_matrix = returns_df.corr()

        # Calculate average correlation
        avg_correlation = correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].mean()

        # Portfolio weights (equal weight for simplicity)
        weights = np.array([1.0 / len(assets)] * len(assets))

        # Calculate portfolio returns
        portfolio_returns = (returns_df * weights).sum(axis=1)

        # Individual VaRs
        individual_vars = []
        for asset in returns_df.columns:
            var_result = self._var_historical(returns_df[asset], self.account_size / len(assets))
            individual_vars.append(var_result['var_amount'])

        sum_individual_vars = sum(individual_vars)

        # Portfolio VaR
        portfolio_var_result = self._var_historical(portfolio_returns, self.account_size)
        portfolio_var = portfolio_var_result['var_amount']

        # Diversification benefit
        diversification_benefit = (sum_individual_vars - portfolio_var) / sum_individual_vars if sum_individual_vars > 0 else 0

        # Correlation level assessment
        if avg_correlation > 0.7:
            correlation_level = 'High (Limited Diversification)'
        elif avg_correlation > 0.4:
            correlation_level = 'Moderate'
        else:
            correlation_level = 'Low (Good Diversification)'

        return {
            'total_var': portfolio_var,
            'individual_vars_sum': sum_individual_vars,
            'diversification_benefit': diversification_benefit,
            'correlation_matrix': correlation_matrix,
            'avg_correlation': avg_correlation,
            'correlation_level': correlation_level,
            'portfolio_volatility': portfolio_returns.std() * np.sqrt(252)
        }

    def _calculate_max_drawdown(self, df: pd.DataFrame) -> float:
        """
        Calculate maximum drawdown

        Args:
            df: DataFrame with price data

        Returns:
            Maximum drawdown as decimal
        """
        cumulative = (1 + df['close'].pct_change()).cumprod()
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max

        return drawdown.min()

    def _calculate_sharpe_ratio(self, returns: pd.Series, risk_free_rate: float = 0.02) -> float:
        """
        Calculate Sharpe ratio

        Args:
            returns: Series of returns
            risk_free_rate: Annual risk-free rate

        Returns:
            Sharpe ratio
        """
        # Annualize returns
        annual_return = returns.mean() * 252
        annual_std = returns.std() * np.sqrt(252)

        if annual_std == 0:
            return 0

        sharpe = (annual_return - risk_free_rate) / annual_std

        return sharpe

    def calculate_kelly_criterion(self, win_rate: float, avg_win: float,
                                  avg_loss: float) -> float:
        """
        Calculate Kelly Criterion for optimal position sizing

        Args:
            win_rate: Historical win rate (0-1)
            avg_win: Average winning trade amount
            avg_loss: Average losing trade amount

        Returns:
            Kelly percentage (0-1)
        """
        if avg_loss == 0:
            return 0

        win_loss_ratio = avg_win / abs(avg_loss)

        kelly = (win_rate * win_loss_ratio - (1 - win_rate)) / win_loss_ratio

        # Use half-Kelly for safety
        return max(0, min(kelly * 0.5, 0.25))  # Cap at 25%

    def calculate_risk_reward_ratio(self, entry: float, stop_loss: float,
                                   take_profit: float) -> float:
        """
        Calculate risk/reward ratio

        Args:
            entry: Entry price
            stop_loss: Stop loss price
            take_profit: Take profit price

        Returns:
            Risk/reward ratio
        """
        risk = abs(entry - stop_loss)
        reward = abs(take_profit - entry)

        if risk == 0:
            return 0

        return reward / risk

    def suggest_stop_loss(self, df: pd.DataFrame, entry_price: float,
                         method: str = 'atr') -> float:
        """
        Suggest stop loss level based on various methods

        Args:
            df: DataFrame with price data
            entry_price: Entry price
            method: 'atr', 'percentage', or 'support_resistance'

        Returns:
            Suggested stop loss price
        """
        if method == 'atr':
            # Use ATR-based stop loss (2x ATR)
            high_low = df['high'] - df['low']
            high_close = np.abs(df['high'] - df['close'].shift())
            low_close = np.abs(df['low'] - df['close'].shift())

            ranges = pd.concat([high_low, high_close, low_close], axis=1)
            true_range = np.max(ranges, axis=1)
            atr = true_range.rolling(window=14).mean().iloc[-1]

            stop_loss = entry_price - (2 * atr)

        elif method == 'percentage':
            # Use fixed percentage (2%)
            stop_loss = entry_price * 0.98

        elif method == 'support_resistance':
            # Use recent swing low
            recent_low = df['low'].tail(20).min()
            stop_loss = recent_low * 0.99  # Slightly below support

        else:
            raise ValueError(f"Unknown stop loss method: {method}")

        return stop_loss

    def suggest_take_profit(self, entry_price: float, stop_loss: float,
                           risk_reward_ratio: float = 2.0,
                           num_targets: int = 3) -> List[float]:
        """
        Suggest multiple take profit levels

        Args:
            entry_price: Entry price
            stop_loss: Stop loss price
            risk_reward_ratio: Base risk/reward ratio
            num_targets: Number of take profit targets

        Returns:
            List of take profit prices
        """
        risk = abs(entry_price - stop_loss)

        targets = []
        for i in range(1, num_targets + 1):
            rr = risk_reward_ratio * (i * 0.7)  # Scaled targets
            if entry_price > stop_loss:  # Long position
                target = entry_price + (risk * rr)
            else:  # Short position
                target = entry_price - (risk * rr)

            targets.append(target)

        return targets

    def assess_trade_quality(self, win_rate: float, avg_rr: float,
                            num_trades: int) -> Dict[str, any]:
        """
        Assess overall trading system quality

        Args:
            win_rate: Win rate (0-1)
            avg_rr: Average risk/reward ratio
            num_trades: Number of trades in sample

        Returns:
            Dictionary with quality metrics
        """
        # Calculate expectancy
        expectancy = (win_rate * avg_rr) - (1 - win_rate)

        # System Quality Number (SQN)
        if num_trades > 0:
            sqn = (expectancy * np.sqrt(num_trades)) / 1.0  # Simplified
        else:
            sqn = 0

        # Quality assessment
        if sqn > 3:
            quality = 'Excellent'
        elif sqn > 2:
            quality = 'Good'
        elif sqn > 1:
            quality = 'Average'
        else:
            quality = 'Poor'

        return {
            'expectancy': expectancy,
            'sqn': sqn,
            'quality': quality,
            'min_win_rate': 1 / (1 + avg_rr),  # Breakeven win rate
            'profit_potential': expectancy * 100  # Per trade %
        }
