# Summary:
# This module is a launcher that allows running either the Console
# or the GUI version of the Stock Manager program.

import stock_console
import stock_GUI

def main():
    # Uncomment ONE of the following depending on which version you want to run:

    # --- Run Console Version ---
    # stock_console.main()

    # --- Run GUI Version ---
    stock_GUI.main()

if __name__ == "__main__":
    main()
