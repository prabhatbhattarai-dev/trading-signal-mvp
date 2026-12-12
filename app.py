from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from strategy import analyze_symbol, backtest_symbol

app = FastAPI(title="Chart Signal Bot MVP")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "result": None},
    )


@app.post("/analyze", response_class=HTMLResponse)
def analyze_page(
    request: Request,
    symbol: str = Form(...),
    period: str = Form("1y"),
    interval: str = Form("1d"),
):
    try:
        result = analyze_symbol(symbol, period=period, interval=interval)
    except Exception as error:
        result = {"error": str(error)}

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "result": result},
    )


@app.get("/api/analyze")
def api_analyze(symbol: str, period: str = "1y", interval: str = "1d"):
    return analyze_symbol(symbol, period=period, interval=interval)


@app.get("/api/backtest")
def api_backtest(
    symbol: str,
    period: str = "2y",
    interval: str = "1d",
    atr_sl_mult: float = 1.5,
    atr_tp_mult: float = 2.5,
):
    return backtest_symbol(
        symbol,
        period=period,
        interval=interval,
        atr_sl_mult=atr_sl_mult,
        atr_tp_mult=atr_tp_mult,
    )
