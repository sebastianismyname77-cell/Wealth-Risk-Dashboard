"""
portfolio.py — the "math brain" of the dashboard.

This file has NO buttons or charts in it. It only does two jobs:
  1. Download stock prices from the internet (using the yfinance library).
  2. Do the math to turn those prices into portfolio numbers.

Keeping the math separate from the web page (app.py) is a common habit
programmers use. It makes each file shorter and easier to understand.

Quick vocabulary:
  - "ticker": the short code for an investment, like AAPL (Apple) or SPY
    (a fund that holds the 500 biggest US companies).
  - "weight": how much of your money goes into each ticker, as a percent.
  - "return": how much something went up or down, as a percent.
  - "function": a reusable recipe. You give it inputs, it gives back an
    output. In Python you create one with the word `def`.
"""

# "import" means "load a toolbox someone else already built".
import pandas as pd  # pandas: works with tables of data (like Excel in code)
import yfinance as yf  # yfinance: downloads free price data from Yahoo Finance


def parse_portfolio(text):
    """
    Turn what the user typed into a Python dictionary.

    The user types one holding per line, like:
        SPY 40
        AAPL 30
        BND 30

    We return:  {"SPY": 40.0, "AAPL": 30.0, "BND": 30.0}
    (A "dictionary" is a list of label -> value pairs.)

    If something is typed wrong, we "raise" an error with a friendly message,
    which the web page then shows to the user.
    """
    holdings = {}  # start with an empty dictionary

    # .splitlines() breaks the text into a list of lines.
    # enumerate(..., start=1) also gives us the line number (1, 2, 3...).
    for line_number, line in enumerate(text.splitlines(), start=1):
        # Allow commas or "%" signs, then remove extra spaces at the ends.
        line = line.replace(",", " ").replace("%", " ").strip()
        if not line:
            continue  # skip blank lines

        parts = line.split()  # "SPY 40" -> ["SPY", "40"]
        if len(parts) != 2:
            raise ValueError(
                f"Line {line_number} should look like 'SPY 40' (a ticker, "
                f"a space, then a percent). I got: '{line}'"
            )

        ticker = parts[0].upper()  # make it capital letters: "spy" -> "SPY"
        try:
            weight = float(parts[1])  # turn the text "40" into the number 40.0
        except ValueError:
            raise ValueError(f"Line {line_number}: '{parts[1]}' is not a number.")

        if weight <= 0:
            raise ValueError(f"Line {line_number}: the percent must be above 0.")

        # If a ticker is typed twice, add the two weights together.
        holdings[ticker] = holdings.get(ticker, 0) + weight

    if not holdings:
        raise ValueError("Please enter at least one holding, like 'SPY 100'.")

    total = sum(holdings.values())
    # We allow a tiny bit of rounding wiggle room (e.g. 33.3 + 33.3 + 33.4).
    if abs(total - 100) > 0.01:
        raise ValueError(f"Your percents add up to {total:g}%. They need to add up to 100%.")

    return holdings


def download_prices(tickers, years=5):
    """
    Download daily closing prices for each ticker for the last `years` years.

    Returns a table (a pandas "DataFrame"):
      - each ROW is one trading day
      - each COLUMN is one ticker
      - each cell is that day's closing price

    auto_adjust=True means prices are adjusted for dividends and stock splits,
    so the returns we calculate are fair "total returns".
    """
    data = yf.download(
        tickers=list(tickers),
        period=f"{years}y",  # e.g. "5y" = five years
        auto_adjust=True,
        progress=False,  # don't print a progress bar
    )

    if data is None or data.empty:
        raise ValueError("No price data came back. Check the tickers and your internet connection.")

    # yfinance gives us Open, High, Low, Close, Volume. We only need Close.
    prices = data["Close"]

    # With just one ticker, pandas may hand back a single column ("Series")
    # instead of a table. This turns it into a one-column table either way.
    if isinstance(prices, pd.Series):
        prices = prices.to_frame(name=list(tickers)[0])

    # Find tickers that came back completely empty (probably a typo).
    missing = [t for t in tickers if t not in prices.columns or prices[t].isna().all()]
    if missing:
        raise ValueError(
            "I couldn't find prices for: " + ", ".join(missing)
            + ". Check the spelling (for example, Apple is AAPL)."
        )

    # Keep columns in the same order the user typed them.
    prices = prices[list(tickers)]

    # Some investments started trading later than others (or have holiday gaps).
    # dropna() removes any day where at least one price is missing, so every
    # ticker is compared over the exact same days.
    return prices.dropna()


def portfolio_value(prices, weights, starting_amount=10_000):
    """
    Pretend we invested `starting_amount` dollars on the first day, split by
    the weights, and then never touched it ("buy and hold").

    Example: $10,000 with 40% SPY -> $4,000 goes into SPY on day one.
    If SPY's price later doubles, that $4,000 becomes $8,000.

    Returns a table with one column per ticker (dollars in that holding each
    day) plus a "Total" column (the whole portfolio each day).
    """
    # How many dollars go into each ticker on day one.
    dollars = {t: starting_amount * w / 100 for t, w in weights.items()}

    # prices.iloc[0] is the first row = prices on the first day.
    # Dividing every day's price by the first day's price gives "growth of $1":
    # 1.0 on day one, 1.5 if it went up 50%, 0.8 if it fell 20%, and so on.
    growth = prices / prices.iloc[0]

    # Multiply each column's growth by the dollars we put in.
    values = growth * pd.Series(dollars)

    # Add the holdings across each row to get the whole portfolio's value.
    values["Total"] = values.sum(axis=1)
    return values


def summary_stats(values):
    """
    Work out the headline numbers for the whole portfolio.

    - total_return: how much it grew from start to end, e.g. 0.80 = +80%.
    - annual_return: the average yearly growth rate (called "CAGR",
      Compound Annual Growth Rate). It answers: "If it grew by the same
      percent every year, what percent would that be?"
    """
    total = values["Total"]
    start, end = total.iloc[0], total.iloc[-1]

    # Number of years between the first and last date (365.25 counts leap years).
    years = (total.index[-1] - total.index[0]).days / 365.25

    total_return = end / start - 1
    annual_return = (end / start) ** (1 / years) - 1 if years > 0 else 0.0

    return {
        "start_value": start,
        "end_value": end,
        "total_return": total_return,
        "annual_return": annual_return,
        "years": years,
        "start_date": total.index[0],
        "end_date": total.index[-1],
    }


def holding_returns(prices):
    """Total return of each individual ticker from the first day to the last."""
    return prices.iloc[-1] / prices.iloc[0] - 1


def yearly_returns(values):
    """
    The portfolio's return in each calendar year (2021, 2022, ...).

    resample("YE") groups the days by year-end; .last() takes the final value
    of each year. pct_change() then compares each year to the one before.
    The first year is partial (it starts on our first day), so we measure it
    from the very first value instead.
    """
    total = values["Total"]
    year_end = total.resample("YE").last()
    returns = year_end.pct_change()
    returns.iloc[0] = year_end.iloc[0] / total.iloc[0] - 1
    returns.index = returns.index.year  # label rows 2021, 2022... instead of full dates
    return returns


def daily_returns(prices):
    """
    Each day's percent change for every ticker.

    We don't chart these yet, but Phase 2 (risk metrics like volatility and
    the Sharpe ratio) is built on top of daily returns.
    """
    return prices.pct_change().dropna()
