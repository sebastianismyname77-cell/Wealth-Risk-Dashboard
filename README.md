# 📈 Wealth Management Risk Dashboard

A free web app that shows how risky an investment portfolio is and how it has performed.
You type in a portfolio, such as **40% SPY, 30% AAPL, 30% BND**, and the app downloads
real market prices and draws charts for you.

> This project is for learning. It is not financial advice.

## What it does today (Phase 1)

- Downloads up to 10 years of daily prices for any stocks or funds you type in
- Shows what a starting amount (for example $10,000) would be worth today
- Shows the total return and the average yearly return
- Draws a chart of the portfolio's value over time
- Draws a pie chart of how your money was split
- Shows each holding's value over time and the return in each calendar year

## Coming next

| Phase | What gets added |
|---|---|
| 2. Risk metrics | Volatility, Sharpe ratio, max drawdown, beta against the S&P 500, correlation heatmap |
| 3. Advanced risk | Value at Risk (VaR), stress tests like "what if 2008 or 2020 happened again?" |
| 4. Planning | Monte Carlo retirement simulator, optimal portfolio weights |
| 5. Polish | Screenshots, a live demo link and a "what I learned" section |

---

## How to run it on a Mac (step by step, no experience needed)

You only need to do steps 1 to 4 **once**. After that, starting the app is just step 5.

### Step 1: Open Terminal

Terminal is an app where you type commands instead of clicking.

1. Press **Command (⌘) + Space** to open Spotlight search.
2. Type **Terminal** and press **Return**.

A window with a blinking cursor appears. That's where you'll paste the commands below.
After pasting a command, press **Return** to run it.

### Step 2: Install Python

Python is the programming language this app is written in.

1. Go to [python.org/downloads](https://www.python.org/downloads/) and click the big yellow
   **Download Python** button.
2. Open the downloaded file and click through the installer (the default choices are fine).
3. Check it worked by typing this in Terminal:

   ```bash
   python3 --version
   ```

   You should see something like `Python 3.13.1`. Any version 3.10 or newer is fine.

### Step 3: Download this project

1. On this project's GitHub page, click the green **Code** button, then **Download ZIP**.
2. Double-click the ZIP in your Downloads folder to unzip it. You'll get a folder named
   something like `wealth-risk-dashboard-main`.
3. In Terminal, move into that folder (`cd` means "change directory", which means "go into this folder"):

   ```bash
   cd ~/Downloads/wealth-risk-dashboard-main
   ```

   Tip: you can also type `cd ` (with a space) and then drag the folder from Finder into the
   Terminal window, and it fills in the path for you.

### Step 4: Install the app's toolboxes

The app uses a few free add-ons ("libraries"): **Streamlit** builds the web page,
**yfinance** downloads prices, **pandas** does the math on tables of data and **Plotly** draws charts.

First create a **virtual environment**. That's a private box for this project's libraries,
so they don't mix with anything else on your Mac:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

You'll now see `(.venv)` at the start of the Terminal line. That means the box is "switched on".

Then install the libraries (this takes a minute or two):

```bash
pip install -r requirements.txt
```

`pip` is Python's app store for libraries, and `requirements.txt` is the shopping list.

### Step 5: Start the app

```bash
streamlit run app.py
```

Your web browser opens the dashboard automatically (if it doesn't, go to
<http://localhost:8501>). Type your portfolio in the left panel and the charts update.

To **stop** the app, click the Terminal window and press **Control + C**.

### Starting it again another day

Open Terminal and run:

```bash
cd ~/Downloads/wealth-risk-dashboard-main
source .venv/bin/activate
streamlit run app.py
```

---

## How the code is organized

| File | What it is |
|---|---|
| `app.py` | The web page: the inputs, numbers and charts you see |
| `portfolio.py` | The math: downloading prices and calculating returns |
| `requirements.txt` | The list of libraries the app needs |
| `.gitignore` | Files that Git should never upload |

Every file has plain-English comments (lines starting with `#`, or text inside `"""`)
explaining what each piece does. Start by reading `portfolio.py`, then `app.py`.

## Words you'll see

- **Ticker:** the short code for an investment. AAPL is Apple, SPY is a fund holding the
  500 biggest US companies, BND is a fund holding US bonds.
- **Return:** how much something went up or down, as a percent.
- **Average yearly return (CAGR):** the steady yearly growth rate that would get you from
  the starting value to the ending value.
- **Buy and hold:** you invest once on day one and never trade. That's what this app assumes.
- **Adjusted prices:** prices that include dividends and stock splits, so returns are fair.

## If something goes wrong

- **`command not found: python3`**: Python isn't installed yet. Redo step 2, then close and reopen Terminal.
- **`command not found: streamlit`**: the virtual environment is off. Run `source .venv/bin/activate` first.
- **"I couldn't find prices for..."**: check the ticker spelling on [finance.yahoo.com](https://finance.yahoo.com).
- **"Your percents add up to..."**: the percents must add up to exactly 100.
