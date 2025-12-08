#Helper Functions

import matplotlib.pyplot as plt

from os import system, name

# Function to Clear the Screen
def clear_screen():
    if name == "nt": # User is running Windows
        _ = system('cls')
    else: # User is running Linux or Mac
        _ = system('clear')

# Function to sort the stock list (alphabetical)
def sortStocks(stock_list):
    """Sort the stock list by ticker symbol (alphabetical)."""
    stock_list.sort(key=lambda s: s.symbol.upper())


# Function to sort the daily stock data (oldest to newest) for all stocks
def sortDailyData(stock_list):
    """Sort the DailyData list for each stock by date (oldest to newest)."""
    for stock in stock_list:
        stock.DataList.sort(key=lambda d: d.date)


# Function to create stock chart
def display_stock_chart(stock_list, symbol):
    """Display a line chart of closing price vs date for the given symbol."""
    # Find the stock in the list
    target_stock = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol.upper():
            target_stock = stock
            break

    if target_stock is None:
        print(f"Stock {symbol} not found in list.")
        return

    if not target_stock.DataList:
        print(f"No daily history for {symbol} to chart.")
        return

    # Make sure daily data are sorted by date
    target_stock.DataList.sort(key=lambda d: d.date)

    dates = [d.date for d in target_stock.DataList]
    prices = [d.close for d in target_stock.DataList]

    plt.figure()
    plt.plot(dates, prices)
    plt.xlabel("Date")
    plt.ylabel("Price")
    plt.title(target_stock.name)
    plt.gcf().autofmt_xdate()   # rotate date labels
    plt.tight_layout()
    plt.show()
