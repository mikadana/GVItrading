# Professional Trading Decision Platform

A comprehensive Streamlit-based trading platform delivering actionable buy/sell recommendations with complete risk management for commodities and cryptocurrencies.

## Features

### Quick Decision Dashboard
- Clear BUY/SELL recommendations with confidence scores
- One-click actionable trade suggestions
- Real-time signal prioritization

### Complete Trade Setup Cards
- Recommended entry price
- Target exit price range
- Stop-loss levels
- Multiple take-profit targets
- Expected risk/reward ratios

### Risk Management Calculator
- **Value at Risk (VaR)** calculation using:
  - Historical method
  - Parametric (Variance-Covariance) method
  - Monte Carlo simulation
- Individual asset risk assessment
- Portfolio-level VaR with correlation analysis
- Position sizing recommendations based on account risk tolerance

### Technical Analysis Engine
- **Indicators**: RSI, MACD, Moving Averages (SMA/EMA), Bollinger Bands, Stochastic, ATR
- **Pattern Recognition**: Double tops/bottoms, Head & Shoulders, Triangles, Flags
- **Support/Resistance**: Automatic level detection
- **Multi-timeframe analysis**: Signal strength across different timeframes

### Fundamental Data Integration
- USDA WASDE reports (World Agricultural Supply and Demand Estimates)
- CONAB data (Brazilian agricultural reports)
- IBGE economic data
- Weather analysis affecting commodity fundamentals
- Export sales and shipment data
- Inventory/stocks analysis
- Seasonal patterns

### Portfolio Management
- Track multiple positions across commodities and crypto
- Real-time portfolio P&L
- Portfolio-level risk metrics
- Asset allocation visualization
- Correlation analysis between holdings

### Trade Journal
- Track executed trades with entry/exit details
- Actual vs. predicted performance analysis
- Win rate and profit factor calculations
- Performance metrics by asset and strategy
- Signal accuracy analysis
- Cumulative P&L tracking

## Installation

1. **Clone or download this repository**

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Create data directory**:
```bash
mkdir data
```

4. **Run the application**:
```bash
streamlit run app.py
```

The application will open in your default web browser at `http://localhost:8501`

## Configuration

### Sidebar Settings

- **Asset Category**: Select Commodities, Cryptocurrencies, or Both
- **Asset Selection**: Choose specific assets to analyze
- **Account Size**: Enter your trading account size
- **Risk Per Trade**: Set your risk tolerance (% of account per trade)
- **VaR Confidence Level**: Choose 90%, 95%, or 99%
- **VaR Time Horizon**: Set risk horizon in days
- **Timeframe**: Select analysis timeframe (1h, 4h, 1d, 1wk)
- **Lookback Period**: Set historical data period (30-365 days)

### Technical Indicator Settings

Customize indicator parameters:
- RSI period (default: 14)
- MACD fast/slow/signal periods (default: 12/26/9)
- Bollinger Bands period and standard deviation (default: 20, 2.0)

## Usage Guide

### 1. Quick Decision Dashboard

This is your main workspace for actionable trading signals.

**How it works**:
1. Select assets in the sidebar
2. Click "Refresh Data" to analyze current market conditions
3. Review top 5 highest-confidence signals
4. Each signal card shows:
   - Entry price with current market price
   - Stop-loss level with risk percentage
   - Multiple take-profit targets (TP1, TP2, TP3)
   - Position size recommendation
   - Risk/reward ratio
   - Potential profit calculation
5. Click "Execute Trade" to add to your portfolio

**Signal Confidence**:
- **High (75-100%)**: Strong alignment of multiple technical indicators
- **Medium (50-74%)**: Moderate signal strength
- **Low (<50%)**: Weak signals (not displayed by default)

### 2. Detailed Analysis

Deep dive into technical analysis for specific assets.

**Features**:
- Interactive candlestick charts with indicators
- Bollinger Bands visualization
- Moving average overlays (SMA 50, SMA 200)
- RSI oscillator with overbought/oversold zones
- MACD with histogram
- Volume analysis
- Current indicator readings

### 3. Risk Management

Comprehensive risk assessment and position sizing.

**Individual Asset VaR**:
- Shows Value at Risk for each selected asset
- Daily volatility percentage
- Maximum drawdown metrics

