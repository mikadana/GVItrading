"""
Data Fetcher Utility
Fetches market data from various sources (Yahoo Finance, APIs, etc.)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict
import warnings
warnings.filterwarnings('ignore')


class DataFetcher:
    """
    Unified data fetcher for market data
    """

    def __init__(self):
        """Initialize data fetcher"""
        self.cache = {}
        self.commodity_symbols = {
            'SOYBEAN': 'ZS=F',
            'CORN': 'ZC=F',
            'WHEAT': 'ZW=F',
            'COFFEE': 'KC=F',
            'SUGAR': 'SB=F',
            'COTTON': 'CT=F',
            'CRUDE_OIL': 'CL=F',
            'GOLD': 'GC=F',
            'SILVER': 'SI=F',
            'NATURAL_GAS': 'NG=F'
        }

    def get_market_data(self, symbol: str, timeframe: str = '1d',
                       lookback_days: int = 90) -> Optional[pd.DataFrame]:
        """
        Fetch market data for a symbol

        Args:
            symbol: Asset symbol (e.g., 'BTC-USD', 'SOYBEAN')
            timeframe: Timeframe ('1h', '4h', '1d', '1wk')
            lookback_days: Number of days to look back

        Returns:
            DataFrame with OHLCV data
        """
        # Convert commodity names to ticker symbols
        if symbol in self.commodity_symbols:
            symbol = self.commodity_symbols[symbol]

        cache_key = f"{symbol}_{timeframe}_{lookback_days}"

        # Check cache
        if cache_key in self.cache:
            cached_data, cached_time = self.cache[cache_key]
            if datetime.now() - cached_time < timedelta(minutes=15):
                return cached_data

        try:
            # Try to use yfinance
            import yfinance as yf

            # Calculate period
            end_date = datetime.now()
            start_date = end_date - timedelta(days=lookback_days)

            # Map timeframe to yfinance interval
            interval_map = {
                '1h': '1h',
                '4h': '4h',
                '1d': '1d',
                '1wk': '1wk'
            }

            interval = interval_map.get(timeframe, '1d')

            # Fetch data
            ticker = yf.Ticker(symbol)
            df = ticker.history(start=start_date, end=end_date, interval=interval)

            if df.empty:
                print(f"No data returned for {symbol}")
                return None

            # Standardize column names
            df.columns = [col.lower() for col in df.columns]

            # Ensure required columns exist
            required_cols = ['open', 'high', 'low', 'close', 'volume']
            for col in required_cols:
                if col not in df.columns:
                    print(f"Missing column {col} for {symbol}")
                    return None

            # Remove timezone info if present
            if df.index.tz is not None:
                df.index = df.index.tz_localize(None)

            # Cache the data
            self.cache[cache_key] = (df, datetime.now())

            return df

        except ImportError:
            print("yfinance not installed. Using simulated data.")
            return self._generate_simulated_data(symbol, lookback_days)

        except Exception as e:
            print(f"Error fetching data for {symbol}: {e}")
            return self._generate_simulated_data(symbol, lookback_days)

    def _generate_simulated_data(self, symbol: str, days: int) -> pd.DataFrame:
        """
        Generate simulated market data for testing

        Args:
            symbol: Asset symbol
            days: Number of days

        Returns:
            DataFrame with simulated OHLCV data
        """
        np.random.seed(hash(symbol) % 2**32)

        dates = pd.date_range(end=datetime.now(), periods=days, freq='D')

        # Starting price based on asset type
        if 'BTC' in symbol:
            base_price = 45000
            volatility = 0.03
        elif 'ETH' in symbol:
            base_price = 2500
            volatility = 0.04
        elif symbol in self.commodity_symbols.values():
            base_price = 500
            volatility = 0.02
        else:
            base_price = 100
            volatility = 0.02

        # Generate price series with trend and noise
        returns = np.random.normal(0.0005, volatility, days)
        prices = base_price * (1 + returns).cumprod()

        # Generate OHLC data
        data = {
            'open': prices * (1 + np.random.uniform(-0.01, 0.01, days)),
            'high': prices * (1 + np.random.uniform(0, 0.02, days)),
            'low': prices * (1 - np.random.uniform(0, 0.02, days)),
            'close': prices,
            'volume': np.random.uniform(1000000, 5000000, days)
        }

        df = pd.DataFrame(data, index=dates)

        # Ensure high is highest and low is lowest
        df['high'] = df[['open', 'high', 'close']].max(axis=1)
        df['low'] = df[['open', 'low', 'close']].min(axis=1)

        return df

    def get_multiple_assets(self, symbols: list, timeframe: str = '1d',
                           lookback_days: int = 90) -> Dict[str, pd.DataFrame]:
        """
        Fetch data for multiple assets

        Args:
            symbols: List of asset symbols
            timeframe: Timeframe
            lookback_days: Lookback period

        Returns:
            Dictionary mapping symbols to DataFrames
        """
        data_dict = {}

        for symbol in symbols:
            df = self.get_market_data(symbol, timeframe, lookback_days)
            if df is not None:
                data_dict[symbol] = df

        return data_dict

    def get_realtime_price(self, symbol: str) -> Optional[float]:
        """
        Get current/latest price for symbol

        Args:
            symbol: Asset symbol

        Returns:
            Current price or None
        """
        # Convert commodity names
        if symbol in self.commodity_symbols:
            symbol = self.commodity_symbols[symbol]

        try:
            import yfinance as yf

            ticker = yf.Ticker(symbol)
            data = ticker.history(period='1d', interval='1m')

            if not data.empty:
                return data['Close'].iloc[-1]

        except Exception as e:
            print(f"Error fetching realtime price for {symbol}: {e}")

        # Fallback to last close from daily data
        df = self.get_market_data(symbol, '1d', 5)
        if df is not None and not df.empty:
            return df['close'].iloc[-1]

        return None

    def get_asset_info(self, symbol: str) -> Dict[str, any]:
        """
        Get asset information and metadata

        Args:
            symbol: Asset symbol

        Returns:
            Dictionary with asset info
        """
        if symbol in self.commodity_symbols:
            display_symbol = self.commodity_symbols[symbol]
            asset_type = 'Commodity'
        elif 'USD' in symbol or 'USDT' in symbol:
            display_symbol = symbol
            asset_type = 'Cryptocurrency'
        else:
            display_symbol = symbol
            asset_type = 'Unknown'

        try:
            import yfinance as yf

            ticker = yf.Ticker(display_symbol)
            info = ticker.info

            return {
                'symbol': symbol,
                'display_symbol': display_symbol,
                'name': info.get('longName', symbol),
                'asset_type': asset_type,
                'currency': info.get('currency', 'USD'),
                'exchange': info.get('exchange', 'Unknown')
            }

        except Exception:
            return {
                'symbol': symbol,
                'display_symbol': display_symbol,
                'name': symbol,
                'asset_type': asset_type,
                'currency': 'USD',
                'exchange': 'Unknown'
            }

    def validate_symbol(self, symbol: str) -> bool:
        """
        Check if symbol is valid and has data

        Args:
            symbol: Asset symbol

        Returns:
            True if valid, False otherwise
        """
        df = self.get_market_data(symbol, '1d', 5)
        return df is not None and not df.empty

    def clear_cache(self):
        """Clear cached data"""
        self.cache = {}

    def get_correlation_matrix(self, symbols: list, timeframe: str = '1d',
                               lookback_days: int = 90) -> pd.DataFrame:
        """
        Calculate correlation matrix for multiple assets

        Args:
            symbols: List of symbols
            timeframe: Timeframe
            lookback_days: Lookback period

        Returns:
            Correlation matrix DataFrame
        """
        data_dict = self.get_multiple_assets(symbols, timeframe, lookback_days)

        if len(data_dict) < 2:
            return pd.DataFrame()

        # Calculate returns for each asset
        returns_dict = {}
        for symbol, df in data_dict.items():
            returns = df['close'].pct_change().dropna()
            returns_dict[symbol] = returns

        # Create returns DataFrame
        returns_df = pd.DataFrame(returns_dict)
        returns_df = returns_df.dropna()

        # Calculate correlation
        correlation_matrix = returns_df.corr()

        return correlation_matrix
