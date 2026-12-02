
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from datetime import date

st.set_page_config(
    page_title="MarketMind AI",
    page_icon="📈",
    layout="wide"
)

st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
[data-testid="stMetric"] {
    background: #151e32;
    padding: 18px;
    border: 1px solid #27344c;
    border-radius: 12px;
}
h1, h2, h3 {
    color: #e2e8f0;
}
div.stButton > button {
    border-radius: 9px;
    border: 1px solid #334155;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("📈 MarketMind AI")
st.sidebar.caption("Your intelligent market companion")

page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Stock Explorer", "Watchlist",
     "Virtual Portfolio", "AI Assistant", "About"]
)

st.sidebar.divider()
st.sidebar.caption("Market data may be delayed.")

def get_history(symbol, period="1mo"):
    try:
        data = yf.Ticker(symbol).history(period=period)
        if data.empty:
            return None
        return data
    except Exception:
        return None

def show_chart(data, title):
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=data.index,
        y=data["Close"],
        mode="lines",
        name="Closing price",
        line=dict(color="#38bdf8", width=2),
        fill="tozeroy",
        fillcolor="rgba(56,189,248,0.08)"
    ))
    fig.update_layout(
        title=title,
        template="plotly_dark",
        paper_bgcolor="#0b1020",
        plot_bgcolor="#0b1020",
        height=380,
        margin=dict(l=10, r=10, t=50, b=10),
        xaxis_title="Date",
        yaxis_title="Price",
        hovermode="x unified"
    )
    st.plotly_chart(fig, use_container_width=True)

if page == "Dashboard":
    st.title("📊 MarketMind AI")
    st.caption("Understand the markets. Learn with intelligence.")
    st.success("Welcome to your personal market analysis dashboard.")

    st.subheader("Global Market Overview")

    markets = [
        ("NIFTY 50", "^NSEI"),
        ("SENSEX", "^BSESN"),
        ("S&P 500", "^GSPC"),
        ("NASDAQ", "^IXIC")
    ]

    cols = st.columns(4)

    for col, (name, symbol) in zip(cols, markets):
        with col:
            data = get_history(symbol, "5d")
            if data is not None and len(data) >= 2:
                latest = data["Close"].iloc[-1]
                previous = data["Close"].iloc[-2]
                change = latest - previous
                percent = change / previous * 100
                st.metric(name, f"{latest:,.2f}",
                          f"{percent:+.2f}%")
            else:
                st.metric(name, "Unavailable", "Data unavailable")

    st.divider()
    st.subheader("Market Trend Explorer")

    selected = st.selectbox(
        "Choose a market",
        ["NIFTY 50", "SENSEX", "S&P 500", "NASDAQ"]
    )

    symbols = {
        "NIFTY 50": "^NSEI",
        "SENSEX": "^BSESN",
        "S&P 500": "^GSPC",
        "NASDAQ": "^IXIC"
    }

    period = st.selectbox(
        "Chart period",
        ["1mo", "3mo", "6mo", "1y", "5y"]
    )

    history = get_history(symbols[selected], period)

    if history is not None:
        show_chart(history, selected)
    else:
        st.warning("Market data is temporarily unavailable.")

    st.info(
        "Market prices are supplied by Yahoo Finance and may be "
        "delayed. This dashboard is for educational purposes."
    )

elif page == "Stock Explorer":
    st.title("🔍 Stock Explorer")
    st.write("Explore company prices and historical performance.")

    symbol = st.text_input(
        "Enter a stock ticker",
        value="RELIANCE.NS",
        help="Examples: RELIANCE.NS, TCS.NS, INFY.NS, AAPL"
    ).strip().upper()

    period = st.selectbox(
        "Historical period",
        ["1mo", "3mo", "6mo", "1y", "5y"]
    )

    if st.button("Analyze Stock"):
        with st.spinner("Fetching market information..."):
            history = get_history(symbol, period)

        if history is not None:
            latest = history["Close"].iloc[-1]
            first = history["Close"].iloc[0]
            change = (latest / first - 1) * 100

            a, b, c = st.columns(3)
            a.metric("Latest close", f"{latest:,.2f}")
            b.metric("Period change", f"{change:+.2f}%")
            c.metric("Trading days", len(history))

            show_chart(history, symbol)
            st.subheader("Recent price data")
            st.dataframe(history.tail(10), use_container_width=True)
        else:
            st.error("Stock data unavailable. Check the ticker.")

