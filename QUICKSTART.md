# Quick Start Guide

Get up and running with the Trading Decision Platform in 5 minutes!

## Step 1: Install Dependencies

Open a terminal/command prompt in the `trading_platform` directory and run:

```bash
pip install -r requirements.txt
```

This will install:
- Streamlit (web framework)
- pandas & numpy (data processing)
- yfinance (market data)
- plotly (interactive charts)
- scipy (statistical calculations)

## Step 2: Launch the Application

### On Windows:
Double-click `run.bat` or run in terminal:
```bash
run.bat
```

### On Mac/Linux:
Make the script executable and run:
```bash
chmod +x run.sh
./run.sh
```

### Or use Streamlit directly:
```bash
streamlit run app.py
```

## Step 3: Configure Your Settings

Once the app opens in your browser:

1. **Left Sidebar** - Configure your preferences:
   - Asset Category: Commodities, Crypto, or Both
   - Select specific assets to analyze
   - Set Account Size (e.g., $10,000)
   - Set Risk Per Trade (recommended: 2%)

2. **Click "Refresh Data"** to fetch market data and generate signals

## Step 4: Review Trading Signals

Navigate to the **Quick Decision Dashboard** tab:

- View top 5 highest-confidence trading opportunities
- Each card shows:
  - **Entry Price**: Where to enter the trade
  - **Stop Loss**: Risk management level
  - **Take Profit Targets**: TP1, TP2, TP3
  - **Position Size**: Recommended shares/contracts
  - **Risk/Reward Ratio**: Expected return vs. risk

## Step 5: Analyze Trade Setup

Before executing:

1. Check the **Detailed Analysis** tab
   - Review price charts with indicators
   - Verify RSI, MACD, Bollinger Bands align
   - Look for trend confirmation

2. Review **Risk Management** tab
   - Check VaR (Value at Risk) for the asset
   - Verify position size fits your risk tolerance
   - Review correlation with existing positions (if any)

## Step 6: Execute a Trade (Simulated)

Click **"Execute Trade"** button on a signal card:
- Trade is added to your portfolio
- Position appears in **Portfolio Overview** tab
- You can track performance in real-time

## Step 7: Monitor Your Portfolio

**Portfolio Overview** tab shows:
- Total portfolio value
- Unrealized P&L (profit/loss)
- Individual position details
- Asset allocation

## Step 8: Track Performance

**Trade Journal** tab provides:
- Complete trade history
- Win rate and profit factor
- Cumulative P&L chart
- Performance analytics

## Understanding the Signals

### Confidence Levels

- **75-100% (Green)**: Strong signal, multiple indicators aligned
- **60-74% (Yellow)**: Moderate signal
- **Below 60%**: Not displayed (too weak)

### Risk/Reward Ratio

- **1:1.5+**: Acceptable
- **1:2+**: Good
- **1:3+**: Excellent

Always aim for minimum 1:2 risk/reward ratio.

### Signal Components

A strong signal typically includes:
- RSI showing oversold (buy) or overbought (sell)
- MACD crossover in signal direction
- Price near Bollinger Band extremes
- Moving average trend support
- Chart pattern confirmation (optional)

## Key Features to Explore

### 1. Quick Decision Dashboard
Your main workspace for finding trades
- ✅ Real-time signal generation
- ✅ Complete trade setup with all levels
- ✅ One-click execution

### 2. Detailed Analysis
Deep technical analysis
- ✅ Interactive candlestick charts
- ✅ Multiple technical indicators
- ✅ Volume analysis

### 3. Risk Management
Professional risk assessment
- ✅ Value at Risk (VaR) calculations
- ✅ Position sizing recommendations
- ✅ Portfolio correlation analysis

### 4. Portfolio Overview
Track your positions
- ✅ Real-time P&L
- ✅ Asset allocation
- ✅ Performance metrics

### 5. Trade Journal
Learn and improve
- ✅ Complete trade history
- ✅ Performance analytics
- ✅ Signal accuracy tracking

## Sample Workflow

### Finding a Trade

1. **Select Assets**: Choose 3-5 uncorrelated assets
   - Example: SOYBEAN, GOLD, BTC-USD

2. **Refresh Data**: Click refresh in sidebar

3. **Review Signals**: Check Quick Decision Dashboard
   - Look for 75%+ confidence
   - Verify 1:2+ risk/reward
   - Read signal reasoning

