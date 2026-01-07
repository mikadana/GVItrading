# Project Structure

Complete overview of the Trading Decision Platform file structure and organization.

```
trading_platform/
│
├── app.py                          # Main Streamlit application
│
├── modules/                        # Core business logic modules
│   ├── __init__.py
│   ├── technical_analysis.py      # Technical indicators & pattern recognition
│   ├── risk_management.py         # VaR, position sizing, risk metrics
│   ├── signal_generator.py        # Trading signal generation
│   ├── fundamental_data.py        # Fundamental data fetching & analysis
│   └── trade_journal.py           # Trade tracking & performance analytics
│
├── utils/                          # Utility functions
│   ├── __init__.py
│   └── data_fetcher.py            # Market data fetching (Yahoo Finance)
│
├── data/                           # Data storage (created at runtime)
│   ├── trade_journal.json         # Trade history
│   ├── portfolio.json             # Current positions
│   └── cache/                     # Cached market data
│
├── .streamlit/                     # Streamlit configuration
│   └── config.toml                # Theme and server settings
│
├── requirements.txt                # Python dependencies
├── README.md                       # Complete documentation
├── QUICKSTART.md                   # Quick start guide
├── ADVANCED_USAGE.md               # Advanced features guide
├── PROJECT_STRUCTURE.md            # This file
│
├── config_example.py               # Configuration template
├── test_modules.py                 # Module testing script
│
├── run.bat                         # Windows launcher
├── run.sh                          # Linux/Mac launcher
│
├── .gitignore                      # Git ignore rules
└── LICENSE                         # MIT License
```

## Module Descriptions

### Core Application

#### `app.py`
Main Streamlit application providing:
- Multi-tab interface (Dashboard, Analysis, Risk, Portfolio, Journal)
- Real-time market data display
- Interactive charts and visualizations
- Trade execution interface
- Risk management displays
- Portfolio tracking

**Key Functions:**
- `main()`: Application entry point
- `display_trade_card()`: Renders trade setup cards
- `execute_trade()`: Handles trade execution
- `create_detailed_chart()`: Generates technical analysis charts

### Business Logic Modules

#### `modules/technical_analysis.py`
Comprehensive technical analysis engine.

**Class: `TechnicalAnalyzer`**

**Methods:**
- `calculate_rsi()`: Relative Strength Index
- `calculate_macd()`: Moving Average Convergence Divergence
- `calculate_bollinger_bands()`: Bollinger Bands
- `calculate_moving_averages()`: Simple Moving Averages
- `calculate_ema()`: Exponential Moving Averages
- `calculate_atr()`: Average True Range
- `calculate_stochastic()`: Stochastic Oscillator
- `detect_support_resistance()`: S/R level detection
- `detect_chart_patterns()`: Pattern recognition
- `add_all_indicators()`: Adds all indicators to DataFrame
- `generate_signal_score()`: Comprehensive signal scoring

**Patterns Detected:**
- Double Top/Bottom
- Head & Shoulders
- Inverse Head & Shoulders
- Ascending/Descending Triangles
- Bullish/Bearish Flags

#### `modules/risk_management.py`
Risk assessment and position sizing.

**Class: `RiskManager`**

**Methods:**
- `calculate_var()`: Value at Risk (Historical, Parametric, Monte Carlo)
- `calculate_position_size()`: Optimal position sizing
- `calculate_portfolio_var()`: Portfolio-level risk
- `calculate_kelly_criterion()`: Kelly position sizing
- `calculate_risk_reward_ratio()`: R:R calculation
- `suggest_stop_loss()`: Intelligent stop loss
- `suggest_take_profit()`: Multiple TP targets
- `assess_trade_quality()`: System quality metrics

**VaR Methods:**
1. **Historical**: Uses actual return distribution
2. **Parametric**: Assumes normal distribution
3. **Monte Carlo**: Simulates thousands of scenarios

