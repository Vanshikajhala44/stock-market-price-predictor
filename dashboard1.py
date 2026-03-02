import streamlit as st
import yfinance as yf
import datetime
import plotly.graph_objects as go
import numpy as np

# App title
st.title("Yahoo Stock Dashboard")
st.sidebar.title("Please provide the following")

# Sidebar inputs
ticker_symbol = st.sidebar.text_input("Enter ticker symbol", "AAPL")

# Default date range
today = datetime.date.today()
start_date = st.sidebar.date_input("Start date", today - datetime.timedelta(days=30))
end_date = st.sidebar.date_input("End date", today)

# Validation
if start_date > end_date:
    st.error("Start date must be before end date")

elif ticker_symbol:

    stock_data = yf.download(ticker_symbol, start=start_date, end=end_date)

    if not stock_data.empty:

        # FIX: remove multi-index columns
        stock_data.columns = stock_data.columns.get_level_values(0)

        # Currency detect karo (INR ya USD)
        try:
            ticker_info = yf.Ticker(ticker_symbol).info
            currency = ticker_info.get('currency', 'USD')
        except:
            currency = 'USD'
        currency_symbol = '₹' if currency == 'INR' else '$'

        st.subheader(f"{ticker_symbol} Stock Overview")

        price_tab, hist_tab, chart_tab = st.tabs(
            ["Price Summary", "Historical Data", "Charts"]
        )

        with price_tab:
            st.write("Latest Price")
            st.dataframe(stock_data.tail(1))

        with hist_tab:
            st.write("Historical Data")
            st.dataframe(stock_data)

        with chart_tab:
            st.write("Stock Price Trend")

            # --- FIX: Clean data for Indian stocks ---
            y_values = stock_data["Close"].astype(float).values.flatten()
            x_numeric = np.arange(len(y_values))

            # NaN values remove karo
            mask = ~np.isnan(y_values)
            x_clean = x_numeric[mask]
            y_clean = y_values[mask]

            # Linear Regression
            coeffs = np.polyfit(x_clean, y_clean, 1)
            regression_line = np.polyval(coeffs, x_numeric)

            slope = coeffs[0]
            trend_direction = "📈 Upward" if slope > 0 else "📉 Downward"

            # Chart
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=stock_data.index,
                y=stock_data["Close"],
                mode="lines",
                name="Close Price",
                line=dict(color="royalblue")
            ))

            fig.add_trace(go.Scatter(
                x=stock_data.index,
                y=regression_line,
                mode="lines",
                name="Linear Regression",
                line=dict(color="tomato", dash="dash", width=2)
            ))

            fig.update_layout(
                title=f"{ticker_symbol} Closing Price with Linear Regression",
                xaxis_title="Date",
                yaxis_title=f"Price ({currency})",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )

            st.plotly_chart(fig)

            # Projected next day price
            projected_price = np.polyval(coeffs, len(x_clean))

            # Regression Summary
            st.markdown("#### 📊 Regression Summary")
            col1, col2, col3 = st.columns(3)
            col1.metric("Slope/day", f"{currency_symbol}{slope:.4f}")
            col2.metric("Trend", trend_direction)
            col3.metric(
                "Projected Next-Day Price",
                f"{currency_symbol}{projected_price:.2f}"
            )

    else:
        st.warning("No data found for selected date range")