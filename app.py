"""
app.py — the web page you see in your browser.

Streamlit turns this ordinary Python file into a website. Every time you
change an input on the page, Streamlit re-runs this whole file from top to
bottom and redraws the page. That's it: no web design knowledge needed.

To start the app, open Terminal in this folder and type:
    streamlit run app.py
"""

import plotly.express as px  # plotly: makes interactive charts (hover, zoom)
import streamlit as st  # streamlit: turns Python into a web page

# Load our own math functions from portfolio.py (the other file in this folder).
import portfolio as pf

# ---------------------------------------------------------------------------
# 1. Page setup
# ---------------------------------------------------------------------------
# This must be the first Streamlit command. "wide" uses the full screen width.
st.set_page_config(page_title="Wealth Management Risk Dashboard", page_icon="📈", layout="wide")

st.title("📈 Wealth Management Risk Dashboard")
st.caption("Phase 1: see how a portfolio would have grown over the last few years.")

# ---------------------------------------------------------------------------
# 2. The sidebar: where the user types their portfolio
# ---------------------------------------------------------------------------
# Anything inside "with st.sidebar:" appears in the panel on the left.
with st.sidebar:
    st.header("Your portfolio")

    # A big text box. The second argument is the starting text.
    portfolio_text = st.text_area(
        "One holding per line: ticker, then percent",
        value="SPY 40\nAAPL 30\nBND 30",
        height=150,
        help="SPY = S&P 500 fund, AAPL = Apple, BND = a US bond fund. Percents must add up to 100.",
    )

    # A number box for how much money we pretend to invest.
    starting_amount = st.number_input(
        "Starting amount ($)", min_value=100, value=10_000, step=1_000
    )

    # A slider for how many years of history to look at.
    years = st.slider("Years of history", min_value=1, max_value=10, value=5)

    st.caption("Prices come from Yahoo Finance through the free yfinance library.")


# ---------------------------------------------------------------------------
# 3. Download prices (with caching)
# ---------------------------------------------------------------------------
# @st.cache_data is a "decorator": a label that changes how the function below
# behaves. It makes Streamlit remember the answer, so if you ask for the same
# tickers again it doesn't re-download them. ttl=3600 means "forget after
# 3600 seconds (1 hour)" so prices stay fresh.
@st.cache_data(ttl=3600, show_spinner="Downloading prices...")
def load_prices(tickers, years):
    return pf.download_prices(tickers, years)


# "try / except" means: try to run this code, and if an error happens, jump
# to the "except" part instead of crashing. We use it to show friendly errors.
try:
    weights = pf.parse_portfolio(portfolio_text)
    prices = load_prices(tuple(weights.keys()), years)
except ValueError as error:
    st.error(str(error))
    st.stop()  # stop drawing the rest of the page
except Exception as error:  # any other unexpected problem (e.g. no internet)
    st.error(f"Something went wrong while downloading prices: {error}")
    st.stop()

# Do all the math using the functions in portfolio.py.
values = pf.portfolio_value(prices, weights, starting_amount)
stats = pf.summary_stats(values)

# ---------------------------------------------------------------------------
# 4. Headline numbers
# ---------------------------------------------------------------------------
st.subheader(
    f"From {stats['start_date']:%b %d, %Y} to {stats['end_date']:%b %d, %Y}"
)

# st.columns(4) splits the row into 4 side-by-side boxes.
col1, col2, col3, col4 = st.columns(4)
# f"{number:,.0f}" formats a number with commas and no decimals: 10000 -> 10,000
# f"{number:+.1%}" shows it as a percent with a + or - sign: 0.253 -> +25.3%
col1.metric("Started with", f"${stats['start_value']:,.0f}")
col2.metric("Worth today", f"${stats['end_value']:,.0f}")
col3.metric("Total return", f"{stats['total_return']:+.1%}")
col4.metric(
    "Average yearly return",
    f"{stats['annual_return']:+.1%}",
    help="Also called CAGR: the steady yearly growth rate that would give the same end result.",
)

# ---------------------------------------------------------------------------
# 5. Charts
# ---------------------------------------------------------------------------
left, right = st.columns([2, 1])  # left column is twice as wide as the right

with left:
    st.markdown("**Portfolio value over time**")
    # A line chart of the "Total" column. Hover over it to see exact values.
    fig = px.line(values, y="Total", labels={"Total": "Value ($)", "index": "Date"})
    fig.update_layout(showlegend=False, margin=dict(l=0, r=0, t=10, b=0), yaxis_tickprefix="$")
    st.plotly_chart(fig, width="stretch")

with right:
    st.markdown("**Starting allocation**")
    # A donut (pie) chart showing how the money was split on day one.
    fig = px.pie(names=list(weights.keys()), values=list(weights.values()), hole=0.45)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(fig, width="stretch")

left, right = st.columns(2)

with left:
    st.markdown("**Each holding's value over time**")
    # Drop the "Total" column so we only see the individual holdings.
    fig = px.line(values.drop(columns="Total"), labels={"value": "Value ($)", "index": "Date", "variable": "Ticker"})
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), yaxis_tickprefix="$")
    st.plotly_chart(fig, width="stretch")

with right:
    st.markdown("**Return in each calendar year**")
    yearly = pf.yearly_returns(values)
    # Color bars green for up years and red for down years.
    colors = ["#2e7d32" if r >= 0 else "#c62828" for r in yearly]
    fig = px.bar(x=yearly.index.astype(str), y=yearly.values, labels={"x": "Year", "y": "Return"})
    fig.update_traces(marker_color=colors)
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), yaxis_tickformat=".0%")
    st.plotly_chart(fig, width="stretch")
    st.caption("The first year is partial: it starts on the first day of data.")

# ---------------------------------------------------------------------------
# 6. A table with the details for each holding
# ---------------------------------------------------------------------------
st.markdown("**Holdings detail**")
returns = pf.holding_returns(prices)
table = {
    "Ticker": list(weights.keys()),
    "Starting %": [f"{w:g}%" for w in weights.values()],
    "Invested": [f"${starting_amount * w / 100:,.0f}" for w in weights.values()],
    "Worth today": [f"${values[t].iloc[-1]:,.0f}" for t in weights],
    "Return": [f"{returns[t]:+.1%}" for t in weights],
    # Holdings that grew faster now take up a bigger slice of the portfolio.
    "% of portfolio today": [f"{values[t].iloc[-1] / stats['end_value']:.1%}" for t in weights],
}
st.dataframe(table, hide_index=True, width="stretch")

st.caption(
    "This tool is for learning, not financial advice. Past returns don't predict future returns."
)
