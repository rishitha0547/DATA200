# Summary: This module contains the user interface and logic for a console-based version of the stock manager program.

from datetime import datetime
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData
from os import path
import stock_data


# Main Menu
def main_menu(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Stock Analyzer ---")
        print("1 - Manage Stocks (Add, Update, Delete, List)")
        print("2 - Add Daily Stock Data (Date, Price, Volume)")
        print("3 - Show Report")
        print("4 - Show Chart")
        print("5 - Manage Data (Save, Load, Retrieve)")
        print("0 - Exit Program")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "5", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Stock Analyzer ---")
            print("1 - Manage Stocks (Add, Update, Delete, List)")
            print("2 - Add Daily Stock Data (Date, Price, Volume)")
            print("3 - Show Report")
            print("4 - Show Chart")
            print("5 - Manage Data (Save, Load, Retrieve)")
            print("0 - Exit Program")
            option = input("Enter Menu Option: ")
        if option == "1":
            manage_stocks(stock_list)
        elif option == "2":
            add_stock_data(stock_list)
        elif option == "3":
            display_report(stock_list)
        elif option == "4":
            display_chart(stock_list)
        elif option == "5":
            manage_data(stock_list)
        else:
            clear_screen()
            print("Goodbye")


# Manage Stocks
def manage_stocks(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Stocks ---")
        print("1 - Add Stock")
        print("2 - Update Shares")
        print("3 - Delete Stock")
        print("4 - List Stocks")
        print("0 - Exit Manage Stocks")
        option = input("Enter Menu Option: ")
        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("1 - Add Stock")
            print("2 - Update Shares")
            print("3 - Delete Stock")
            print("4 - List Stocks")
            print("0 - Exit Manage Stocks")
            option = input("Enter Menu Option: ")
        if option == "1":
            add_stock(stock_list)
        elif option == "2":
            update_shares(stock_list)
        elif option == "3":
            delete_stock(stock_list)
        elif option == "4":
            list_stocks(stock_list)
        else:
            print("Returning to Main Menu")


# Add new stock to track
def add_stock(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Add Stock ---")
        symbol = input("Enter Ticker Symbol: ").upper()
        name = input("Enter Company Name: ")
        shares = float(input("Enter Number of Shares: "))

        new_stock = Stock(symbol, name, shares)
        stock_list.append(new_stock)

        # Match PDF text: "Stock Added – Enter to Add Another Stock or 0 to Stop"
        option = input("Stock Added - Enter to Add Another Stock or 0 to Stop: ")
        if option.strip() == "":
            option = "1"  # just loop again


# Buy or Sell Shares Menu
def update_shares(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Update Shares ---")
        print("1 - Buy Shares")
        print("2 - Sell Shares")
        print("0 - Exit Update Shares")
        option = input("Enter Menu Option: ")

        while option not in ["1", "2", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Update Shares ---")
            print("1 - Buy Shares")
            print("2 - Sell Shares")
            print("0 - Exit Update Shares")
            option = input("Enter Menu Option: ")

        if option == "1":
            buy_stock(stock_list)
        elif option == "2":
            sell_stock(stock_list)
        else:
            print("Returning to Manage Stocks")
            input("Press Enter to Continue ***")
            return


# Buy Stocks (add to shares)
def buy_stock(stock_list):
    clear_screen()
    print("Buy Shares ---")

    if not stock_list:
        print("Stock List: []")
        print("No stocks available.")
        input("Press Enter to Continue ***")
        return

    print("Stock List: [", end="")
    for stock in stock_list:
        print(f"{stock.symbol} ", end="")
    print("]")

    symbol = input("Which stock do you want to buy?: ").upper()
    qty = float(input("How many shares do you want to buy?: "))

    for stock in stock_list:
        if stock.symbol == symbol:
            stock.buy(qty)
            print(f"\nYou now have {stock.shares} shares of {symbol}.")
            input("Press Enter to Continue ***")
            return

    print("\nStock not found.")
    input("Press Enter to Continue ***")


# Sell Stocks (subtract from shares)
def sell_stock(stock_list):
    clear_screen()
    print("Sell Shares ---")

    if not stock_list:
        print("Stock List: []")
        print("No stocks available.")
        input("Press Enter to Continue ***")
        return

    print("Stock List: [", end="")
    for stock in stock_list:
        print(f"{stock.symbol} ", end="")
    print("]")

    symbol = input("Which stock do you want to sell?: ").upper()
    qty = float(input("How many shares do you want to sell?: "))

    for stock in stock_list:
        if stock.symbol == symbol:
            stock.sell(qty)
            print(f"\nYou now have {stock.shares} shares of {symbol}.")
            input("Press Enter to Continue ***")
            return

    print("\nStock not found.")
    input("Press Enter to Continue ***")


# Remove stock and all daily data
def delete_stock(stock_list):
    clear_screen()
    print("Delete Stock ---")

    if not stock_list:
        print("Stock List: []")
        print("No stocks to delete.")
        input("Press Enter to Continue ***")
        return

    print("Stock List: [", end="")
    for stock in stock_list:
        print(f"{stock.symbol} ", end="")
    print("]")

    # strip spaces and uppercase to be safe
    symbol = input("Which stock do you want to delete?: ").strip().upper()

    for s in stock_list:
        if s.symbol.strip().upper() == symbol:
            stock_list.remove(s)
            print(f"\nStock {symbol} deleted.")
            input("Press Enter to Continue ***")
            return

    print("\nStock not found.")
    input("Press Enter to Continue ***")


# List stocks being tracked
def list_stocks(stock_list):
    clear_screen()
    print("Stock List ----")
    print("SYMBOL    NAME                 SHARES")
    print("======================================")

    if not stock_list:
        print("(no stocks)")
    else:
        for stock in stock_list:
            print(f"{stock.symbol:<8} {stock.name:<20} {stock.shares:.1f}")

    print()
    input("Press Enter to Continue ***")


# Add Daily Stock Data (Date, Price, Volume)
def add_stock_data(stock_list):
    clear_screen()
    print("Add Daily Stock Data ----")

    if not stock_list:
        print("Stock List: []")
        print("No stocks available. Add a stock first.")
        input("Press Enter to Continue ***")
        return

    print("Stock List: [", end="")
    for stock in stock_list:
        print(f"{stock.symbol} ", end="")
    print("]")

    symbol = input("Which stock do you want to use?: ").upper()

    # find the stock
    target_stock = None    # type: Stock | None
    for stock in stock_list:
        if stock.symbol == symbol:
            target_stock = stock
            break

    if target_stock is None:
        print("\nStock not found.")
        input("Press Enter to Continue ***")
        return

    print(f"Ready to add data for:  {symbol}")
    print("Enter Data Separated by Commas - Do Not use Spaces")
    print("Enter a Blank Line to Quit")
    print("Example: 8/28/20,47.85,10550")

    while True:
        line = input("Enter Date,Price,Volume: ")
        if line.strip() == "":
            break

        parts = line.split(",")
        if len(parts) != 3:
            print("Invalid format. Use Date,Price,Volume")
            continue

        date_str, price_str, vol_str = parts

        # safer parsing
        try:
            date = datetime.strptime(date_str.strip(), "%m/%d/%y")
            price = float(price_str)
            volume = float(vol_str)
        except ValueError:
            print("Invalid data. Please use m/d/yy,price,volume (example: 12/5/25,482.52,22587400)")
            continue

        daily = DailyData(date, price, volume)
        target_stock.add_data(daily)

    print("\nDaily data entry complete.")
    input("Press Enter to Continue ***")


# Display Report for All Stocks
def display_report(stock_list):
    clear_screen()
    print("Stock Report ---")

    if not stock_list:
        print("No stocks to report.")
        print("\n--- Report Complete ---")
        input("Press Enter to Continue")
        return

    for stock in stock_list:
        print(f"\nReport for:  {stock.symbol} {stock.name}")
        print(f"Shares:  {stock.shares:.1f}")

        if not stock.DataList:
            print("*** No daily history.")
        else:
            prices = [d.close for d in stock.DataList]
            volumes = [d.volume for d in stock.DataList]

            print(f"Number of daily records: {len(stock.DataList)}")
            print(f"Minimum close price: ${min(prices):0,.2f}")
            print(f"Maximum close price: ${max(prices):0,.2f}")
            print(f"Average close price: ${sum(prices)/len(prices):0,.2f}")
            print(f"Total volume: {sum(volumes):,}")

    print("\n--- Report Complete ---")
    input("Press Enter to Continue")


# Display Chart
def display_chart(stock_list):
    clear_screen()
    print("Show Chart ---")

    if not stock_list:
        print("No stocks available.")
        input("Press Enter to Continue ***")
        return

    print("Stock List: [", end="")
    for stock in stock_list:
        print(f"{stock.symbol} ", end="")
    print("]")

    symbol = input("Which stock do you want to chart?: ").upper()

    # make sure daily data are sorted by date
    sortDailyData(stock_list)

    display_stock_chart(stock_list, symbol)
    input("Press Enter to Continue ***")


# Manage Data Menu
def manage_data(stock_list):
    option = ""
    while option != "0":
        clear_screen()
        print("Manage Data ---")
        print("1 - Save Data to Database")
        print("2 - Load Data from Database")
        print("3 - Retrieve Data From Web (Yahoo! Finance)")
        print("4 - Import Data From CSV File")
        print("0 - Exit Manage Data")
        option = input("Enter Menu Option: ")

        while option not in ["1", "2", "3", "4", "0"]:
            clear_screen()
            print("*** Invalid Option - Try again ***")
            print("Manage Data ---")
            print("1 - Save Data to Database")
            print("2 - Load Data from Database")
            print("3 - Retrieve Data From Web (Yahoo! Finance)")
            print("4 - Import Data From CSV File")
            print("0 - Exit Manage Data")
            option = input("Enter Menu Option: ")

        if option == "1":
            stock_data.save_stock_data(stock_list)
            input("\nData saved. Press Enter to continue.")
        elif option == "2":
            stock_data.load_stock_data(stock_list)
            input("\nData loaded. Press Enter to continue.")
        elif option == "3":
            retrieve_from_web(stock_list)
            input("\nPress Enter to continue...")
        elif option == "4":
            import_csv(stock_list)
            input("\nPress Enter to continue...")
        else:
            print("Returning to Main Menu...")


def retrieve_from_web(stock_list):
    print("\nRetrieve Stock History From Web")
    print("--------------------------------")

    date_from = input("Enter Starting Date (m/d/yy): ")
    date_to = input("Enter Ending Date   (m/d/yy): ")

    try:
        count = stock_data.retrieve_stock_web(date_from, date_to, stock_list)
        print(f"\n{count} records retrieved from Yahoo! Finance.\n")
    except RuntimeWarning:
        print("\nERROR: Cannot get data from web. Check your ChromeDriver path.\n")
    except Exception as e:
        print(f"\nERROR: Could not retrieve data from web: {e}\n")


# Import stock price and volume history from Yahoo! Finance using CSV Import
def import_csv(stock_list):
    clear_screen()
    print("Import Stock History From CSV ---")
    print("---------------------------------")

    if not stock_list:
        print("No stocks in list. Add stocks first.")
        return

    print("Stocks being tracked: ", end="")
    print(", ".join([stock.symbol for stock in stock_list]))

    symbol = input("Enter stock symbol to import for: ").strip().upper()
    filename = input("Enter CSV filename (with path): ").strip()

    if not path.exists(filename):
        print(f"\nERROR: File '{filename}' not found.\n")
        return

    target_stock = None
    for stock in stock_list:
        if stock.symbol.upper() == symbol:
            target_stock = stock
            break

    if target_stock is None:
        print(f"\nERROR: Stock '{symbol}' not found in current list.\n")
        return

    before = len(target_stock.DataList)
    stock_data.import_stock_web_csv(stock_list, symbol, filename)
    after = len(target_stock.DataList)

    print(f"\nImported {after - before} records from '{filename}' for {symbol}.\n")


# Begin program
def main():
    # check for database, create if not exists
    if not path.exists("stocks.db"):
        stock_data.create_database()
    stock_list = []
    main_menu(stock_list)


if __name__ == "__main__":
    main()