elif page == "Watchlist":
    st.title("⭐ My Watchlist")
    st.write("Track stocks that interest you.")

    if "watchlist" not in st.session_state:
        st.session_state.watchlist = [
            "RELIANCE.NS", "TCS.NS", "INFY.NS"
        ]

    new_stock = st.text_input(
        "Add a ticker", placeholder="Example: AAPL"
    ).strip().upper()

    if st.button("Add to Watchlist"):
        if new_stock and new_stock not in st.session_state.watchlist:
            st.session_state.watchlist.append(new_stock)
            st.success(f"{new_stock} added!")
        elif new_stock:
            st.info("This stock is already in your watchlist.")

    for symbol in st.session_state.watchlist:
        data = get_history(symbol, "5d")
        if data is not None and len(data) >= 2:
            latest = data["Close"].iloc[-1]
            previous = data["Close"].iloc[-2]
            st.metric(symbol, f"{latest:,.2f}",
                      f"{(latest / previous - 1) * 100:+.2f}%")
        else:
            st.write(f"{symbol}: Data unavailable")

    if st.session_state.watchlist:
        remove = st.selectbox(
            "Select a stock to remove",
            ["Choose a stock"] + st.session_state.watchlist
        )
        if st.button("Remove selected") and remove != "Choose a stock":
            st.session_state.watchlist.remove(remove)
            st.rerun()

elif page == "Virtual Portfolio":
    st.title("💼 Virtual Portfolio")
    st.caption("Practice tracking hypothetical investments. No real money.")

    if "portfolio" not in st.session_state:
        st.session_state.portfolio = []

    with st.form("portfolio_form"):
        symbol = st.text_input(
            "Stock ticker", placeholder="RELIANCE.NS"
        ).strip().upper()
        quantity = st.number_input(
            "Number of shares", min_value=1, value=1
        )
        purchase = st.number_input(
            "Simulated purchase price",
            min_value=0.01, value=100.0
        )
        submitted = st.form_submit_button("Add virtual holding")

        if submitted and symbol:
            st.session_state.portfolio.append({
                "Stock": symbol,
                "Quantity": quantity,
                "Purchase Price": purchase
            })
            st.success("Virtual holding added!")

    if st.session_state.portfolio:
        df = pd.DataFrame(st.session_state.portfolio)
        df["Investment Value"] = (
            df["Quantity"] * df["Purchase Price"]
        )
        st.dataframe(df, use_container_width=True)
        st.metric(
            "Total simulated investment",
            f"{df['Investment Value'].sum():,.2f}"
        )
    else:
        st.info("Your virtual portfolio is empty. Add a holding above.")

elif page == "AI Assistant":
    st.title("🤖 AI Stock Assistant")
    st.write("Ask questions about the stock market.")

    user_question = st.text_input("Ask your question:")

    if st.button("Ask AI"):
        if user_question:
            with st.spinner("AI is thinking..."):
                try:
                    from openai import OpenAI

                    client = OpenAI(
                        api_key=st.secrets["OPENAI_API_KEY"]
                    )

                    response = client.responses.create(
                        model="gpt-4.1-mini",
                        input=f"""
                        You are MarketMind AI, a helpful
                        stock market education assistant.

                        Answer this question clearly:
                        {user_question}

                        Explain financial terms simply.
                        Do not guarantee stock returns.
                        """
                    )

                    st.success("AI Answer")
                    st.write(response.output_text)

                except Exception as e:
                    st.error(f"Error: {e}")
        else:
            st.warning("Please enter a question.")

    st.title("🤖 MarketMind AI Assistant")
    st.write("Your friendly financial learning assistant.")

    questions = {
        "What is a stock?":
            "A stock represents a small ownership share in a company.",
        "What is an IPO?":
            "An Initial Public Offering (IPO) is when a private company "
            "offers its shares to the public for the first time.",
        "What is NIFTY 50?":
            "NIFTY 50 is an Indian stock market index representing "
            "50 major companies listed on the NSE.",
        "What is a bull market?":
            "A bull market is a period when market prices are generally "
            "rising and investor confidence is positive.",
        "What is a bear market?":
            "A bear market is a period of falling market prices and "
            "generally negative investor sentiment.",
        "What is diversification?":
            "Diversification means spreading investments across "
            "different assets to avoid relying on just one."
    }

    question = st.selectbox(
        "Choose a question",
        list(questions.keys()) + ["What is a stock market?"]
    )

    if st.button("Explain"):
        if question == "What is a stock market?":
            answer = (
                "A stock market is a place where people buy and sell "
                "shares of publicly listed companies."
            )
        else:
            answer = questions[question]
        st.info(answer)

    st.divider()
    st.caption(
        "This is a beginner educational assistant. "
        "It does not provide personalized financial advice."
    )

elif page == "About":
    st.title("About MarketMind AI")
    st.write("""
    MarketMind AI is an educational market analysis dashboard
    designed to make financial information easier to understand.

    **Our features**
    - Global market overview
    - Historical stock charts
    - Stock explorer
    - Personal watchlist
    - Virtual portfolio
    - Beginner-friendly financial assistant

    **Disclaimer:** This platform is for educational purposes only.
    It does not provide investment recommendations or guarantees.
    Market information may be delayed or unavailable.
    """)

st.sidebar.divider()
st.sidebar.caption("MarketMind AI • Learn. Explore. Understand.")
