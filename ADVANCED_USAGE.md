# Advanced Usage Guide

This guide covers advanced features and customization options for power users.

## Table of Contents

1. [Custom Indicators](#custom-indicators)
2. [Advanced Risk Management](#advanced-risk-management)
3. [Backtesting Strategies](#backtesting-strategies)
4. [API Integration](#api-integration)
5. [Custom Alert Systems](#custom-alert-systems)
6. [Portfolio Optimization](#portfolio-optimization)
7. [Machine Learning Integration](#machine-learning-integration)
8. [Database Integration](#database-integration)

---

## Custom Indicators

### Adding a New Technical Indicator

Edit `modules/technical_analysis.py`:

```python
def calculate_custom_indicator(self, df: pd.DataFrame) -> pd.Series:
    """
    Add your custom indicator calculation

    Args:
        df: DataFrame with OHLC data

    Returns:
        Series with indicator values
    """
    # Example: Custom momentum indicator
    momentum = df['close'].pct_change(periods=10) * 100

    return momentum
```

Then add to `add_all_indicators` method:

```python
def add_all_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # Existing indicators...

    # Add your custom indicator
    df['custom_momentum'] = self.calculate_custom_indicator(df)

    return df
```

### Custom Signal Logic

Modify `modules/signal_generator.py` to use your indicator:

```python
def generate_signal(self, df: pd.DataFrame, asset: str) -> Optional[Dict[str, any]]:
    # ... existing code ...

    # Add custom logic
    current = df_analyzed.iloc[-1]

    if current['custom_momentum'] > 5:
        # Strong bullish momentum
        signal_score['confidence'] += 10
        signal_score['reasons'].append('Custom momentum > 5')

    # ... rest of code ...
```

---

## Advanced Risk Management

### Kelly Criterion Position Sizing

Use the Kelly Criterion for optimal position sizing based on historical performance:

```python
from modules.risk_management import RiskManager
from modules.trade_journal import TradeJournal

# Load your trade history
journal = TradeJournal()
metrics = journal.calculate_performance_metrics()

# Calculate Kelly percentage
risk_manager = RiskManager(account_size=10000, risk_per_trade=2.0)

kelly_pct = risk_manager.calculate_kelly_criterion(
    win_rate=metrics['win_rate'] / 100,
    avg_win=metrics['avg_win'],
    avg_loss=abs(metrics['avg_loss'])
)

print(f"Kelly Criterion suggests: {kelly_pct * 100:.2f}% per trade")
```

### Custom VaR Implementation

Implement your own VaR calculation method:

```python
def calculate_custom_var(self, df: pd.DataFrame, position_value: float) -> Dict[str, float]:
    """
    Custom VaR implementation (e.g., using GARCH models)
    """
    returns = df['close'].pct_change().dropna()

    # Your custom calculation
    # Example: Use exponentially weighted returns
    weights = np.exp(np.linspace(-1, 0, len(returns)))
    weights = weights / weights.sum()

    weighted_returns = returns * weights
    var_percentile = 100 - self.var_confidence
    var_return = np.percentile(weighted_returns, var_percentile)

    var_amount = abs(var_return * position_value)

    return {
        'var_amount': var_amount,
        'var_percentage': abs(var_return),
        'method': 'custom_exponential',
        'confidence': self.var_confidence
    }
```

### Dynamic Position Sizing

Adjust position size based on market volatility:

```python
def dynamic_position_size(self, df: pd.DataFrame, entry_price: float,
                         stop_loss: float) -> Dict[str, float]:
    """
    Scale position size inversely with volatility
    """
    # Calculate volatility
    returns = df['close'].pct_change()
    volatility = returns.std()

    # Base position size
    base_position = self.calculate_position_size(entry_price, stop_loss)

    # Volatility adjustment (inverse relationship)
    avg_volatility = 0.02  # 2% benchmark
    vol_adjustment = avg_volatility / volatility

    # Adjust shares
    adjusted_shares = base_position['shares'] * vol_adjustment

    return {
        'shares': adjusted_shares,
        'volatility_adjustment': vol_adjustment,
        'current_volatility': volatility
    }
```

---

## Backtesting Strategies

### Simple Backtest Framework

Create `backtest.py`:

```python
import pandas as pd
from modules.technical_analysis import TechnicalAnalyzer
from modules.signal_generator import SignalGenerator
from utils.data_fetcher import DataFetcher

class SimpleBacktest:
    def __init__(self, initial_capital: float = 10000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.positions = []
        self.trades = []

        self.analyzer = TechnicalAnalyzer()
        self.signal_generator = SignalGenerator(self.analyzer)
        self.data_fetcher = DataFetcher()

    def run(self, symbol: str, start_date: str, end_date: str):
        """Run backtest on historical data"""

        # Fetch historical data
        df = self.data_fetcher.get_market_data(symbol, '1d', 365)

        # Filter date range
        df = df[start_date:end_date]

        # Walk forward through data
        for i in range(200, len(df)):
            current_date = df.index[i]
            lookback_df = df.iloc[:i]

            # Generate signal
            signal = self.signal_generator.generate_signal(lookback_df, symbol)

            if signal and signal['confidence'] >= 75:
                # Check if we have open position
                if not self.positions:
                    # Open position
                    self.open_position(signal, current_date)
                else:
                    # Check for exit
                    self.check_exit(df.iloc[i], current_date)

        # Calculate results
        return self.calculate_results()

    def open_position(self, signal: dict, date):
        """Open a new position"""
        # Calculate position size (simple: 100% of capital)
        shares = self.capital / signal['entry_price']

        position = {
            'symbol': signal['asset'],
            'entry_date': date,
            'entry_price': signal['entry_price'],
            'shares': shares,
            'stop_loss': signal['stop_loss'],
            'take_profit': signal['take_profit_levels'][0],
            'signal_confidence': signal['confidence']
        }

        self.positions.append(position)

    def check_exit(self, current_bar, date):
        """Check if position should be closed"""
        if not self.positions:
            return

        position = self.positions[0]
        current_price = current_bar['close']

        # Check stop loss
        if current_price <= position['stop_loss']:
            self.close_position(position, current_price, date, 'STOP_LOSS')

        # Check take profit
        elif current_price >= position['take_profit']:
            self.close_position(position, current_price, date, 'TAKE_PROFIT')

    def close_position(self, position, exit_price, date, reason):
        """Close position and record trade"""
        pnl = (exit_price - position['entry_price']) * position['shares']
        pnl_pct = (exit_price / position['entry_price'] - 1) * 100

        self.capital += pnl

        trade = {
            'entry_date': position['entry_date'],
            'exit_date': date,
            'entry_price': position['entry_price'],
            'exit_price': exit_price,
            'shares': position['shares'],
            'pnl': pnl,
            'pnl_pct': pnl_pct,
            'exit_reason': reason,
            'confidence': position['signal_confidence']
        }

        self.trades.append(trade)
        self.positions.remove(position)

    def calculate_results(self):
        """Calculate backtest metrics"""
        if not self.trades:
            return {'error': 'No trades executed'}

        df = pd.DataFrame(self.trades)

        total_return = (self.capital - self.initial_capital) / self.initial_capital * 100
        num_trades = len(df)
        winning_trades = len(df[df['pnl'] > 0])
        win_rate = winning_trades / num_trades * 100

        avg_win = df[df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
        avg_loss = df[df['pnl'] < 0]['pnl'].mean() if winning_trades < num_trades else 0
        profit_factor = abs(avg_win / avg_loss) if avg_loss != 0 else float('inf')

        return {
            'total_return': total_return,
            'final_capital': self.capital,
            'num_trades': num_trades,
            'win_rate': win_rate,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'trades': df
        }

# Usage
backtest = SimpleBacktest(initial_capital=10000)
results = backtest.run('BTC-USD', '2024-01-01', '2024-12-31')
print(results)
```

---

## API Integration

### Real USDA API Integration

Replace mock data in `modules/fundamental_data.py`:

```python
import requests

def get_usda_wasde_data(self, commodity: str) -> Optional[Dict[str, any]]:
    """Fetch real USDA WASDE data"""

    if not self.usda_api_key:
        return self._get_mock_wasde_data(commodity)

    # USDA NASS QuickStats API
    url = "https://quickstats.nass.usda.gov/api/api_GET/"

    params = {
        'key': self.usda_api_key,
        'commodity_desc': commodity,
        'statisticcat_desc': 'PRODUCTION',
        'year': datetime.now().year,
        'format': 'JSON'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()

        data = response.json()

        # Parse and return structured data
        return self._parse_usda_response(data)

    except Exception as e:
        print(f"USDA API error: {e}")
        return self._get_mock_wasde_data(commodity)
```

### Weather API Integration

Add real weather data:

```python
def get_weather_impact(self, region: str, commodity: str) -> Dict[str, any]:
    """Fetch real weather data from OpenWeather API"""

    if not self.weather_api_key:
        return self._get_mock_weather_data(region, commodity)

    # OpenWeather API
    url = f"https://api.openweathermap.org/data/2.5/forecast"

    # Map region to coordinates
    region_coords = {
        'US_MIDWEST': {'lat': 41.8, 'lon': -87.6},
        'BRAZIL_MATO_GROSSO': {'lat': -15.6, 'lon': -56.1}
    }

    coords = region_coords.get(region, {'lat': 0, 'lon': 0})

    params = {
        'lat': coords['lat'],
        'lon': coords['lon'],
        'appid': self.weather_api_key,
        'units': 'metric'
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()

        weather_data = response.json()

        # Analyze impact on commodity
        return self._analyze_weather_impact(weather_data, commodity)

    except Exception as e:
        print(f"Weather API error: {e}")
        return self._get_mock_weather_data(region, commodity)
```

---

## Custom Alert Systems

### Email Alerts

Install required package:
```bash
pip install smtplib
```

Create `alerts.py`:

```python
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

class AlertSystem:
    def __init__(self, email: str, password: str):
        self.email = email
        self.password = password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587

    def send_signal_alert(self, signal: dict):
        """Send email alert for trading signal"""

        subject = f"🚨 {signal['action']} Signal: {signal['asset']}"

        body = f"""
        New Trading Signal Generated

        Asset: {signal['asset']}
        Action: {signal['action']}
        Confidence: {signal['confidence']}%

        Entry Price: ${signal['entry_price']:.2f}
        Stop Loss: ${signal['stop_loss']:.2f}
        Take Profit: ${signal['take_profit_levels'][0]:.2f}

        Risk/Reward: 1:{signal['risk_reward_ratio']:.2f}

        Reasoning: {signal['reasoning']}
        """

        self._send_email(subject, body)

    def _send_email(self, subject: str, body: str):
        """Send email via SMTP"""

        msg = MIMEMultipart()
        msg['From'] = self.email
        msg['To'] = self.email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.email, self.password)
            server.send_message(msg)
            server.quit()

            print("Alert sent successfully")

        except Exception as e:
            print(f"Failed to send alert: {e}")

# Usage
alert_system = AlertSystem('your_email@gmail.com', 'your_app_password')
alert_system.send_signal_alert(signal)
```

### Telegram Bot Alerts

```python
import requests

class TelegramAlert:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"

    def send_alert(self, message: str):
        """Send message via Telegram bot"""

        url = f"{self.api_url}/sendMessage"

        data = {
            'chat_id': self.chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }

        try:
            response = requests.post(url, data=data)
            response.raise_for_status()
            print("Telegram alert sent")
        except Exception as e:
            print(f"Telegram error: {e}")
```

---

## Portfolio Optimization

### Modern Portfolio Theory (Markowitz)

```python
import numpy as np
from scipy.optimize import minimize

def optimize_portfolio(returns_df: pd.DataFrame,
                      target_return: Optional[float] = None) -> Dict:
    """
    Optimize portfolio using Markowitz Mean-Variance optimization

    Args:
        returns_df: DataFrame of asset returns
        target_return: Target portfolio return (optional)

    Returns:
        Optimal weights dictionary
    """

    # Calculate expected returns and covariance
    mean_returns = returns_df.mean()
    cov_matrix = returns_df.cov()

    num_assets = len(mean_returns)

    # Optimization constraints
    constraints = [
        {'type': 'eq', 'fun': lambda x: np.sum(x) - 1}  # Weights sum to 1
    ]

    if target_return:
        constraints.append({
            'type': 'eq',
            'fun': lambda x: np.dot(x, mean_returns) - target_return
        })

    # Bounds (0 to 1 for each weight)
    bounds = tuple((0, 1) for _ in range(num_assets))

    # Objective: minimize portfolio variance
    def portfolio_variance(weights):
        return np.dot(weights.T, np.dot(cov_matrix, weights))

    # Initial guess (equal weights)
    initial_weights = np.array([1/num_assets] * num_assets)

    # Optimize
    result = minimize(
        portfolio_variance,
        initial_weights,
        method='SLSQP',
        bounds=bounds,
        constraints=constraints
    )

    optimal_weights = result.x

    # Calculate metrics
    portfolio_return = np.dot(optimal_weights, mean_returns)
    portfolio_vol = np.sqrt(portfolio_variance(optimal_weights))
    sharpe_ratio = portfolio_return / portfolio_vol if portfolio_vol > 0 else 0

    return {
        'weights': dict(zip(returns_df.columns, optimal_weights)),
        'expected_return': portfolio_return,
        'volatility': portfolio_vol,
        'sharpe_ratio': sharpe_ratio
    }
```

---

## Machine Learning Integration

### Price Prediction with LSTM

```python
# Install: pip install tensorflow

import tensorflow as tf
from tensorflow import keras
from sklearn.preprocessing import MinMaxScaler

def build_lstm_model(sequence_length: int, features: int):
    """Build LSTM model for price prediction"""

    model = keras.Sequential([
        keras.layers.LSTM(50, return_sequences=True,
                         input_shape=(sequence_length, features)),
        keras.layers.Dropout(0.2),
        keras.layers.LSTM(50, return_sequences=False),
        keras.layers.Dropout(0.2),
        keras.layers.Dense(25),
        keras.layers.Dense(1)
    ])

    model.compile(optimizer='adam', loss='mse', metrics=['mae'])

    return model

def prepare_lstm_data(df: pd.DataFrame, sequence_length: int = 60):
    """Prepare data for LSTM training"""

    # Scale data
    scaler = MinMaxScaler()
    scaled_data = scaler.fit_transform(df[['close']].values)

    X, y = [], []

    for i in range(sequence_length, len(scaled_data)):
        X.append(scaled_data[i-sequence_length:i])
        y.append(scaled_data[i])

    X, y = np.array(X), np.array(y)

    # Train/test split
    split = int(0.8 * len(X))
    X_train, X_test = X[:split], X[split:]
    y_train, y_test = y[:split], y[split:]

    return X_train, X_test, y_train, y_test, scaler

# Train model
model = build_lstm_model(sequence_length=60, features=1)
X_train, X_test, y_train, y_test, scaler = prepare_lstm_data(df)

model.fit(X_train, y_train, epochs=50, batch_size=32, validation_split=0.1)

# Make predictions
predictions = model.predict(X_test)
predictions = scaler.inverse_transform(predictions)
```

---

## Database Integration

### SQLite Integration

```python
import sqlite3
import pandas as pd

class TradingDatabase:
    def __init__(self, db_path: str = 'data/trading.db'):
        self.db_path = db_path
        self.create_tables()

    def create_tables(self):
        """Create database tables"""

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Trades table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trades (
                trade_id TEXT PRIMARY KEY,
                asset TEXT NOT NULL,
                action TEXT NOT NULL,
                entry_date TIMESTAMP,
                entry_price REAL,
                exit_date TIMESTAMP,
                exit_price REAL,
                quantity REAL,
                pnl REAL,
                status TEXT
            )
        ''')

        # Signals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS signals (
                signal_id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset TEXT NOT NULL,
                timestamp TIMESTAMP,
                action TEXT,
                confidence REAL,
                entry_price REAL,
                stop_loss REAL,
                take_profit REAL
            )
        ''')

        conn.commit()
        conn.close()

    def save_trade(self, trade: dict):
        """Save trade to database"""

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO trades VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            trade['trade_id'],
            trade['asset'],
            trade['action'],
            trade['entry_date'],
            trade['entry_price'],
            trade.get('exit_date'),
            trade.get('exit_price'),
            trade['quantity'],
            trade.get('pnl', 0),
            trade['status']
        ))

        conn.commit()
        conn.close()

    def get_trades(self, status: str = None) -> pd.DataFrame:
        """Retrieve trades from database"""

        conn = sqlite3.connect(self.db_path)

        if status:
            query = f"SELECT * FROM trades WHERE status = '{status}'"
        else:
            query = "SELECT * FROM trades"

        df = pd.read_sql_query(query, conn)
        conn.close()

        return df
```

---

## Performance Tips

1. **Caching**: Use `@st.cache_data` for expensive computations
2. **Parallel Processing**: Use `concurrent.futures` for multiple asset analysis
3. **Incremental Updates**: Only recalculate changed data
4. **Database**: Move to PostgreSQL for production
5. **Async Operations**: Use asyncio for API calls

## Security Best Practices

1. Never commit API keys to version control
2. Use environment variables for sensitive data
3. Implement rate limiting for API calls
4. Validate all user inputs
5. Use HTTPS for all external communications

---

For more information, see the main [README.md](README.md) and [QUICKSTART.md](QUICKSTART.md).