**Portfolio VaR**:
- Aggregated risk across all positions
- Diversification benefit calculation
- Correlation matrix heatmap
- Correlation risk assessment

**Position Sizing Calculator**:
1. Select asset
2. Enter proposed entry price
3. Enter stop-loss price
4. Get recommendations for:
   - Number of shares/contracts
   - Total position value
   - Dollar risk amount
   - Risk percentage of account

### 4. Portfolio Overview

Monitor your active trading positions.

**Metrics Displayed**:
- Total portfolio value
- Total unrealized P&L
- Number of positions
- Win rate percentage
- Position details table
- Portfolio allocation pie chart

### 5. Trade Journal

Track and analyze your trading performance.

**Performance Metrics**:
- Total trades executed
- Win rate percentage
- Total P&L
- Average win/loss amounts
- Profit factor
- Sharpe ratio
- Maximum drawdown
- Consecutive wins/losses

**Features**:
- Complete trade history table
- Cumulative P&L chart
- Performance by asset
- BUY vs SELL performance
- Signal accuracy analysis

## Asset Support

### Commodities
- Soybeans (ZS=F)
- Corn (ZC=F)
- Wheat (ZW=F)
- Coffee (KC=F)
- Sugar (SB=F)
- Cotton (CT=F)
- Crude Oil (CL=F)
- Gold (GC=F)

### Cryptocurrencies
- Bitcoin (BTC-USD)
- Ethereum (ETH-USD)
- Binance Coin (BNB-USD)
- Solana (SOL-USD)
- Cardano (ADA-USD)

## Risk Management Methodology

### Value at Risk (VaR)

**Historical VaR**:
- Uses actual historical returns distribution
- No assumptions about distribution shape
- Most reliable for non-normal distributions

**Parametric VaR**:
- Assumes normal distribution of returns
- Uses mean and standard deviation
- Faster calculation

**Monte Carlo VaR**:
- Simulates thousands of possible outcomes
- Most comprehensive approach
- Accounts for tail risk

### Position Sizing

The platform calculates optimal position size using:
```
Position Size = (Account Risk $) / (Entry Price - Stop Loss)
```

Where:
```
Account Risk $ = Account Size × Risk Percentage
```

### Stop Loss Calculation

Stop losses are determined using multiple methods:
1. **ATR-based**: 2× Average True Range below entry
2. **Swing points**: Recent swing lows/highs
3. **Support/Resistance**: Key price levels

The most conservative (furthest from entry) is selected, with a maximum 5% risk cap.

### Take Profit Targets

Multiple targets are set at:
- **TP1**: 1.5× risk (conservative)
- **TP2**: 2.5× risk (moderate)
- **TP3**: 4.0× risk (aggressive)

## Technical Analysis Signals

### Signal Generation

A signal is generated when:
1. **Confidence ≥ 60%**: Multiple indicators align
2. **Technical confluence**: At least 3 indicators support direction
3. **Pattern confirmation**: Chart patterns detected (optional boost)

### Indicator Weighting

Each indicator contributes to the overall signal:
- **RSI**: Overbought/oversold conditions
- **MACD**: Momentum and trend direction
- **Bollinger Bands**: Volatility extremes
- **Moving Averages**: Trend confirmation
- **Stochastic**: Short-term momentum
- **Volume**: Confirmation of moves

### Pattern Recognition

Implemented patterns (Murphy/Bulkowski methodology):
- Double Bottom/Top
- Head and Shoulders
- Inverse Head and Shoulders
- Ascending/Descending Triangles
- Bullish/Bearish Flags

## Fundamental Data (Commodities)

### USDA WASDE Integration

The platform considers:
- Production estimates
- Ending stocks projections
- Export forecasts
- Stocks-to-use ratios

**Interpretation**:
- Increasing stocks → Bearish
- Decreasing stocks → Bullish
- Higher exports → Bullish
- Weather disruptions → Bullish

### Seasonal Patterns

Commodities have seasonal price tendencies:
- **Soybeans**: Typically weaken during harvest (Sept-Nov)
- **Corn**: Plant in spring, harvest in fall
- **Wheat**: Multiple global growing seasons

## Data Sources

- **Market Data**: Yahoo Finance (yfinance)
- **Technical Indicators**: Custom calculations
- **Fundamental Data**: Simulated (integrate real APIs with keys)
- **Weather Data**: Mock implementation (integrate Weather APIs)

