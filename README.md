# Stock Price Trend Visualizer

Interactive financial analytics dashboard built with **Python**, **Streamlit**, **Plotly**, and **yfinance** to analyze NSE (`.NS`), BSE (`.BO`), and global equities in real time.
TO ACCESS THE APP - https://stock-price-trend-visualizer-bax76lqpbcrudgcwpdqyiw.streamlit.app/

## Features
- **Interactive Candlestick Charts (OHLC):** Zoom, pan, and inspect daily prices with automatic currency detection (`₹` / `$`).
- **Technical Indicators:** Toggle overlays and sub-charts for **SMA (20 & 50)**, **EMA (20)**, **RSI (14)**, and **MACD (12, 26, 9)**.
- **Multi-Stock Comparison:** Compare normalized percentage returns across multiple tickers on a single chart.
- **KPI Summary & CSV Export:** View Latest Close, Period High/Low, Volume, and download full indicator datasets as `.csv`.

## Run Locally

    python -m pip install -r requirements.txt
    python -m streamlit run app.py
