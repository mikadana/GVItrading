"""
Professional Trading Decision Platform
Streamlit-based application for actionable trade recommendations
"""

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Import custom modules
from modules.technical_analysis import TechnicalAnalyzer
from modules.risk_management import RiskManager
from modules.signal_generator import SignalGenerator
from modules.fundamental_data import FundamentalDataFetcher
from modules.trade_journal import TradeJournal
from utils.data_fetcher import DataFetcher

# Page configuration
st.set_page_config(
    page_title="Trading Decision Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .buy-signal {
        background-color: #1a472a;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #00ff00;
    }
    .sell-signal {
        background-color: #4a1a1a;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #ff0000;
    }
    .neutral-signal {
        background-color: #2a2a2a;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #ffaa00;
    }
    .metric-card {
        background-color: #1e1e1e;
        padding: 15px;
        border-radius: 8px;
        margin: 5px 0;
    }
    .confidence-high { color: #00ff00; font-weight: bold; }
    .confidence-medium { color: #ffaa00; font-weight: bold; }
    .confidence-low { color: #ff6666; font-weight: bold; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'portfolio' not in st.session_state:
    st.session_state.portfolio = []
if 'trade_history' not in st.session_state:
    st.session_state.trade_history = []
if 'risk_tolerance' not in st.session_state:
    st.session_state.risk_tolerance = 2.0  # Default 2% risk per trade

def main():
    st.title("📊 Professional Trading Decision Platform")
    st.markdown("**Actionable Buy/Sell Recommendations with Complete Risk Management**")

    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

        # Asset selection
        asset_category = st.selectbox(
            "Asset Category",
            ["Commodities", "Cryptocurrencies", "Both"]
        )

        if asset_category in ["Commodities", "Both"]:
            commodities = st.multiselect(
                "Select Commodities",
                ["SOYBEAN", "CORN", "WHEAT", "COFFEE", "SUGAR", "COTTON", "CRUDE_OIL", "GOLD"],
                default=["SOYBEAN", "CORN"]
            )
        else:
            commodities = []

        if asset_category in ["Cryptocurrencies", "Both"]:
            cryptos = st.multiselect(
                "Select Cryptocurrencies",
                ["BTC-USD", "ETH-USD", "BNB-USD", "SOL-USD", "ADA-USD"],
                default=["BTC-USD", "ETH-USD"]
            )
        else:
            cryptos = []

        # Risk parameters
        st.subheader("Risk Management")
        account_size = st.number_input("Account Size ($)", value=10000, step=1000)
        risk_per_trade = st.slider("Risk Per Trade (%)", 0.5, 5.0, 2.0, 0.5)
        st.session_state.risk_tolerance = risk_per_trade

        var_confidence = st.selectbox("VaR Confidence Level", [90, 95, 99], index=1)
        var_horizon = st.number_input("VaR Time Horizon (days)", 1, 30, 1)

        # Timeframe
        st.subheader("Analysis Parameters")
        timeframe = st.selectbox("Timeframe", ["1h", "4h", "1d", "1wk"], index=2)
        lookback_days = st.number_input("Lookback Period (days)", 30, 365, 90)

        # Technical indicators settings
        with st.expander("Technical Indicators"):
            rsi_period = st.number_input("RSI Period", 7, 30, 14)
            macd_fast = st.number_input("MACD Fast", 5, 20, 12)
            macd_slow = st.number_input("MACD Slow", 15, 40, 26)
            macd_signal = st.number_input("MACD Signal", 5, 15, 9)
            bb_period = st.number_input("Bollinger Bands Period", 10, 30, 20)
            bb_std = st.number_input("BB Std Dev", 1.0, 3.0, 2.0, 0.5)

        refresh_button = st.button("🔄 Refresh Data", use_container_width=True)

    # Combine selected assets
    selected_assets = commodities + cryptos

    if not selected_assets:
        st.warning("⚠️ Please select at least one asset to analyze.")
        return

    # Main content area with tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🎯 Quick Decision Dashboard",
        "📈 Detailed Analysis",
        "⚠️ Risk Management",
        "📊 Portfolio Overview",
        "📝 Trade Journal"
    ])

    # Initialize modules
    data_fetcher = DataFetcher()
    technical_analyzer = TechnicalAnalyzer(
        rsi_period=rsi_period,
        macd_params=(macd_fast, macd_slow, macd_signal),
        bb_params=(bb_period, bb_std)
    )
    risk_manager = RiskManager(account_size, risk_per_trade, var_confidence, var_horizon)
    signal_generator = SignalGenerator(technical_analyzer)

    # Tab 1: Quick Decision Dashboard
    with tab1:
        st.header("🎯 Quick Decision Dashboard")
        st.markdown("**Highest Confidence Trade Opportunities**")

        all_signals = []

        with st.spinner("Analyzing markets..."):
            for asset in selected_assets:
                try:
                    # Fetch data
                    df = data_fetcher.get_market_data(asset, timeframe, lookback_days)

                    if df is not None and len(df) > 50:
                        # Generate technical signals
                        signal = signal_generator.generate_signal(df, asset)

                        if signal:
                            all_signals.append(signal)
                except Exception as e:
                    st.error(f"Error analyzing {asset}: {str(e)}")

        # Sort by confidence score
        all_signals.sort(key=lambda x: x['confidence'], reverse=True)

        # Display top signals
        if all_signals:
            for i, signal in enumerate(all_signals[:5]):  # Top 5 signals
                display_trade_card(signal, risk_manager, account_size, i)
        else:
            st.info("No high-confidence signals at the moment. Markets may be ranging.")

    # Tab 2: Detailed Analysis
    with tab2:
        st.header("📈 Detailed Technical Analysis")

        selected_asset_detail = st.selectbox("Select Asset for Detailed View", selected_assets)

        if selected_asset_detail:
            df = data_fetcher.get_market_data(selected_asset_detail, timeframe, lookback_days)

            if df is not None and len(df) > 50:
                # Calculate all indicators
                df_analyzed = technical_analyzer.add_all_indicators(df)

                # Display price chart with indicators
                fig = create_detailed_chart(df_analyzed, selected_asset_detail)
                st.plotly_chart(fig, use_container_width=True)

                # Technical indicators summary
                col1, col2, col3, col4 = st.columns(4)

                current = df_analyzed.iloc[-1]

                with col1:
                    st.metric("RSI", f"{current['rsi']:.2f}",
                             delta="Oversold" if current['rsi'] < 30 else "Overbought" if current['rsi'] > 70 else "Neutral")

                with col2:
                    macd_signal = "Bullish" if current['macd'] > current['macd_signal'] else "Bearish"
                    st.metric("MACD Signal", macd_signal)

                with col3:
                    bb_position = ((current['close'] - current['bb_lower']) /
                                  (current['bb_upper'] - current['bb_lower']) * 100)
                    st.metric("BB Position", f"{bb_position:.1f}%")

                with col4:
                    trend = "Uptrend" if current['close'] > current['sma_50'] > current['sma_200'] else "Downtrend"
                    st.metric("Trend", trend)

    # Tab 3: Risk Management
    with tab3:
        st.header("⚠️ Risk Management & VaR Analysis")

        # Individual Asset VaR
        st.subheader("Individual Asset Risk")

        var_results = []

        for asset in selected_assets:
            df = data_fetcher.get_market_data(asset, timeframe, lookback_days)
            if df is not None and len(df) > 50:
                var_calc = risk_manager.calculate_var(df, method='historical')
                var_results.append({
                    'Asset': asset,
                    f'VaR {var_confidence}% ({var_horizon}d)': f"${var_calc['var_amount']:.2f}",
                    'Daily Volatility': f"{var_calc['volatility']:.2%}",
                    'Max Drawdown': f"{var_calc.get('max_drawdown', 0):.2%}"
                })

        if var_results:
            st.dataframe(pd.DataFrame(var_results), use_container_width=True)

        # Portfolio VaR
        st.subheader("Portfolio-Level Risk")

        if len(selected_assets) > 1:
            portfolio_var = risk_manager.calculate_portfolio_var(selected_assets, data_fetcher, timeframe, lookback_days)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Portfolio VaR", f"${portfolio_var['total_var']:.2f}")
            with col2:
                st.metric("Diversification Benefit", f"{portfolio_var['diversification_benefit']:.2%}")
            with col3:
                st.metric("Correlation Risk", portfolio_var['correlation_level'])

            # Correlation matrix
            st.subheader("Asset Correlation Matrix")
            if 'correlation_matrix' in portfolio_var:
                st.dataframe(portfolio_var['correlation_matrix'].style.background_gradient(cmap='RdYlGn', vmin=-1, vmax=1))

        # Position sizing recommendations
        st.subheader("Position Sizing Recommendations")

        selected_position_asset = st.selectbox("Asset for Position Sizing", selected_assets, key='position_size')
        entry_price = st.number_input("Entry Price", value=100.0, step=0.01)
        stop_loss = st.number_input("Stop Loss Price", value=95.0, step=0.01)

        if entry_price > stop_loss:
            position_size = risk_manager.calculate_position_size(entry_price, stop_loss)

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Recommended Shares/Contracts", f"{position_size['shares']:.2f}")
            with col2:
                st.metric("Position Value", f"${position_size['position_value']:.2f}")
            with col3:
                st.metric("Risk Amount", f"${position_size['risk_amount']:.2f}")

    # Tab 4: Portfolio Overview
    with tab4:
        st.header("📊 Portfolio Overview")

        if st.session_state.portfolio:
            # Portfolio summary
            portfolio_df = pd.DataFrame(st.session_state.portfolio)

            total_value = portfolio_df['current_value'].sum()
            total_pnl = portfolio_df['unrealized_pnl'].sum()
            total_pnl_pct = (total_pnl / (total_value - total_pnl)) * 100 if total_value != total_pnl else 0

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Portfolio Value", f"${total_value:,.2f}")
            with col2:
                st.metric("Total P&L", f"${total_pnl:,.2f}", delta=f"{total_pnl_pct:.2f}%")
            with col3:
                st.metric("Number of Positions", len(st.session_state.portfolio))
            with col4:
                win_rate = (portfolio_df['unrealized_pnl'] > 0).sum() / len(portfolio_df) * 100
                st.metric("Win Rate", f"{win_rate:.1f}%")

            # Position details
            st.subheader("Current Positions")
            st.dataframe(portfolio_df, use_container_width=True)

            # Portfolio allocation pie chart
            fig_pie = go.Figure(data=[go.Pie(
                labels=portfolio_df['asset'],
                values=portfolio_df['current_value'],
                hole=0.3
            )])
            fig_pie.update_layout(title="Portfolio Allocation", height=400)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("No positions in portfolio. Execute trades from the Quick Decision Dashboard to add positions.")

    # Tab 5: Trade Journal
    with tab5:
        st.header("📝 Trade Journal")

        if st.session_state.trade_history:
            trades_df = pd.DataFrame(st.session_state.trade_history)

            # Performance metrics
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                total_trades = len(trades_df)
                st.metric("Total Trades", total_trades)

            with col2:
                winning_trades = (trades_df['pnl'] > 0).sum()
                win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
                st.metric("Win Rate", f"{win_rate:.1f}%")

            with col3:
                total_pnl = trades_df['pnl'].sum()
                st.metric("Total P&L", f"${total_pnl:,.2f}")

            with col4:
                avg_win = trades_df[trades_df['pnl'] > 0]['pnl'].mean() if winning_trades > 0 else 0
                avg_loss = abs(trades_df[trades_df['pnl'] < 0]['pnl'].mean()) if (total_trades - winning_trades) > 0 else 1
                profit_factor = avg_win / avg_loss if avg_loss != 0 else 0
                st.metric("Profit Factor", f"{profit_factor:.2f}")

            # Trade history table
            st.subheader("Trade History")
            st.dataframe(trades_df.sort_values('exit_date', ascending=False), use_container_width=True)

            # P&L chart
            trades_df['cumulative_pnl'] = trades_df['pnl'].cumsum()
            fig_pnl = go.Figure()
            fig_pnl.add_trace(go.Scatter(
                x=trades_df['exit_date'],
                y=trades_df['cumulative_pnl'],
                mode='lines+markers',
                name='Cumulative P&L',
                line=dict(color='#00ff00', width=2)
            ))
            fig_pnl.update_layout(
                title="Cumulative P&L Over Time",
                xaxis_title="Date",
                yaxis_title="Cumulative P&L ($)",
                height=400,
                template='plotly_dark'
            )
            st.plotly_chart(fig_pnl, use_container_width=True)
        else:
            st.info("No trades recorded yet. Close positions to see them in the trade journal.")

def display_trade_card(signal, risk_manager, account_size, index):
    """Display a professional trade setup card"""

    signal_type = signal['action']
    confidence = signal['confidence']
    asset = signal['asset']
    current_price = signal['current_price']
    entry = signal['entry_price']
    stop_loss = signal['stop_loss']
    targets = signal['take_profit_levels']

    # Determine card styling
    if signal_type == 'BUY':
        card_class = 'buy-signal'
        emoji = '🟢'
        action_text = 'STRONG BUY'
    elif signal_type == 'SELL':
        card_class = 'sell-signal'
        emoji = '🔴'
        action_text = 'STRONG SELL'
    else:
        card_class = 'neutral-signal'
        emoji = '🟡'
        action_text = 'HOLD/NEUTRAL'

    # Confidence styling
    if confidence >= 75:
        conf_class = 'confidence-high'
    elif confidence >= 50:
        conf_class = 'confidence-medium'
    else:
        conf_class = 'confidence-low'

    # Calculate position sizing
    position_info = risk_manager.calculate_position_size(entry, stop_loss)

    # Risk/Reward calculation
    risk = abs(entry - stop_loss)
    reward = abs(targets[0] - entry) if targets else risk * 2
    rr_ratio = reward / risk if risk > 0 else 0

    with st.container():
        st.markdown(f'<div class="{card_class}">', unsafe_allow_html=True)

        col1, col2 = st.columns([3, 1])

        with col1:
            st.markdown(f"### {emoji} {asset} - {action_text}")
            st.markdown(f'<span class="{conf_class}">Confidence: {confidence}%</span>', unsafe_allow_html=True)

        with col2:
            if st.button(f"Execute Trade", key=f"exec_{index}_{asset}"):
                execute_trade(signal, position_info)
                st.success(f"✅ Trade executed for {asset}")
                st.rerun()

        # Trade details
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown("**📍 Entry Price**")
            st.markdown(f"### ${entry:.2f}")
            st.caption(f"Current: ${current_price:.2f}")

        with col2:
            st.markdown("**🛑 Stop Loss**")
            st.markdown(f"### ${stop_loss:.2f}")
            st.caption(f"Risk: {abs((entry-stop_loss)/entry*100):.2f}%")

        with col3:
            st.markdown("**🎯 Take Profit**")
            for i, tp in enumerate(targets[:3], 1):
                st.markdown(f"TP{i}: ${tp:.2f}")

        with col4:
            st.markdown("**📊 Position Size**")
            st.markdown(f"### {position_info['shares']:.2f}")
            st.caption(f"Value: ${position_info['position_value']:.2f}")

        # Additional metrics
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Risk/Reward Ratio", f"1:{rr_ratio:.2f}")

        with col2:
            st.metric("Risk Amount", f"${position_info['risk_amount']:.2f}")

        with col3:
            potential_profit = position_info['shares'] * reward if signal_type == 'BUY' else position_info['shares'] * reward
            st.metric("Potential Profit", f"${potential_profit:.2f}")

        # Signal reasoning
        with st.expander("📋 Signal Analysis Details"):
            st.markdown(f"**Technical Confluence:** {signal.get('reasoning', 'Multiple indicators aligned')}")

            if 'indicators' in signal:
                st.markdown("**Key Indicators:**")
                for indicator, value in signal['indicators'].items():
                    st.markdown(f"- {indicator}: {value}")

        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown("---")

def execute_trade(signal, position_info):
    """Execute a trade and add to portfolio"""

    trade = {
        'asset': signal['asset'],
        'action': signal['action'],
        'entry_price': signal['entry_price'],
        'current_price': signal['current_price'],
        'quantity': position_info['shares'],
        'stop_loss': signal['stop_loss'],
        'take_profit': signal['take_profit_levels'][0],
        'entry_date': datetime.now(),
        'current_value': position_info['position_value'],
        'unrealized_pnl': 0
    }

    st.session_state.portfolio.append(trade)

def create_detailed_chart(df, asset_name):
    """Create detailed technical analysis chart"""

    fig = make_subplots(
        rows=4, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.05,
        row_heights=[0.5, 0.15, 0.15, 0.2],
        subplot_titles=(f'{asset_name} Price & Indicators', 'RSI', 'MACD', 'Volume')
    )

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=df.index,
            open=df['open'],
            high=df['high'],
            low=df['low'],
            close=df['close'],
            name='Price'
        ),
        row=1, col=1
    )

    # Bollinger Bands
    if 'bb_upper' in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df['bb_upper'], name='BB Upper',
                                line=dict(color='gray', dash='dash')), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['bb_middle'], name='BB Middle',
                                line=dict(color='blue')), row=1, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['bb_lower'], name='BB Lower',
                                line=dict(color='gray', dash='dash')), row=1, col=1)

    # Moving averages
    if 'sma_50' in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df['sma_50'], name='SMA 50',
                                line=dict(color='orange')), row=1, col=1)
    if 'sma_200' in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df['sma_200'], name='SMA 200',
                                line=dict(color='red')), row=1, col=1)

    # RSI
    if 'rsi' in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df['rsi'], name='RSI',
                                line=dict(color='purple')), row=2, col=1)
        fig.add_hline(y=70, line_dash="dash", line_color="red", row=2, col=1)
        fig.add_hline(y=30, line_dash="dash", line_color="green", row=2, col=1)

    # MACD
    if 'macd' in df.columns:
        fig.add_trace(go.Scatter(x=df.index, y=df['macd'], name='MACD',
                                line=dict(color='blue')), row=3, col=1)
        fig.add_trace(go.Scatter(x=df.index, y=df['macd_signal'], name='Signal',
                                line=dict(color='red')), row=3, col=1)
        fig.add_trace(go.Bar(x=df.index, y=df['macd_hist'], name='Histogram'), row=3, col=1)

    # Volume
    colors = ['red' if df['close'].iloc[i] < df['open'].iloc[i] else 'green'
              for i in range(len(df))]
    fig.add_trace(go.Bar(x=df.index, y=df['volume'], name='Volume',
                        marker_color=colors), row=4, col=1)

    fig.update_layout(
        height=1000,
        template='plotly_dark',
        showlegend=True,
        xaxis_rangeslider_visible=False
    )

    return fig

if __name__ == "__main__":
    main()
