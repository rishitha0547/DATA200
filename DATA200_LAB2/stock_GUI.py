# Summary: This module contains the user interface and logic for a graphical user interface version of the stock manager program.

from datetime import datetime
from os import path
from tkinter import *
from tkinter import ttk
from tkinter import messagebox, simpledialog, filedialog
import csv
import stock_data
from stock_class import Stock, DailyData
from utilities import clear_screen, display_stock_chart, sortStocks, sortDailyData

class StockApp:
    def __init__(self):
        self.stock_list = []
        #check for database, create if not exists
        if path.exists("stocks.db") == False:
            stock_data.create_database()

 # This section creates the user interface

        # Create Window
        self.root = Tk()
        self.root.title("Stock Manager") #Replace with a suitable name for your program


        # Add Menubar
        self.menubar = Menu(self.root)

        # File menu
        filemenu = Menu(self.menubar, tearoff=0)
        filemenu.add_command(label="Load Data", command=self.load)
        filemenu.add_command(label="Save Data", command=self.save)
        filemenu.add_separator()
        filemenu.add_command(label="Exit", command=self.root.destroy)
        self.menubar.add_cascade(label="File", menu=filemenu)

        # Stocks menu
        stockmenu = Menu(self.menubar, tearoff=0)
        stockmenu.add_command(label="Add Stock", command=self.add_stock)
        stockmenu.add_command(label="Buy Shares", command=self.buy_shares)
        stockmenu.add_command(label="Sell Shares", command=self.sell_shares)
        stockmenu.add_command(label="Delete Stock", command=self.delete_stock)
        self.menubar.add_cascade(label="Stocks", menu=stockmenu)

        # Web menu
        webmenu = Menu(self.menubar, tearoff=0)
        webmenu.add_command(label="Scrape Data from Yahoo! Finance...", command=self.scrape_web_data)
        webmenu.add_command(label="Import CSV From Yahoo! Finance...", command=self.importCSV_web_data)
        self.menubar.add_cascade(label="Web", menu=webmenu)

        # Chart menu
        chartmenu = Menu(self.menubar, tearoff=0)
        chartmenu.add_command(label="Show Price Chart", command=self.display_chart)
        self.menubar.add_cascade(label="Chart", menu=chartmenu)

        # Attach menu bar to window
        self.root.config(menu=self.menubar)

        # --- Main layout frames ---
        mainFrame = ttk.Frame(self.root, padding=10)
        mainFrame.pack(fill=BOTH, expand=True)

        leftFrame = ttk.Frame(mainFrame)
        leftFrame.pack(side=LEFT, fill=Y, padx=(0,10))

        rightFrame = ttk.Frame(mainFrame)
        rightFrame.pack(side=RIGHT, fill=BOTH, expand=True)

        # Heading label on right
        self.headingLabel = ttk.Label(rightFrame, text="No stock selected", font=("Helvetica", 14, "bold"))
        self.headingLabel.pack(pady=(0,10))

        # Stock list on left
        ttk.Label(leftFrame, text="Stock List").pack()
        self.stockList = Listbox(leftFrame, height=15)
        self.stockList.pack(fill=Y, expand=True)
        self.stockList.bind('<<ListboxSelect>>', self.update_data)

        # --- Tabs on right ---
        self.tabs = ttk.Notebook(rightFrame)
        self.tabs.pack(fill=BOTH, expand=True)

        self.mainTab = ttk.Frame(self.tabs)
        self.historyTab = ttk.Frame(self.tabs)
        self.reportTab = ttk.Frame(self.tabs)

        self.tabs.add(self.mainTab, text="Main")
        self.tabs.add(self.historyTab, text="History")
        self.tabs.add(self.reportTab, text="Report")

        # --- Main tab contents (Add / Update) ---

        # Add Stock section
        addFrame = ttk.LabelFrame(self.mainTab, text="Add Stock", padding=10)
        addFrame.pack(fill=X, padx=5, pady=5)

        ttk.Label(addFrame, text="Symbol:").grid(row=0, column=0, sticky=E)
        self.addSymbolEntry = ttk.Entry(addFrame, width=10)
        self.addSymbolEntry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Label(addFrame, text="Name:").grid(row=1, column=0, sticky=E)
        self.addNameEntry = ttk.Entry(addFrame, width=20)
        self.addNameEntry.grid(row=1, column=1, padx=5, pady=2)

        ttk.Label(addFrame, text="Shares:").grid(row=2, column=0, sticky=E)
        self.addSharesEntry = ttk.Entry(addFrame, width=10)
        self.addSharesEntry.grid(row=2, column=1, padx=5, pady=2)

        ttk.Button(addFrame, text="Add Stock", command=self.add_stock).grid(row=3, column=0, columnspan=2, pady=5)

        # Update Shares section
        updateFrame = ttk.LabelFrame(self.mainTab, text="Update Shares", padding=10)
        updateFrame.pack(fill=X, padx=5, pady=5)

        ttk.Label(updateFrame, text="Shares:").grid(row=0, column=0, sticky=E)
        self.updateSharesEntry = ttk.Entry(updateFrame, width=10)
        self.updateSharesEntry.grid(row=0, column=1, padx=5, pady=2)

        ttk.Button(updateFrame, text="Buy", command=self.buy_shares).grid(row=1, column=0, pady=5)
        ttk.Button(updateFrame, text="Sell", command=self.sell_shares).grid(row=1, column=1, pady=5)

        # --- History tab ---
        self.dailyDataList = Text(self.historyTab, width=60, height=20)
        self.dailyDataList.pack(fill=BOTH, expand=True, padx=5, pady=5)

        # --- Report tab ---
        self.stockReport = Text(self.reportTab, width=60, height=20)
        self.stockReport.pack(fill=BOTH, expand=True, padx=5, pady=5)


        ## Call MainLoop
        self.root.mainloop()

