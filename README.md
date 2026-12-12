# Signal Desk

A static crypto-market dashboard that calculates EMA (9/21/50), RSI (14), and ATR (14) from public Binance candles. It displays a simple long, short, or wait setup with ATR-based reference levels. Signals are educational indicators, not financial advice.

## Run locally

Open `index.html` in a browser with an internet connection. Market data is requested from the Binance public market-data API; no API key or backend is required.

## Deploy with GitHub Pages

The site is a single static `index.html` file at the repository root. In **Settings → Pages**, choose **Deploy from a branch**, select `main` and `/(root)`, then save. GitHub Pages will publish the site at `https://prabhatbhattarai-dev.github.io/trading-signal-mvp/`.

The dashboard needs browser access to the Binance public API to load market data. If that service is unavailable or blocked on your network, the page will display an error and no signal.
