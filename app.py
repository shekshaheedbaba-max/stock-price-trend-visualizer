import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Stock Price Trend Visualizer", layout="wide")
st.title("Stock Price Trend Visualizer")

# --- Sidebar Controls ---
st.sidebar.header("Configuration")
ticker = st.sidebar.text_input("Primary Ticker (e.g., RELIANCE.NS, TCS.NS, AAPL)", value="RELIANCE.NS").strip().upper()
period = st.sidebar.selectbox("Time Period", ["1mo", "3mo", "6mo", "1y", "2y", "5y"], index=3)

st.sidebar.subheader("Technical Indicators")
show_sma20 = st.sidebar.checkbox("SMA 20", value=True)
show_sma50 = st.sidebar.checkbox("SMA 50", value=True)
show_ema20 = st.sidebar.checkbox("EMA 20", value=False)
show_rsi = st.sidebar.checkbox("RSI (14)", value=True)
show_macd = st.sidebar.checkbox("MACD (12, 26, 9)", value=False)

st.sidebar.subheader("Compare Stocks")
compare_tickers = st.sidebar.multiselect(
    "Normalized Return Comparison",
    options=["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "AAPL", "MSFT", "NVDA"],
    default=["RELIANCE.NS", "TCS.NS"]
)

# --- Data Fetching (Cached for 1 Hour) ---
@st.cache_data(ttl=3600)
def fetch_stock_data(symbol: str, timeframe: str) -> pd.DataFrame:
    df = yf.download(symbol, period=timeframe, multi_level_index=False, progress=False)
    return df.dropna()

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["SMA_20"] = df["Close"].rolling(window=20).mean()
    df["SMA_50"] = df["Close"].rolling(window=50).mean()
    df["EMA_20"] = df["Close"].ewm(span=20, adjust=False).mean()

    # RSI (14)
    delta = df["Close"].diff()
    gain = delta.clip(lower=0).rolling(window=14).mean()
    loss = -delta.clip(upper=0).rolling(window=14).mean()
    rs = gain / loss.replace(0, pd.NA)
    df["RSI"] = 100 - (100 / (1 + rs))

    # MACD (12, 26, 9)
    ema12 = df["Close"].ewm(span=12, adjust=False).mean()
    ema26 = df["Close"].ewm(span=26, adjust=False).mean()
    df["MACD"] = ema12 - ema26
    df["Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()
    return df

# --- Main App ---
if not ticker:
    st.warning("Enter a valid stock ticker in the sidebar.")
    st.stop()

data = fetch_stock_data(ticker, period)
if data.empty:
    st.error(f"No data found for '{ticker}'. For NSE stocks, add '.NS' (e.g., TCS.NS).")
    st.stop()

df = add_indicators(data)
currency = "₹" if ticker.endswith((".NS", ".BO")) else "$"

# --- KPI Metrics ---
latest_close = float(df["Close"].iloc[-1])
prev_close = float(df["Close"].iloc[-2]) if len(df) > 1 else latest_close
pct_change = ((latest_close - prev_close) / prev_close) * 100
period_high = float(df["High"].max())
period_low = float(df["Low"].min())

col1, col2, col3, col4 = st.columns(4)
col1.metric("Latest Close", f"{currency}{latest_close:,.2f}", f"{pct_change:+.2f}%")
col2.metric("Period High", f"{currency}{period_high:,.2f}")
col3.metric("Period Low", f"{currency}{period_low:,.2f}")
col4.metric("Latest Volume", f"{int(df['Volume'].iloc[-1]):,}")

# --- Interactive Candlestick + Indicators Chart ---
rows = 1 + int(show_rsi) + int(show_macd)
row_heights = [0.6] + [0.2] * (rows - 1) if rows > 1 else [1.0]
subplot_titles = [f"{ticker} Price & Moving Averages"]
if show_rsi:
    subplot_titles.append("RSI (14)")
if show_macd:
    subplot_titles.append("MACD")

fig = make_subplots(
    rows=rows, cols=1, shared_xaxes=True,
    vertical_spacing=0.06, row_heights=row_heights,
    subplot_titles=subplot_titles
)

fig.add_trace(
    go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"],
        low=df["Low"], close=df["Close"], name="OHLC"
    ), row=1, col=1
)

if show_sma20:
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_20"], name="SMA 20", line=dict(width=1.5)), row=1, col=1)
if show_sma50:
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA_50"], name="SMA 50", line=dict(width=1.5)), row=1, col=1)
if show_ema20:
    fig.add_trace(go.Scatter(x=df.index, y=df["EMA_20"], name="EMA 20", line=dict(width=1.5, dash="dot")), row=1, col=1)

current_row = 2
if show_rsi:
    fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI", line=dict(color="purple")), row=current_row, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", row=current_row, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", row=current_row, col=1)
    current_row += 1

if show_macd:
    fig.add_trace(go.Scatter(x=df.index, y=df["MACD"], name="MACD", line=dict(color="blue")), row=current_row, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df["Signal"], name="Signal", line=dict(color="orange")), row=current_row, col=1)

fig.update_layout(height=350 + 200 * rows, xaxis_rangeslider_visible=False, template="plotly_white")
st.plotly_chart(fig, width="stretch")

# --- Multi-Stock Comparison ---
if compare_tickers:
    st.subheader("Multi-Stock Normalized Return Comparison (%)")
    comp_fig = go.Figure()
    for sym in compare_tickers:
        c_df = fetch_stock_data(sym, period)
        if not c_df.empty:
            norm_return = ((c_df["Close"] / c_df["Close"].iloc[0]) - 1) * 100
            comp_fig.add_trace(go.Scatter(x=c_df.index, y=norm_return, mode="lines", name=sym))
    comp_fig.update_layout(yaxis_title="Return (%)", template="plotly_white", height=400)
    st.plotly_chart(comp_fig, width="stretch")

# --- Data Preview & Export ---
with st.expander("View Raw Data & Export CSV"):
    st.dataframe(df.tail(20), width="stretch")
    csv_bytes = df.to_csv().encode("utf-8")
    st.download_button(
        label="Download Full Dataset as CSV",
        data=csv_bytes,
        file_name=f"{ticker}_{period}_data.csv",
        mime="text/csv"
    )