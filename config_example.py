"""
Configuration Example File
Copy this to config.py and add your API keys
"""

# API Keys (optional - for enhanced functionality)
API_KEYS = {
    # USDA NASS API Key
    # Get yours at: https://quickstats.nass.usda.gov/api
    'USDA_API_KEY': 'your_usda_api_key_here',

    # Weather API Keys
    'OPENWEATHER_API_KEY': 'your_openweather_key_here',
    'WEATHERAPI_KEY': 'your_weatherapi_key_here',

    # News/Sentiment APIs (optional)
    'NEWS_API_KEY': 'your_news_api_key_here',

    # Broker APIs for automated trading (optional)
    'ALPACA_API_KEY': 'your_alpaca_key_here',
    'ALPACA_SECRET_KEY': 'your_alpaca_secret_here',
    'INTERACTIVE_BROKERS_KEY': 'your_ib_key_here',
}

# Trading Parameters
TRADING_CONFIG = {
    'default_account_size': 10000,
    'default_risk_per_trade': 2.0,  # Percentage
    'max_risk_per_trade': 5.0,
    'max_open_positions': 10,
    'default_var_confidence': 95,
    'default_var_horizon': 1,
}

# Technical Analysis Parameters
TECHNICAL_CONFIG = {
    'rsi_period': 14,
    'macd_fast': 12,
    'macd_slow': 26,
    'macd_signal': 9,
    'bb_period': 20,
    'bb_std': 2.0,
    'atr_period': 14,
    'stochastic_k': 14,
    'stochastic_d': 3,
}

# Data Fetching Configuration
DATA_CONFIG = {
    'cache_expiry_minutes': 15,
    'default_timeframe': '1d',
    'default_lookback_days': 90,
    'max_lookback_days': 730,
}

# Alert Configuration
ALERT_CONFIG = {
    'email_alerts': False,
    'email_address': 'your_email@example.com',
    'sms_alerts': False,
    'phone_number': '+1234567890',
    'min_confidence_for_alert': 75,
}

# Database Configuration (for production)
DATABASE_CONFIG = {
    'use_database': False,
    'database_type': 'sqlite',  # or 'postgresql', 'mysql'
    'database_path': 'data/trading.db',
    'connection_string': 'sqlite:///data/trading.db',
}

# Logging Configuration
LOGGING_CONFIG = {
    'log_level': 'INFO',  # DEBUG, INFO, WARNING, ERROR
    'log_file': 'logs/trading_platform.log',
    'log_to_console': True,
    'log_to_file': True,
}
