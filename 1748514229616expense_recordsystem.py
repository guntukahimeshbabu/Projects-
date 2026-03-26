#EXPENSE RECORDING SYSTEM 
import json
import datetime
import matplotlib.pyplot as plt
from collections import defaultdict

# --- Configuration ---
DATA_FILE = 'expenses.json'
DATE_FORMAT = '%Y-%m-%d'

class ExpenseManager:
    """Manages all expense-related operations."""

    def __init__(self):
        self.expenses = []
        self.categories = set(["Groceries", "Transportation", "Utilities", 
                               "Entertainment", "Dining Out", "Healthcare", 
                               "Education", "Shopping", "Rent", "Miscellaneous"])
        self._load_expenses()

    def _load_expenses(self):
        """Loads expense data from the JSON file."""
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                self.expenses = data.get('expenses', [])
                # Convert categories from list to set for efficient lookup
                loaded_categories = set(data.get('categories', []))
                # Add loaded categories to predefined ones
                self.categories.update(loaded_categories)
            print(f"Loaded {len(self.expenses)} expenses from {DATA_FILE}")
        except FileNotFoundError:
            print(f"No expense data file found at {DATA_FILE}. Starting fresh.")
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {DATA_FILE}. Starting fresh.")
            self.expenses = []
            # Reset categories to default if file is corrupt
            self.categories = set(["Groceries", "Transportation", "Utilities", 
                                   "Entertainment", "Dining Out", "Healthcare", 
                                   "Education", "Shopping", "Rent", "Miscellaneous"])
        except Exception as e:
            print(f"An unexpected error occurred while loading expenses: {e}")
            self.expenses = [] # Ensure expenses list is initialized even on error

    def _save_expenses(self):
        """Saves current expense data to the JSON file."""
        try:
            with open(DATA_FILE, 'w') as f:
                data = {
                    'expenses': self.expenses,
                    'categories': list(self.categories) # Convert set to list for JSON serialization
                }
                json.dump(data, f, indent=4)
            print(f"Saved {len(self.expenses)} expenses to {DATA_FILE}")
        except IOError as e:
            print(f"Error saving expenses to {DATA_FILE}: {e}")
        except Exception as e:
            print(f"An unexpected error occurred while saving expenses: {e}")

    def add_expense(self):
        """Allows user to input and add a new expense."""
        print("\n--- Add New Expense ---")
        try:
            amount_str = input("Enter amount spent (e.g., 50.75): ")
            amount = float(amount_str)
            if amount <= 0:
                print("Amount must be a positive number.")
                return
        except ValueError:
            print("Invalid amount. Please enter a numeric value.")
            return

        description = input("Enter a brief description: ").strip()
        if not description:
            print("Description cannot be empty.")
            return

        print("\n--- Available Categories ---")
        sorted_categories = sorted(list(self.categories))
        for i, cat in enumerate(sorted_categories):
            print(f"{i+1}. {cat}")
        print(f"{len(sorted_categories) + 1}. Add New Category")

        while True:
            category_choice = input(f"Enter category number or '{len(sorted_categories) + 1}' to add new: ").strip()
            try:
                choice_int = int(category_choice)
                if 1 <= choice_int <= len(sorted_categories):
                    category = sorted_categories[choice_int - 1]
                    break
                elif choice_int == len(sorted_categories) + 1:
                    new_category = input("Enter new category name: ").strip()
                    if new_category:
                        self.categories.add(new_category.capitalize()) # Capitalize for consistency
                        category = new_category.capitalize()
                        print(f"Category '{category}' added.")
                        break
                    else:
                        print("New category name cannot be empty.")
                else:
                    print("Invalid category choice. Please try again.")
            except ValueError:
                print("Invalid input. Please enter a number.")
        
        # Get current date or allow user to input a date
        while True:
            date_input = input(f"Enter date (YYYY-MM-DD, default: {datetime.date.today().isoformat()}): ").strip()
            if not date_input:
                date = datetime.date.today().isoformat()
                break
            try:
                datetime.datetime.strptime(date_input, DATE_FORMAT)
                date = date_input
                break
            except ValueError:
                print("Invalid date format. Please use YYYY-MM-DD.")


        expense = {
            'amount': amount,
            'description': description,
            'category': category,
            'date': date
        }
        self.expenses.append(expense)
        print("Expense added successfully!")
        self._save_expenses() # Save after each addition

    def view_expenses(self):
        """Displays all recorded expenses."""
        print("\n--- All Expenses ---")
        if not self.expenses:
            print("No expenses recorded yet.")
            return

        # Sort expenses by date for better readability
        sorted_expenses = sorted(self.expenses, key=lambda x: x['date'], reverse=True)

        print(f"{'Date':<12} {'Amount':<10} {'Category':<15} {'Description':<35}")
        print("-" * 80)
        for expense in sorted_expenses:
            print(f"{expense['date']:<12} {expense['amount']:<10.2f} {expense['category']:<15} {expense['description']:<35}")

    def view_summary(self):
        """Provides a summary of spending by category and total, with optional period filtering."""
        print("\n--- Spending Summary ---")
        if not self.expenses:
            print("No expenses recorded yet.")
            return

        # Period filtering
        while True:
            period_choice = input("View summary for (D)aily, (W)eekly, (M)onthly, (A)ll time? (D/W/M/A): ").strip().upper()
            if period_choice in ['D', 'W', 'M', 'A']:
                break
            else:
                print("Invalid choice. Please enter D, W, M, or A.")

        filtered_expenses = []
        today = datetime.date.today()

        for expense in self.expenses:
            expense_date = datetime.datetime.strptime(expense['date'], DATE_FORMAT).date()
            if period_choice == 'D':
                if expense_date == today:
                    filtered_expenses.append(expense)
            elif period_choice == 'W':
                # Assuming week starts on Monday (0)
                start_of_week = today - datetime.timedelta(days=today.weekday())
                if start_of_week <= expense_date <= today:
                    filtered_expenses.append(expense)
            elif period_choice == 'M':
                if expense_date.year == today.year and expense_date.month == today.month:
                    filtered_expenses.append(expense)
            elif period_choice == 'A':
                filtered_expenses.append(expense)
        
        if not filtered_expenses:
            print(f"No expenses found for the selected period ({period_choice_map.get(period_choice)}).")
            return

        category_summary = defaultdict(float)
        total_overall = 0.0

        for expense in filtered_expenses:
            category_summary[expense['category']] += expense['amount']
            total_overall += expense['amount']

        print(f"\nSummary for {period_choice_map.get(period_choice)}:")
        for category, total_amount in sorted(category_summary.items()):
            print(f"{category:<20}: ${total_amount:.2f}")

        print("-" * 30)
        print(f"{'Total Overall Spending':<20}: ${total_overall:.2f}")
        
        # Offer visualization
        if total_overall > 0: # Only visualize if there's spending
            while True:
                visualize_choice = input("Do you want to visualize this summary? (y/n): ").strip().lower()
                if visualize_choice == 'y':
                    self.visualize_expenses(category_summary)
                    break
                elif visualize_choice == 'n':
                    break
                else:
                    print("Invalid choice. Please enter 'y' or 'n'.")


    def visualize_expenses(self, category_data):
        """Generates a bar chart of expenses by category."""
        if not category_data:
            print("No data to visualize.")
            return

        categories = list(category_data.keys())
        amounts = list(category_data.values())

        plt.figure(figsize=(10, 6))
        plt.bar(categories, amounts, color='skyblue')
        plt.xlabel("Categories")
        plt.ylabel("Amount Spent ($)")
        plt.title("Expense Breakdown by Category")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.show()