#### `modules/signal_generator.py`
Trading signal generation and prioritization.

**Class: `SignalGenerator`**

**Methods:**
- `generate_signal()`: Complete signal with all levels
- `generate_alert_priority()`: Prioritize signals by quality
- `backtest_signal()`: Simple backtest
- `filter_signals_by_market_regime()`: Regime-based filtering

**Signal Components:**
- Entry price (limit order suggestion)
- Stop loss (multi-method calculation)
- Take profit levels (3 targets)
- Risk/reward ratio
- Confidence score
- Technical reasoning
- Pattern confirmation
- Timeframe strength

#### `modules/fundamental_data.py`
Fundamental data integration for commodities.

**Class: `FundamentalDataFetcher`**

**Methods:**
- `get_usda_wasde_data()`: USDA production reports
- `get_conab_data()`: Brazilian agricultural data
- `get_weather_impact()`: Weather analysis
- `get_export_data()`: Export sales data
- `get_inventory_data()`: Stocks/inventory
- `get_planting_progress()`: Crop progress
- `calculate_fundamental_score()`: Comprehensive score
- `get_seasonal_patterns()`: Seasonal tendencies
- `get_market_sentiment()`: COT report analysis

**Data Sources (Configurable):**
- USDA WASDE reports
- CONAB (Brazil)
- IBGE (Brazil)
- Weather APIs (OpenWeather, NOAA)
- USDA Export Sales
- USDA Crop Progress

#### `modules/trade_journal.py`
Trade tracking and performance analysis.

**Class: `TradeJournal`**

**Methods:**
- `add_trade()`: Log new trade
- `close_trade()`: Close position
- `get_open_trades()`: Active positions
- `get_closed_trades()`: Completed trades
- `calculate_performance_metrics()`: Complete analytics
- `get_performance_by_asset()`: Asset breakdown
- `get_performance_by_action()`: BUY vs SELL analysis
- `analyze_signal_accuracy()`: Signal confidence vs results
- `export_to_csv()`: Export trades

**Metrics Calculated:**
- Win rate
- Profit factor
- Expectancy
- Sharpe ratio
- Maximum drawdown
- Average trade duration
- Consecutive wins/losses
- Best/worst trades

### Utility Modules

#### `utils/data_fetcher.py`
Market data retrieval and caching.

**Class: `DataFetcher`**

**Methods:**
- `get_market_data()`: Fetch OHLCV data
- `get_multiple_assets()`: Batch fetching
- `get_realtime_price()`: Current price
- `get_asset_info()`: Metadata
- `validate_symbol()`: Check validity
- `get_correlation_matrix()`: Multi-asset correlation

**Data Sources:**
- Primary: Yahoo Finance (yfinance)
- Fallback: Simulated data for testing

**Supported Assets:**
- Commodities: Futures contracts
- Cryptocurrencies: Major coins
- Stocks: US equities (extensible)

## Data Flow

### Signal Generation Flow

```
1. Data Fetcher
   ↓
2. Technical Analysis
   ↓
3. Signal Generator
   ↓
4. Risk Manager (position sizing)
   ↓
5. Display to User
   ↓
6. Trade Execution
   ↓
7. Trade Journal
```

### Risk Assessment Flow

```
1. Historical Data
   ↓
2. Return Calculation
   ↓
3. VaR Methods (Historical/Parametric/Monte Carlo)
   ↓
4. Portfolio Aggregation
   ↓
5. Correlation Analysis
   ↓
6. Diversification Benefit
   ↓
7. Display Metrics
```

## Configuration Files

### `.streamlit/config.toml`
Streamlit theme and server configuration:
- Color scheme (dark mode)
- Server port and settings
- Browser behavior
- Upload limits

### `config_example.py`
Template for API keys and settings:
- API credentials
- Trading parameters
- Technical indicator settings
- Alert configuration
- Database settings
- Logging configuration

