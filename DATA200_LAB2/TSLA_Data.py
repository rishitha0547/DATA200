import yfinance as yf

# Download Tesla (TSLA) historical data
data = yf.download("TSLA", start="2025-09-01", end="2025-09-30")

# Save to CSV
data.to_csv("TSLA.csv")

