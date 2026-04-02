import logging
from typing import Optional
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)


class BacktestService:
    """Backtesting service for trading strategies."""

    def __init__(self):
        self.default_initial_capital = 100000

    async def backtest(
        self,
        symbol: str,
        strategy: str = "sma_crossover",
        initial_capital: float = 100000,
        period: str = "1y"
    ) -> dict:
        """
        Run backtest for a given strategy.

        Strategies:
        - sma_crossover: SMA 20/50 crossover
        - rsi: RSI oversold/overbought
        - macd: MACD crossover
        """
        from .price_service import price_service

        prices = await price_service.get_historical_prices(symbol, period=period)
        if not prices or len(prices) < 50:
            return {
                "error": "Insufficient historical data for backtesting",
                "symbol": symbol,
                "strategy": strategy
            }

        df = pd.DataFrame(prices)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date').set_index('date')

        if strategy == "sma_crossover":
            result = self._sma_crossover_backtest(df, initial_capital)
        elif strategy == "rsi":
            result = self._rsi_backtest(df, initial_capital)
        elif strategy == "macd":
            result = self._macd_backtest(df, initial_capital)
        else:
            result = {"error": f"Unknown strategy: {strategy}"}

        result.update({
            "symbol": symbol,
            "strategy": strategy,
            "period": period,
            "initial_capital": initial_capital
        })
        return result

    def _sma_crossover_backtest(self, df: pd.DataFrame, initial_capital: float) -> dict:
        """Simple SMA 20/50 crossover strategy."""
        df['sma_20'] = df['close'].rolling(20).mean()
        df['sma_50'] = df['close'].rolling(50).mean()

        position = 0  # 0 = no position, 1 = long
        trades = []
        capital = initial_capital
        shares = 0

        for i in range(50, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]

            # Buy signal: SMA 20 crosses above SMA 50
            if prev_row['sma_20'] <= prev_row['sma_50'] and row['sma_20'] > row['sma_50']:
                if position == 0:
                    shares = capital / row['close']
                    capital = 0
                    position = 1
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "BUY",
                        "price": row['close'],
                        "shares": shares
                    })

            # Sell signal: SMA 20 crosses below SMA 50
            elif prev_row['sma_20'] >= prev_row['sma_50'] and row['sma_20'] < row['sma_50']:
                if position == 1:
                    capital = shares * row['close']
                    shares = 0
                    position = 0
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "SELL",
                        "price": row['close'],
                        "value": capital
                    })

        # Close any open position
        final_value = capital + (shares * df.iloc[-1]['close']) if position == 1 else capital

        return self._calculate_metrics(initial_capital, final_value, trades, len(df))

    def _rsi_backtest(self, df: pd.DataFrame, initial_capital: float) -> dict:
        """RSI oversold/overbought strategy."""
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        position = 0
        trades = []
        capital = initial_capital
        shares = 0

        for i in range(20, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]

            # Buy when RSI goes below 30 (oversold)
            if prev_row['rsi'] >= 30 and row['rsi'] < 30:
                if position == 0:
                    shares = capital / row['close']
                    capital = 0
                    position = 1
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "BUY",
                        "price": row['close'],
                        "rsi": row['rsi']
                    })

            # Sell when RSI goes above 70 (overbought)
            elif prev_row['rsi'] <= 70 and row['rsi'] > 70:
                if position == 1:
                    capital = shares * row['close']
                    shares = 0
                    position = 0
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "SELL",
                        "price": row['close'],
                        "rsi": row['rsi']
                    })

        final_value = capital + (shares * df.iloc[-1]['close']) if position == 1 else capital

        return self._calculate_metrics(initial_capital, final_value, trades, len(df))

    def _macd_backtest(self, df: pd.DataFrame, initial_capital: float) -> dict:
        """MACD crossover strategy."""
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']

        position = 0
        trades = []
        capital = initial_capital
        shares = 0

        for i in range(30, len(df)):
            row = df.iloc[i]
            prev_row = df.iloc[i-1]

            # Buy when MACD crosses above signal
            if prev_row['macd_histogram'] <= 0 and row['macd_histogram'] > 0:
                if position == 0:
                    shares = capital / row['close']
                    capital = 0
                    position = 1
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "BUY",
                        "price": row['close'],
                        "macd": row['macd']
                    })

            # Sell when MACD crosses below signal
            elif prev_row['macd_histogram'] >= 0 and row['macd_histogram'] < 0:
                if position == 1:
                    capital = shares * row['close']
                    shares = 0
                    position = 0
                    trades.append({
                        "date": str(row.name.date()),
                        "type": "SELL",
                        "price": row['close'],
                        "macd": row['macd']
                    })

        final_value = capital + (shares * df.iloc[-1]['close']) if position == 1 else capital

        return self._calculate_metrics(initial_capital, final_value, trades, len(df))

    def _calculate_metrics(
        self,
        initial_capital: float,
        final_value: float,
        trades: list,
        total_days: int
    ) -> dict:
        """Calculate backtest performance metrics."""
        total_return = ((final_value - initial_capital) / initial_capital) * 100
        total_trades = len(trades)
        winning_trades = sum(1 for i, t in enumerate(trades) if i > 0 and t['type'] == 'SELL' and trades[i-1]['type'] == 'BUY' and t['value'] > trades[i-1]['price'] * trades[i-1]['shares'])
        losing_trades = total_trades // 2 - winning_trades if total_trades > 0 else 0

        win_rate = (winning_trades / (winning_trades + losing_trades) * 100) if (winning_trades + losing_trades) > 0 else 0

        # Annualized return
        years = total_days / 365
        annualized_return = ((final_value / initial_capital) ** (1 / years) - 1) * 100 if years > 0 else 0

        return {
            "final_value": round(final_value, 2),
            "total_return": round(total_return, 2),
            "annualized_return": round(annualized_return, 2),
            "total_trades": total_trades,
            "winning_trades": winning_trades,
            "losing_trades": losing_trades,
            "win_rate": round(win_rate, 1),
            "trades": trades[:20]  # Limit to first 20 trades
        }


backtest_service = BacktestService()