**Setup:**
```bash
cp config_example.py config.py
# Edit config.py with your settings
```

## Data Storage

### `data/trade_journal.json`
Stores all trade records in JSON format.

**Structure:**
```json
{
  "trade_id": "T20250106120000",
  "asset": "BTC-USD",
  "action": "BUY",
  "entry_date": "2025-01-06T12:00:00",
  "entry_price": 45000,
  "quantity": 0.1,
  "stop_loss": 43000,
  "take_profit": 48000,
  "status": "OPEN",
  "exit_date": null,
  "exit_price": null,
  "pnl": 0
}
```

### Cache Structure
Market data cached in memory with 15-minute expiry.

## Testing

### `test_modules.py`
Comprehensive module testing:
1. Import verification
2. Data fetcher test
3. Technical analysis test
4. Risk management test
5. Signal generator test
6. Trade journal test
7. Fundamental data test

**Run tests:**
```bash
python test_modules.py
```

## Launch Scripts

### `run.bat` (Windows)
Simple batch script to launch on Windows.

### `run.sh` (Linux/Mac)
Shell script for Unix systems.

**Make executable:**
```bash
chmod +x run.sh
```

## Documentation Files

### `README.md`
Complete documentation covering:
- Feature overview
- Installation instructions
- Usage guide
- Configuration
- Risk management methodology
- Technical analysis details
- Troubleshooting

### `QUICKSTART.md`
5-minute quick start guide:
- Installation
- First launch
- Basic usage
- Key features
- Sample workflow

### `ADVANCED_USAGE.md`
Advanced features:
- Custom indicators
- API integration
- Backtesting
- Machine learning
- Database integration
- Alert systems

## Dependencies

### Core Requirements
- `streamlit>=1.31.0`: Web framework
- `pandas>=2.1.0`: Data manipulation
- `numpy>=1.24.0`: Numerical computing
- `yfinance>=0.2.33`: Market data
- `scipy>=1.11.0`: Statistical functions
- `plotly>=5.18.0`: Interactive charts

### Optional Enhancements
- `scikit-learn`: Machine learning
- `tensorflow`: Deep learning
- `prophet`: Time series forecasting
- `requests`: HTTP requests
- `python-dateutil`: Date handling

## Extension Points

### Adding New Assets
1. Edit `utils/data_fetcher.py`
2. Add to `commodity_symbols` dictionary
3. Update sidebar in `app.py`

### Adding Indicators
1. Add method to `modules/technical_analysis.py`
2. Update `add_all_indicators()`
3. Modify signal logic in `signal_generator.py`

### Adding Data Sources
1. Create new methods in `modules/fundamental_data.py`
2. Add API integration
3. Update scoring logic

### Custom Alerts
1. Create `alerts.py` module
2. Implement email/SMS/Telegram
3. Hook into signal generation

## Best Practices

### Code Organization
- One class per module file
- Clear method documentation
- Type hints for parameters
- Comprehensive docstrings

### Error Handling
- Try-except blocks for external APIs
- Graceful degradation (use mock data)
- User-friendly error messages
- Logging for debugging

### Performance
- Cache expensive calculations
- Use vectorized operations (pandas/numpy)
- Minimize API calls
- Implement data pagination

### Security
- Never commit API keys
- Use environment variables
- Validate user inputs
- Sanitize file paths

## Version Control

### `.gitignore`
Excludes:
- Python cache files
- Virtual environments
- IDE settings
- Log files
- Data files
- API keys
- Configuration files

**Always review before committing!**

## License

MIT License - See [LICENSE](LICENSE) file.

## Contributing

When adding features:
1. Follow existing code structure
2. Add tests to `test_modules.py`
3. Update documentation
4. Add examples to ADVANCED_USAGE.md
5. Test thoroughly before committing

---

**This structure provides a solid foundation for a professional trading platform while remaining extensible and maintainable.**
