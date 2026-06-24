import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator
from ta.volatility import BollingerBands

st.set_page_config(
    page_title="AI Equity Research Platform",
    layout="wide"
)

st.title("AI Equity Research Platform")

ticker = st.sidebar.text_input(
    "Stock Ticker",
    "AAPL"
).upper()

@st.cache_data
def load_data(ticker):
    return yf.download(
        ticker,
        period="5y",
        auto_adjust=True,
        progress=False
    )

data = load_data(ticker)

if data.empty:
    st.error("Ticker not found")
    st.stop()

if isinstance(data["Close"], pd.DataFrame):
    close = data["Close"].iloc[:,0]
else:
    close = data["Close"]

data["SMA20"] = SMAIndicator(close,20).sma_indicator()
data["SMA50"] = SMAIndicator(close,50).sma_indicator()
data["SMA200"] = SMAIndicator(close,200).sma_indicator()

data["EMA20"] = EMAIndicator(close,20).ema_indicator()
data["EMA50"] = EMAIndicator(close,50).ema_indicator()

data["RSI"] = RSIIndicator(close,14).rsi()

bb = BollingerBands(close,20,2)

data["BB_High"] = bb.bollinger_hband()
data["BB_Low"] = bb.bollinger_lband()

macd = MACD(close)

data["MACD"] = macd.macd()
data["MACD_Signal"] = macd.macd_signal()

tab1,tab2,tab3 = st.tabs([
    "Price Chart",
    "Technical Analysis",
    "Fundamentals"
])

with tab1:

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=close,
            name="Close"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["SMA20"],
            name="SMA20"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["SMA50"],
            name="SMA50"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=data.index,
            y=data["SMA200"],
            name="SMA200"
        )
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with tab2:

    col1,col2 = st.columns(2)

    with col1:

        st.subheader("RSI")

        st.line_chart(
            data["RSI"]
        )

        current_rsi = data["RSI"].dropna().iloc[-1]

        if current_rsi > 70:
            st.warning("Overbought")
        elif current_rsi < 30:
            st.success("Oversold")
        else:
            st.info("Neutral")

    with col2:

        st.subheader("MACD")

        st.line_chart(
            data[["MACD","MACD_Signal"]]
        )

    st.subheader("Bollinger Bands")

    bb_df = pd.DataFrame({
        "Close": close,
        "Upper": data["BB_High"],
        "Lower": data["BB_Low"]
    })

    st.line_chart(bb_df)

with tab3:

    info = yf.Ticker(ticker).info

    fundamentals = {
        "Market Cap":
            info.get("marketCap"),

        "PE Ratio":
            info.get("trailingPE"),

        "Forward PE":
            info.get("forwardPE"),

        "PEG Ratio":
            info.get("pegRatio"),

        "Price To Book":
            info.get("priceToBook"),

        "Dividend Yield":
            info.get("dividendYield"),

        "ROE":
            info.get("returnOnEquity"),

        "Revenue Growth":
            info.get("revenueGrowth"),

        "Profit Margin":
            info.get("profitMargins"),

        "Debt To Equity":
            info.get("debtToEquity")
    }

    st.dataframe(
        pd.DataFrame(
            fundamentals.items(),
            columns=["Metric","Value"]
        ),
        use_container_width=True
    )

st.sidebar.metric(
    "Current Price",
    round(float(close.iloc[-1]),2)
)