## Customization

### Adding New Assets

Edit `utils/data_fetcher.py`:
```python
self.commodity_symbols = {
    'YOUR_COMMODITY': 'TICKER_SYMBOL',
    # Add more...
}
```

Then add to sidebar in `app.py`.

### Adjusting Risk Parameters

Modify in `modules/risk_management.py`:
- Default risk per trade
- VaR confidence levels
- Stop-loss calculation methods
- Position sizing formulas

### Custom Indicators

Add to `modules/technical_analysis.py`:
```python
def calculate_your_indicator(self, df: pd.DataFrame) -> pd.Series:
    # Your calculation
    return result
```

## Performance Optimization

### Caching

The platform caches:
- Market data (15-minute expiry)
- Fundamental data (24-hour expiry)
- Technical calculations (until data refresh)

### Parallel Processing

When analyzing multiple assets, data is fetched concurrently where possible.

## Troubleshooting

### "No data returned for symbol"

**Solutions**:
1. Check internet connection
2. Verify symbol is correct
3. Try different timeframe
4. Check if market is open (for live data)

### "yfinance not installed"

**Solution**:
```bash
pip install yfinance
```

### Data appears outdated

**Solution**:
Click "Refresh Data" button in sidebar

### Indicators not calculating

**Cause**: Insufficient historical data

**Solution**: Increase lookback period to at least 200 days

## Best Practices

### Risk Management
1. Never risk more than 2% per trade
2. Always use stop losses
3. Diversify across uncorrelated assets
4. Monitor portfolio-level VaR regularly
5. Close trades that hit stop loss immediately

### Signal Quality
1. Focus on high-confidence signals (≥75%)
2. Wait for multiple timeframe alignment
3. Consider fundamental backdrop for commodities
4. Avoid trading during major news events (unless specifically trading news)

### Position Sizing
1. Scale position size by confidence level
2. Reduce size in correlated positions
3. Use smaller sizes when learning
4. Increase size only after proven track record

### Trade Journal Usage
1. Log ALL trades without exception
2. Add notes about market conditions
3. Review journal weekly
4. Identify patterns in losses
5. Track signal accuracy over time

## Advanced Features

### Multi-Timeframe Analysis

The platform simulates multi-timeframe analysis by examining:
- Short-term: Last 20 bars
- Medium-term: Last 50 bars
- Long-term: Last 100 bars

Strongest signals align across all timeframes.

### Correlation Analysis

Portfolio VaR considers correlations between assets:
- **High correlation (>0.7)**: Limited diversification
- **Moderate correlation (0.4-0.7)**: Some diversification
- **Low correlation (<0.4)**: Good diversification

### Kelly Criterion

For advanced users, Kelly Criterion position sizing:
```python
kelly_pct = (win_rate × avg_win - (1 - win_rate)) / avg_win

# Use half-Kelly for safety
position_size = kelly_pct × 0.5
```

## Limitations

1. **Fundamental data is simulated**: Integrate real APIs for production
2. **No real-time tick data**: Uses daily/hourly bars
3. **Pattern recognition is simplified**: Professional systems use more complex algorithms
4. **No machine learning**: Consider adding ML models for prediction
5. **Backtesting is basic**: Implement more comprehensive backtesting

## Future Enhancements

- [ ] Real USDA API integration
- [ ] Weather API integration (OpenWeather, NOAA)
- [ ] Machine learning signal enhancement
- [ ] Automated trade execution via broker APIs
- [ ] Mobile app version
- [ ] Email/SMS alerts for signals
- [ ] Advanced backtesting engine
- [ ] Options strategy support
- [ ] Social sentiment analysis

## License

This project is provided as-is for educational and trading purposes. Use at your own risk.

## Disclaimer

**IMPORTANT**: This platform is for informational purposes only. Trading commodities and cryptocurrencies carries substantial risk of loss. Past performance does not guarantee future results. Always do your own research and consult with financial advisors before making trading decisions.

The developers are not responsible for any trading losses incurred using this platform.

## Support

For issues, feature requests, or questions:
- Review the troubleshooting section
- Check the code comments for implementation details
- Modify the source code to suit your needs

## Version

**Version**: 1.0.0
**Last Updated**: January 2025

---

**Happy Trading! 📈**