# This section provides the functionality
       
    # Load stocks and history from database.
    def load(self):
        self.stockList.delete(0,END)
        stock_data.load_stock_data(self.stock_list)
        sortStocks(self.stock_list)
        for stock in self.stock_list:
            self.stockList.insert(END,stock.symbol)
        messagebox.showinfo("Load Data","Data Loaded")

    # Save stocks and history to database.
    def save(self):
        stock_data.save_stock_data(self.stock_list)
        messagebox.showinfo("Save Data","Data Saved")

    # Refresh history and report tabs
    def update_data(self, evt):
        self.display_stock_data()

    # Display stock price and volume history.
    def display_stock_data(self):
        # If nothing is selected in the listbox, just exit quietly
        if not self.stockList.curselection():
            return

        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                # Heading label at top
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"

                # ----- HISTORY TAB -----
                self.dailyDataList.delete("1.0", END)
                self.stockReport.delete("1.0", END)

                self.dailyDataList.insert(END, "- Date -   - Price -   - Volume -\n")
                self.dailyDataList.insert(END, "=================================\n")

                for daily_data in stock.DataList:
                    row = (
                        daily_data.date.strftime("%m/%d/%y")
                        + "   "
                        + '${:0,.2f}'.format(daily_data.close)
                        + "   "
                        + str(daily_data.volume)
                        + "\n"
                    )
                    self.dailyDataList.insert(END, row)

                # ----- REPORT TAB -----
                self.stockReport.insert(END, "Stock Report ---\n")
                self.stockReport.insert(END, f"Report for:  {stock.symbol} {stock.name}\n")
                self.stockReport.insert(END, f"Shares:  {stock.shares:.1f}\n")

                if not stock.DataList:
                    self.stockReport.insert(END, "*** No daily history.\n")
                else:
                    # Build some basic stats from the daily data
                    prices = [d.close for d in stock.DataList]
                    volumes = [d.volume for d in stock.DataList]

                    self.stockReport.insert(END, f"Number of daily records: {len(stock.DataList)}\n")
                    self.stockReport.insert(END, f"Minimum close price: ${min(prices):0,.2f}\n")
                    self.stockReport.insert(END, f"Maximum close price: ${max(prices):0,.2f}\n")
                    self.stockReport.insert(END, f"Average close price: ${sum(prices)/len(prices):0,.2f}\n")
                    self.stockReport.insert(END, f"Total volume: {sum(volumes):,}\n")


    
    # Add new stock to track.
    def add_stock(self):
        new_stock = Stock(self.addSymbolEntry.get(),self.addNameEntry.get(),float(str(self.addSharesEntry.get())))
        self.stock_list.append(new_stock)
        self.stockList.insert(END,self.addSymbolEntry.get())
        self.addSymbolEntry.delete(0,END)
        self.addNameEntry.delete(0,END)
        self.addSharesEntry.delete(0,END)

    # Buy shares of stock.
    def buy_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.buy(float(self.updateSharesEntry.get()))
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Buy Shares","Shares Purchased")
        self.updateSharesEntry.delete(0,END)

    # Sell shares of stock.
    def sell_shares(self):
        symbol = self.stockList.get(self.stockList.curselection())
        for stock in self.stock_list:
            if stock.symbol == symbol:
                stock.sell(float(self.updateSharesEntry.get()))
                self.headingLabel['text'] = stock.name + " - " + str(stock.shares) + " Shares"
        messagebox.showinfo("Sell Shares","Shares Sold")
        self.updateSharesEntry.delete(0,END)

    def delete_stock(self):
        # Make sure something is selected
        if not self.stockList.curselection():
            messagebox.showwarning("Delete Stock", "Please select a stock to delete.")
            return

        index = self.stockList.curselection()[0]
        symbol = self.stockList.get(index)

        # Confirm with the user
        answer = messagebox.askyesno(
            "Delete Stock",
            f"Delete {symbol} and all of its history?"
        )
        if not answer:
            return

        # Remove from in-memory list
        for stock in self.stock_list:
            if stock.symbol == symbol:
                self.stock_list.remove(stock)
                break

        # Remove from listbox
        self.stockList.delete(index)

        # Clear right side (heading, history, report)
        self.headingLabel['text'] = "No stock selected"
        self.dailyDataList.delete("1.0", END)
        self.stockReport.delete("1.0", END)

        messagebox.showinfo("Delete Stock", f"{symbol} deleted.")


    # Get data from web scraping.
    def scrape_web_data(self):
        dateFrom = simpledialog.askstring("Starting Date","Enter Starting Date (m/d/yy)")
        dateTo = simpledialog.askstring("Ending Date","Enter Ending Date (m/d/yy)")
        try:
            count = stock_data.retrieve_stock_web(dateFrom, dateTo, self.stock_list)
        except:
            messagebox.showerror("Cannot Get Data from Web","Check Path for Chrome Driver")
            return
        self.display_stock_data()
        messagebox.showinfo("Get Data From Web", f"{count} records retrieved")

    # Import CSV stock history file.
    def importCSV_web_data(self):
        symbol = self.stockList.get(self.stockList.curselection())
        filename = filedialog.askopenfilename(title="Select " + symbol + " File to Import",filetypes=[('Yahoo Finance! CSV','*.csv')])
        if filename != "":
            stock_data.import_stock_web_csv(self.stock_list,symbol,filename)
            self.display_stock_data()
            messagebox.showinfo("Import Complete",symbol + "Import Complete")   
    
    # Display stock price chart.
    def display_chart(self):
        symbol = self.stockList.get(self.stockList.curselection())
        display_stock_chart(self.stock_list,symbol)


def main():
        app = StockApp()
        

if __name__ == "__main__":
    # execute only if run as a script
    main()