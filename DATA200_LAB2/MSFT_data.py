import yfinance as yf

# Download MSFT history
data = yf.download("MSFT", start="2025-09-01", end="2025-09-30")

# Save to CSV
data.to_csv("MSFT.csv")

print("MSFT.csv downloaded successfully!")