4. **Detailed Analysis**: Switch to Detailed Analysis tab
   - Confirm chart pattern
   - Check indicator alignment
   - Verify volume supports move

5. **Risk Check**: Go to Risk Management tab
   - Review VaR amount
   - Confirm position size
   - Check portfolio correlation

6. **Execute**: Click "Execute Trade" if all checks pass

### Managing a Trade

1. **Monitor**: Portfolio Overview tab
   - Watch unrealized P&L
   - Check if price approaches stop loss or take profit

2. **Exit Options**:
   - Let it hit stop loss (automatic in real trading)
   - Take profit at TP1, TP2, or TP3 levels
   - Close manually if conditions change

3. **Record**: Trade automatically logged in Trade Journal

### Reviewing Performance

Weekly Review:
1. Go to Trade Journal tab
2. Check win rate (target: 50%+)
3. Review profit factor (target: 1.5+)
4. Analyze signal accuracy
5. Identify patterns in losses

## Tips for Success

### Risk Management
- ✅ Never exceed 2% risk per trade
- ✅ Always use stop losses
- ✅ Diversify across asset classes
- ✅ Monitor portfolio VaR daily

### Signal Quality
- ✅ Focus on 75%+ confidence signals
- ✅ Wait for multi-timeframe alignment
- ✅ Avoid trading during major news events
- ✅ Consider fundamental backdrop

### Position Sizing
- ✅ Use platform's recommended size
- ✅ Reduce size for correlated assets
- ✅ Scale size with confidence level
- ✅ Start small while learning

### Journal Everything
- ✅ Log all trades without exception
- ✅ Add notes about market conditions
- ✅ Review journal weekly
- ✅ Learn from both wins and losses

## Customization

### Change Default Settings

Edit values in the sidebar:
- Account size
- Risk tolerance
- VaR parameters
- Indicator periods

### Add New Assets

Commodities and cryptos can be added in the sidebar multi-select dropdowns.

For additional assets, edit `utils/data_fetcher.py`:
```python
self.commodity_symbols = {
    'YOUR_ASSET': 'TICKER_SYMBOL'
}
```

### Adjust Risk Parameters

Modify in sidebar:
- Risk per trade (0.5% - 5%)
- VaR confidence (90%, 95%, 99%)
- Time horizon (1-30 days)

## Troubleshooting

### "No data returned"
- Check internet connection
- Verify asset symbol is correct
- Try different timeframe
- Increase lookback period

### Charts not showing
- Ensure lookback period ≥ 30 days
- Check that asset has sufficient history
- Refresh data

### Signals not appearing
- Lower confidence threshold mentally (platform shows 60%+)
- Try different assets
- Increase lookback period to 90+ days
- Check if markets are trending

### Slow performance
- Reduce number of assets analyzed
- Decrease lookback period
- Clear browser cache
- Restart application

## Next Steps

### Learn the System
1. Run in demo mode for 1-2 weeks
2. Track simulated performance
3. Review Trade Journal regularly
4. Refine your approach

### Paper Trading
1. Use signal recommendations
2. Track trades in a spreadsheet
3. Compare actual results to predictions
4. Build confidence before live trading

### Go Live (When Ready)
1. Start with small position sizes
2. Only trade high-confidence signals
3. Strictly follow stop losses
4. Scale up gradually

## Advanced Features

Once comfortable with basics:

- **Multi-Timeframe Analysis**: Check timeframe strength indicator
- **Fundamental Analysis**: Review commodity fundamentals (WASDE, etc.)
- **Correlation Matrix**: Optimize portfolio diversification
- **Kelly Criterion**: Use for advanced position sizing
- **Signal Accuracy**: Analyze which signals perform best

## Support Resources

- **README.md**: Complete documentation
- **Code Comments**: Implementation details
- **config_example.py**: Configuration options

## Important Reminders

⚠️ **This is a Trading Tool, Not Financial Advice**
- Do your own research
- Understand the risks
- Never trade with money you can't afford to lose
- Past performance doesn't guarantee future results

⚠️ **Risk Disclaimer**
- Trading involves substantial risk
- Use stop losses on every trade
- Never risk more than you can afford to lose
- Consider consulting a financial advisor

## Getting Help

If you encounter issues:
1. Check Troubleshooting section
2. Review README.md
3. Examine code comments
4. Test with simulated data first

---

**Ready to start? Launch the app and explore!** 🚀

```bash
streamlit run app.py
```

Good luck with your trading! 📈