# Map for period choices for display
period_choice_map = {
    'D': 'Daily',
    'W': 'Weekly',
    'M': 'Monthly',
    'A': 'All Time'
}

def main():
    """Main function to run the expense recording system."""
    manager = ExpenseManager()

    while True:
        print("\n--- Expense Recording System Menu ---")
        print("1. Add a new expense")
        print("2. View all expenses")
        print("3. View spending summary")
        print("4. Exit")

        choice = input("Enter your choice (1-4): ")

        if choice == '1':
            manager.add_expense()
        elif choice == '2':
            manager.view_expenses()
        elif choice == '3':
            manager.view_summary()
        elif choice == '4':
            print("Exiting Expense Recording System. Goodbye!")
            manager._save_expenses() # Ensure data is saved on exit
            break
        else:
            print("Invalid choice. Please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()








# Expense Recording System Read me file and explanation 

'''This is a simple command-line expense recording system built with Python. It allows users to input their daily expenses, categorize them, view summaries of their spending, and even visualize their expenses. The data is persisted across sessions using a JSON file.

## Features

* **Add Expenses:** Record expense amount, description, category, and date.
* **Dynamic Categories:** Choose from predefined categories or add new ones on the fly.
* **View All Expenses:** See a list of all recorded expenses, sorted by date.
* **Spending Summary:** Get a breakdown of expenses by category for daily, weekly, monthly, or all-time periods.
* **Data Visualization (Bar Chart):** Visualize spending by category using Matplotlib.
* **Persistent Data:** All expense data and custom categories are saved to `expenses.json` and loaded automatically on startup.
* **Robust Error Handling:** Handles various invalid user inputs and file operations gracefully.
* **User-Friendly CLI:** Intuitive command-line interface with clear menus and prompts.

## Installation

1.  **Clone the repository (or download the files):**
    ```bash
    git clone <repository_url_if_applicable> # Replace with your repository URL if hosted
    cd expense_tracker # Navigate into the project directory
    ```
    If you just have the files, place `expense_tracker.py` and `README.md` in a single folder.

2.  **Install dependencies:**
    This project requires `matplotlib` for data visualization.
    ```bash
    pip install matplotlib
    ```

## How to Use

1.  **Run the program:**
    Open your terminal or command prompt, navigate to the directory where `expense_tracker.py` is located, and run:
    ```bash
    python expense_tracker.py
    ```

2.  **Main Menu:**
    The program will present a main menu:
    ```
    --- Expense Recording System Menu ---
    1. Add a new expense
    2. View all expenses
    3. View spending summary
    4. Exit
    Enter your choice (1-4):
    ```

3.  **Adding an Expense (Option 1):**
    * Enter the `amount` spent (e.g., `25.50`). The system will validate if it's a positive number.
    * Enter a `brief description` (e.g., `Coffee with friends`).
    * Choose an `expense category` from the listed options by number, or enter the number for "Add New Category" to create a new one. New categories are automatically saved.
    * Enter the `date` in `YYYY-MM-DD` format (e.g., `2023-10-27`). Press Enter for the current date.

4.  **Viewing All Expenses (Option 2):**
    * Displays a table of all recorded expenses, sorted by date (newest first).

5.  **Viewing Spending Summary (Option 3):**
    * You will be asked to choose a period: `(D)aily`, `(W)eekly`, `(M)onthly`, or `(A)ll time`.
    * The system will then display a breakdown of total spending per category for the chosen period.
    * After the summary, you'll be prompted if you want to visualize the data. Entering `y` will open a bar chart showing spending by category.

6.  **Exiting the Program (Option 4):**
    * The program will save all current expense data and custom categories to `expenses.json` before exiting.








