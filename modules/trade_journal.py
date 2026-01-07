"""
Trade Journal
Tracks trade execution, performance, and analytics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import json


class TradeJournal:
    """
    Comprehensive trade tracking and performance analysis
    """

    def __init__(self, journal_file: str = 'data/trade_journal.json'):
        """
        Initialize trade journal

        Args:
            journal_file: Path to journal storage file
        """
        self.journal_file = journal_file
        self.trades = []
        self.load_journal()

    def add_trade(self, trade: Dict[str, any]) -> str:
        """
        Add a new trade to the journal

        Args:
            trade: Dictionary with trade details

        Returns:
            Trade ID
        """
        trade_id = f"T{datetime.now().strftime('%Y%m%d%H%M%S')}"

        trade_entry = {
            'trade_id': trade_id,
            'asset': trade['asset'],
            'action': trade['action'],
            'entry_date': trade.get('entry_date', datetime.now()).isoformat(),
            'entry_price': trade['entry_price'],
            'quantity': trade['quantity'],
            'stop_loss': trade['stop_loss'],
            'take_profit': trade.get('take_profit'),
            'status': 'OPEN',
            'exit_date': None,
            'exit_price': None,
            'pnl': 0,
            'pnl_percentage': 0,
            'notes': trade.get('notes', ''),
            'signal_confidence': trade.get('signal_confidence'),
            'risk_reward_ratio': trade.get('risk_reward_ratio')
        }

        self.trades.append(trade_entry)
        self.save_journal()

        return trade_id

    def close_trade(self, trade_id: str, exit_price: float,
                   exit_date: Optional[datetime] = None,
                   notes: Optional[str] = None) -> Dict[str, any]:
        """
        Close an open trade

        Args:
            trade_id: Trade ID to close
            exit_price: Exit price
            exit_date: Exit date (defaults to now)
            notes: Optional notes

        Returns:
            Updated trade dictionary
        """
        trade = self.get_trade(trade_id)

        if not trade:
            raise ValueError(f"Trade {trade_id} not found")

        if trade['status'] != 'OPEN':
            raise ValueError(f"Trade {trade_id} is already closed")

        exit_date = exit_date or datetime.now()

        # Calculate P&L
        if trade['action'] == 'BUY':
            pnl = (exit_price - trade['entry_price']) * trade['quantity']
        else:  # SELL
            pnl = (trade['entry_price'] - exit_price) * trade['quantity']

        pnl_percentage = (pnl / (trade['entry_price'] * trade['quantity'])) * 100

        # Update trade
        trade['status'] = 'CLOSED'
        trade['exit_date'] = exit_date.isoformat()
        trade['exit_price'] = exit_price
        trade['pnl'] = pnl
        trade['pnl_percentage'] = pnl_percentage

        if notes:
            trade['notes'] += f"\n{notes}"

        # Determine exit reason
        if trade['action'] == 'BUY':
            if exit_price <= trade['stop_loss']:
                trade['exit_reason'] = 'STOP_LOSS'
            elif trade['take_profit'] and exit_price >= trade['take_profit']:
                trade['exit_reason'] = 'TAKE_PROFIT'
            else:
                trade['exit_reason'] = 'MANUAL'
        else:  # SELL
            if exit_price >= trade['stop_loss']:
                trade['exit_reason'] = 'STOP_LOSS'
            elif trade['take_profit'] and exit_price <= trade['take_profit']:
                trade['exit_reason'] = 'TAKE_PROFIT'
            else:
                trade['exit_reason'] = 'MANUAL'

        self.save_journal()

        return trade

    def get_trade(self, trade_id: str) -> Optional[Dict[str, any]]:
        """
        Get trade by ID

        Args:
            trade_id: Trade ID

        Returns:
            Trade dictionary or None
        """
        for trade in self.trades:
            if trade['trade_id'] == trade_id:
                return trade
        return None

    def get_open_trades(self) -> List[Dict[str, any]]:
        """
        Get all open trades

        Returns:
            List of open trades
        """
        return [t for t in self.trades if t['status'] == 'OPEN']

    def get_closed_trades(self) -> List[Dict[str, any]]:
        """
        Get all closed trades

        Returns:
            List of closed trades
        """
        return [t for t in self.trades if t['status'] == 'CLOSED']

    def calculate_performance_metrics(self) -> Dict[str, any]:
        """
        Calculate comprehensive performance metrics

        Returns:
            Dictionary with performance statistics
        """
        closed_trades = self.get_closed_trades()

        if not closed_trades:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'sharpe_ratio': 0,
                'max_drawdown': 0
            }

        total_trades = len(closed_trades)
        winning_trades = [t for t in closed_trades if t['pnl'] > 0]
        losing_trades = [t for t in closed_trades if t['pnl'] < 0]

        win_count = len(winning_trades)
        loss_count = len(losing_trades)
        win_rate = (win_count / total_trades * 100) if total_trades > 0 else 0

        total_pnl = sum(t['pnl'] for t in closed_trades)
        total_wins = sum(t['pnl'] for t in winning_trades)
        total_losses = abs(sum(t['pnl'] for t in losing_trades))

        avg_win = total_wins / win_count if win_count > 0 else 0
        avg_loss = total_losses / loss_count if loss_count > 0 else 0

        profit_factor = total_wins / total_losses if total_losses > 0 else float('inf')

        # Calculate Sharpe ratio (simplified)
        returns = [t['pnl_percentage'] for t in closed_trades]
        sharpe_ratio = (np.mean(returns) / np.std(returns)) if np.std(returns) > 0 else 0

        # Calculate max drawdown
        cumulative_pnl = np.cumsum([t['pnl'] for t in closed_trades])
        running_max = np.maximum.accumulate(cumulative_pnl)
        drawdown = (cumulative_pnl - running_max)
        max_drawdown = np.min(drawdown) if len(drawdown) > 0 else 0

        # Expectancy
        expectancy = (win_rate / 100 * avg_win) - ((100 - win_rate) / 100 * avg_loss)

        # Best and worst trades
        best_trade = max(closed_trades, key=lambda x: x['pnl']) if closed_trades else None
        worst_trade = min(closed_trades, key=lambda x: x['pnl']) if closed_trades else None

        # Average trade duration
        durations = []
        for trade in closed_trades:
            if trade['entry_date'] and trade['exit_date']:
                entry = datetime.fromisoformat(trade['entry_date'])
                exit = datetime.fromisoformat(trade['exit_date'])
                durations.append((exit - entry).days)

        avg_duration = np.mean(durations) if durations else 0

        # Consecutive wins/losses
        consecutive_wins, max_consecutive_wins = self._calculate_consecutive(closed_trades, 'win')
        consecutive_losses, max_consecutive_losses = self._calculate_consecutive(closed_trades, 'loss')

        return {
            'total_trades': total_trades,
            'winning_trades': win_count,
            'losing_trades': loss_count,
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'total_wins': total_wins,
            'total_losses': total_losses,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'largest_win': best_trade['pnl'] if best_trade else 0,
            'largest_loss': worst_trade['pnl'] if worst_trade else 0,
            'profit_factor': profit_factor,
            'expectancy': expectancy,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'avg_trade_duration_days': avg_duration,
            'max_consecutive_wins': max_consecutive_wins,
            'max_consecutive_losses': max_consecutive_losses,
            'current_streak': consecutive_wins if len(closed_trades) > 0 and closed_trades[-1]['pnl'] > 0 else -consecutive_losses
        }

    def _calculate_consecutive(self, trades: List[Dict], streak_type: str) -> Tuple[int, int]:
        """
        Calculate consecutive wins or losses

        Args:
            trades: List of closed trades
            streak_type: 'win' or 'loss'

        Returns:
            Tuple of (current_streak, max_streak)
        """
        if not trades:
            return 0, 0

        current_streak = 0
        max_streak = 0
        temp_streak = 0

        for trade in trades:
            if streak_type == 'win' and trade['pnl'] > 0:
                temp_streak += 1
                max_streak = max(max_streak, temp_streak)
            elif streak_type == 'loss' and trade['pnl'] < 0:
                temp_streak += 1
                max_streak = max(max_streak, temp_streak)
            else:
                temp_streak = 0

        # Current streak
        for trade in reversed(trades):
            if streak_type == 'win' and trade['pnl'] > 0:
                current_streak += 1
            elif streak_type == 'loss' and trade['pnl'] < 0:
                current_streak += 1
            else:
                break

        return current_streak, max_streak

    def get_performance_by_asset(self) -> pd.DataFrame:
        """
        Get performance metrics grouped by asset

        Returns:
            DataFrame with per-asset statistics
        """
        closed_trades = self.get_closed_trades()

        if not closed_trades:
            return pd.DataFrame()

        df = pd.DataFrame(closed_trades)

        asset_stats = df.groupby('asset').agg({
            'pnl': ['sum', 'count', 'mean'],
            'pnl_percentage': 'mean',
            'trade_id': 'count'
        }).round(2)

        # Calculate win rate per asset
        win_rates = df[df['pnl'] > 0].groupby('asset').size() / df.groupby('asset').size() * 100

        asset_stats['win_rate'] = win_rates.fillna(0)

        return asset_stats

    def get_performance_by_action(self) -> Dict[str, Dict[str, any]]:
        """
        Get performance metrics for BUY vs SELL trades

        Returns:
            Dictionary with separate stats for each action
        """
        closed_trades = self.get_closed_trades()

        buy_trades = [t for t in closed_trades if t['action'] == 'BUY']
        sell_trades = [t for t in closed_trades if t['action'] == 'SELL']

        def calc_stats(trades):
            if not trades:
                return {'count': 0, 'win_rate': 0, 'total_pnl': 0, 'avg_pnl': 0}

            winning = [t for t in trades if t['pnl'] > 0]
            return {
                'count': len(trades),
                'win_rate': len(winning) / len(trades) * 100,
                'total_pnl': sum(t['pnl'] for t in trades),
                'avg_pnl': np.mean([t['pnl'] for t in trades])
            }

        return {
            'BUY': calc_stats(buy_trades),
            'SELL': calc_stats(sell_trades)
        }

    def analyze_signal_accuracy(self) -> Dict[str, any]:
        """
        Analyze accuracy of signal confidence vs actual performance

        Returns:
            Dictionary with signal accuracy analysis
        """
        closed_trades = [t for t in self.get_closed_trades() if t.get('signal_confidence')]

        if not closed_trades:
            return {'error': 'No trades with signal confidence data'}

        high_conf_trades = [t for t in closed_trades if t['signal_confidence'] >= 75]
        med_conf_trades = [t for t in closed_trades if 50 <= t['signal_confidence'] < 75]
        low_conf_trades = [t for t in closed_trades if t['signal_confidence'] < 50]

        def calc_accuracy(trades):
            if not trades:
                return 0
            winning = [t for t in trades if t['pnl'] > 0]
            return len(winning) / len(trades) * 100

        return {
            'high_confidence': {
                'count': len(high_conf_trades),
                'win_rate': calc_accuracy(high_conf_trades),
                'avg_pnl': np.mean([t['pnl'] for t in high_conf_trades]) if high_conf_trades else 0
            },
            'medium_confidence': {
                'count': len(med_conf_trades),
                'win_rate': calc_accuracy(med_conf_trades),
                'avg_pnl': np.mean([t['pnl'] for t in med_conf_trades]) if med_conf_trades else 0
            },
            'low_confidence': {
                'count': len(low_conf_trades),
                'win_rate': calc_accuracy(low_conf_trades),
                'avg_pnl': np.mean([t['pnl'] for t in low_conf_trades]) if low_conf_trades else 0
            }
        }

    def save_journal(self):
        """Save journal to file"""
        try:
            with open(self.journal_file, 'w') as f:
                json.dump(self.trades, f, indent=2, default=str)
        except Exception as e:
            print(f"Error saving journal: {e}")

    def load_journal(self):
        """Load journal from file"""
        try:
            with open(self.journal_file, 'r') as f:
                self.trades = json.load(f)
        except FileNotFoundError:
            self.trades = []
        except Exception as e:
            print(f"Error loading journal: {e}")
            self.trades = []

    def export_to_csv(self, filename: str = 'data/trades_export.csv'):
        """
        Export trades to CSV

        Args:
            filename: Output filename
        """
        if not self.trades:
            print("No trades to export")
            return

        df = pd.DataFrame(self.trades)
        df.to_csv(filename, index=False)
        print(f"Trades exported to {filename}")

    def get_trade_calendar(self) -> pd.DataFrame:
        """
        Get trade activity by date

        Returns:
            DataFrame with daily trade statistics
        """
        closed_trades = self.get_closed_trades()

        if not closed_trades:
            return pd.DataFrame()

        df = pd.DataFrame(closed_trades)
        df['exit_date'] = pd.to_datetime(df['exit_date'])

        calendar = df.groupby(df['exit_date'].dt.date).agg({
            'pnl': 'sum',
            'trade_id': 'count'
        }).rename(columns={'trade_id': 'num_trades'})

        calendar['cumulative_pnl'] = calendar['pnl'].cumsum()

        return calendar
