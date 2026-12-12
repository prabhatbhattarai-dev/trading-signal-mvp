# Crypto Signal Dashboard

A single-file, static cryptocurrency analysis app. It uses plain JavaScript, the public Binance spot klines API, and TradingView Lightweight Charts; no Python server, build step, or API key is required.

## Run locally

Open `index.html` in a browser, or serve this directory with any static web server. The page needs an internet connection to load the chart library and Binance market data.

Enter a Binance spot pair such as `BTCUSDT` or `ETHUSDT`, then choose a candle interval and history size. The dashboard calculates EMA (12/26), RSI (14), and ATR (14) in the browser. Long/short signals use the EMA trend with RSI confirmation; entry, stop loss, and take profit are displayed in the dashboard and on the chart.

## GitHub Pages

The workflow in `.github/workflows/pages.yml` publishes the repository root whenever a commit is pushed to `main`. In the repository settings, set **Pages → Build and deployment → Source** to **GitHub Actions**. The first deployment runs after the workflow is pushed; check the Actions tab for its status.

If using a custom domain, configure it under **Pages → Custom domain** and ensure its DNS records point to GitHub Pages. A custom-domain site is served from the domain root, not from a repository-name path.

## Notes

Market data is fetched directly from `https://api.binance.com/api/v3/klines`. Availability depends on network access to Binance. Signals are informational only and are not financial advice.
