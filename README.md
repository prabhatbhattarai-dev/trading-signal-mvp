# Trading Signal MVP

A Python/FastAPI app that downloads OHLCV data with yfinance, calculates EMA, RSI, and ATR, and returns signal-only analysis with entry, stop-loss, and take-profit levels. It includes a simple web page, JSON analysis API, and basic backtest endpoint.

This project does **not** place live trades. Educational use only; it is not financial advice. Backtests are illustrative and do not account for fees, slippage, or all market execution risks.

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app:app --reload
```

Open <http://127.0.0.1:8000>.

## API

```text
GET /api/analyze?symbol=BTC-USD&period=1y&interval=1d
GET /api/backtest?symbol=BTC-USD&period=2y&interval=1d
```

The backtest endpoint also accepts `atr_sl_mult` and `atr_tp_mult` to set the ATR-based stop-loss and take-profit distances.
