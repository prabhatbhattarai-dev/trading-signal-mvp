import numpy as np
import pandas as pd


def fetch_data(symbol: str, period: str = "1y", interval: str = "1d") -> pd.DataFrame:
    import yfinance as yf

    df = yf.download(
        symbol,
        period=period,
        interval=interval,
        auto_adjust=False,
        progress=False,
    )

    if df is None or df.empty:
        raise ValueError(f"No data returned for {symbol}")

    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)

    df = df.rename(columns=str.title)
    needed = ["Open", "High", "Low", "Close", "Volume"]
    missing = [column for column in needed if column not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[needed].dropna()
    if len(df) < 30:
        raise ValueError("Not enough data to calculate indicators")

    return df


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["EMA_FAST"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA_SLOW"] = df["Close"].ewm(span=26, adjust=False).mean()

    delta = df["Close"].diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    df["RSI"] = (100 - (100 / (1 + rs))).fillna(50)

    prev_close = df["Close"].shift(1)
    true_range = pd.concat(
        [
            df["High"] - df["Low"],
            (df["High"] - prev_close).abs(),
            (df["Low"] - prev_close).abs(),
        ],
        axis=1,
    ).max(axis=1)
    df["ATR"] = true_range.ewm(alpha=1 / 14, min_periods=14, adjust=False).mean()
    df["ATR"] = df["ATR"].bfill()

    return df


def generate_signal(
    df: pd.DataFrame, atr_sl_mult: float = 1.5, atr_tp_mult: float = 2.5
) -> dict:
    last = df.iloc[-1]
    close = float(last["Close"])
    ema_fast = float(last["EMA_FAST"])
    ema_slow = float(last["EMA_SLOW"])
    rsi = float(last["RSI"])
    atr = float(last["ATR"])

    if pd.isna(atr) or atr <= 0:
        return {
            "signal": "NEUTRAL",
            "reason": "ATR unavailable",
            "price": close,
        }

    signal = "NEUTRAL"
    reason = "No clear setup"
    if ema_fast > ema_slow and rsi < 70:
        signal = "LONG"
        reason = "EMA fast above slow and RSI below overbought"
    elif ema_fast < ema_slow and rsi > 30:
        signal = "SHORT"
        reason = "EMA fast below slow and RSI above oversold"

    if signal == "LONG":
        entry = close
        stop_loss = entry - atr_sl_mult * atr
        take_profit = entry + atr_tp_mult * atr
    elif signal == "SHORT":
        entry = close
        stop_loss = entry + atr_sl_mult * atr
        take_profit = entry - atr_tp_mult * atr
    else:
        entry = close
        stop_loss = None
        take_profit = None

    return {
        "symbol": None,
        "signal": signal,
        "reason": reason,
        "price": round(close, 6),
        "entry": round(entry, 6),
        "stop_loss": round(stop_loss, 6) if stop_loss is not None else None,
        "take_profit": round(take_profit, 6) if take_profit is not None else None,
        "atr": round(atr, 6),
        "rsi": round(rsi, 2),
        "ema_fast": round(ema_fast, 6),
        "ema_slow": round(ema_slow, 6),
        "risk_reward": (
            round(atr_tp_mult / atr_sl_mult, 2) if stop_loss is not None else None
        ),
    }


def analyze_symbol(symbol: str, period: str = "1y", interval: str = "1d") -> dict:
    df = add_indicators(fetch_data(symbol, period=period, interval=interval))
    result = generate_signal(df)
    result["symbol"] = symbol.upper()
    result["period"] = period
    result["interval"] = interval
    result["last_candle_time"] = str(df.index[-1])
    return result


def backtest_symbol(
    symbol: str,
    period: str = "2y",
    interval: str = "1d",
    atr_sl_mult: float = 1.5,
    atr_tp_mult: float = 2.5,
) -> dict:
    """Run a simple next-candle-open long/short backtest using ATR exits."""
    df = add_indicators(fetch_data(symbol, period=period, interval=interval))

    trades = []
    position = None

    for i in range(1, len(df) - 1):
        row = df.iloc[i]
        next_row = df.iloc[i + 1]

        if position is None:
            ema_fast = float(row["EMA_FAST"])
            ema_slow = float(row["EMA_SLOW"])
            rsi = float(row["RSI"])
            atr = float(row["ATR"])
            if pd.isna(atr) or atr <= 0:
                continue

            side = None
            if ema_fast > ema_slow and rsi < 70:
                side = "long"
            elif ema_fast < ema_slow and rsi > 30:
                side = "short"

            if side:
                entry = float(next_row["Open"])
                if side == "long":
                    stop_loss = entry - atr_sl_mult * atr
                    take_profit = entry + atr_tp_mult * atr
                else:
                    stop_loss = entry + atr_sl_mult * atr
                    take_profit = entry - atr_tp_mult * atr

                position = {
                    "side": side,
                    "entry": entry,
                    "sl": stop_loss,
                    "tp": take_profit,
                    "entry_time": str(df.index[i + 1]),
                }
        else:
            high = float(row["High"])
            low = float(row["Low"])
            exit_price = None
            exit_reason = None

            if position["side"] == "long":
                if low <= position["sl"]:
                    exit_price = position["sl"]
                    exit_reason = "stop_loss"
                elif high >= position["tp"]:
                    exit_price = position["tp"]
                    exit_reason = "take_profit"
            else:
                if high >= position["sl"]:
                    exit_price = position["sl"]
                    exit_reason = "stop_loss"
                elif low <= position["tp"]:
                    exit_price = position["tp"]
                    exit_reason = "take_profit"

            if exit_price is not None:
                if position["side"] == "long":
                    pnl = exit_price - position["entry"]
                    pnl_pct = (exit_price / position["entry"] - 1) * 100
                else:
                    pnl = position["entry"] - exit_price
                    pnl_pct = (position["entry"] / exit_price - 1) * 100

                trades.append(
                    {
                        **position,
                        "exit": round(exit_price, 6),
                        "exit_reason": exit_reason,
                        "exit_time": str(df.index[i]),
                        "pnl": round(pnl, 6),
                        "pnl_pct": round(pnl_pct, 4),
                    }
                )
                position = None

    wins = [trade for trade in trades if trade["pnl"] > 0]
    losses = [trade for trade in trades if trade["pnl"] <= 0]
    total_pnl = sum(trade["pnl"] for trade in trades)

    return {
        "symbol": symbol.upper(),
        "period": period,
        "interval": interval,
        "trades_count": len(trades),
        "wins": len(wins),
        "losses": len(losses),
        "win_rate": round(len(wins) / len(trades) * 100, 2) if trades else 0,
        "total_pnl": round(total_pnl, 6),
        "trades": trades[-50:],
    }
