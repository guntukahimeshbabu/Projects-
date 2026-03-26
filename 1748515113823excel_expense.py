#EXCEL BASED EXPENSE EXPORTER

import datetime
import json
import openpyxl
import matplotlib.pyplot as plt
from collections import defaultdict
import os

# --- Global Data and File Paths ---
EXPENSES_FILE = "expenses.json"
BUDGETS_FILE = "budgets.json"
expenses = [] # This will store a list of expense dictionaries
budgets = {}  # This will store a dictionary of category: budget_amount
CATEGORIES = ["Groceries", "Transportation", "Entertainment", "Shopping",
              "Utilities", "Rent", "Dining Out", "Healthcare", "Education", "Others"]

# --- Helper Functions for Input Validation ---

def get_valid_amount(prompt):
    """Prompts the user for a monetary amount and validates it as a positive float."""
    while True:
        try:
            amount_str = input(prompt).strip()
            # If user just presses Enter, return None to indicate no change for edits
            if not amount_str:
                return None
            amount = float(amount_str)
            if amount <= 0:
                print("Amount must be a positive number. Please try again.")
            else:
                return amount
        except ValueError:
            print("Invalid amount. Please enter a numerical value (e.g., 50.75).")

def get_valid_date(prompt):
    """Prompts the user for a date and validates it in YYYY-MM-DD format."""
    while True:
        date_str = input(prompt).strip()
        if not date_str: # Allow empty input for editing
            return None
        try:
            # Attempt to parse the date string
            date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d").date()
            return str(date_obj)  # Store as string for JSON serialization
        except ValueError:
            print("Invalid date format. Please use YYYY-MM-DD (e.g., 2023-10-27).")

def get_valid_category(prompt):
    """Prompts the user to choose a category from predefined options."""
    while True:
        print("\nAvailable Categories:")
        for i, category in enumerate(CATEGORIES):
            print(f"{i + 1}. {category}")
        choice = input(prompt).strip()
        if not choice: # Allow empty input for editing
            return None
        try:
            choice_idx = int(choice) - 1
            if 0 <= choice_idx < len(CATEGORIES):
                return CATEGORIES[choice_idx]
            else:
                print("Invalid category number. Please choose from the list.")
        except ValueError:
            print("Invalid input. Please enter the number corresponding to the category.")

def get_expense_index(prompt):
    """Prompts the user for an expense index and validates it."""
    while True:
        try:
            index_str = input(prompt).strip()
            index = int(index_str)
            if 0 < index <= len(expenses):
                return index - 1  # Convert to 0-based index
            else:
                print("Invalid expense number. Please enter a valid number from the list.")
        except ValueError:
            print("Invalid input. Please enter a number.")

# --- Core Expense Management Functions ---

def add_expense():
    """Allows the user to add a new expense."""
    print("\n--- Add New Expense ---")
    amount = get_valid_amount("Enter amount spent: ")
    if amount is None: # User cancelled input
        print("Expense creation cancelled.")
        return
    description = input("Enter description: ").strip()
    if not description:
        print("Description cannot be empty. Expense creation cancelled.")
        return
    date = get_valid_date("Enter date (YYYY-MM-DD, e.g., 2023-10-27): ")
    if date is None: # User cancelled input
        print("Expense creation cancelled.")
        return
    category = get_valid_category("Select a category: ")
    if category is None: # User cancelled input
        print("Expense creation cancelled.")
        return

    expense = {
        "Date": date,
        "Description": description,
        "Amount": amount,
        "Category": category
    }
    expenses.append(expense)
    print("Expense added successfully!")
    check_budget_notification(category, amount)

def view_expenses():
    """Displays all recorded expenses."""
    if not expenses:
        print("\nNo expenses recorded yet.")
        return

    print("\n--- All Expenses ---")
    # Format header
    print(f"{'No.':<4} | {'Date':<10} | {'Amount':<10} | {'Category':<15} | {'Description':<30}")
    print("-" * 75)
    # Print each expense
    for i, expense in enumerate(expenses):
        print(f"{i + 1:<4} | {expense['Date']:<10} | {expense['Amount']:<10.2f} | {expense['Category']:<15} | {expense['Description']:<30}")
    print("-" * 75)

def edit_expense():
    """Allows the user to edit an existing expense."""
    view_expenses()
    if not expenses:
        return

    print("\n--- Edit Expense ---")
    index = get_expense_index("Enter the number of the expense to edit: ")

    expense = expenses[index]
    print(f"\nEditing Expense No. {index + 1}:")
    print(f"Current Date: {expense['Date']}")
    new_date = get_valid_date("Enter new date (YYYY-MM-DD, press Enter to keep current): ")
    if new_date is not None:
        expense['Date'] = new_date

    print(f"Current Description: {expense['Description']}")
    new_description = input("Enter new description (press Enter to keep current): ").strip()
    if new_description: # Only update if not empty
        expense['Description'] = new_description

    print(f"Current Amount: {expense['Amount']:.2f}")
    new_amount = get_valid_amount("Enter new amount (press Enter to keep current): ")
    if new_amount is not None:
        expense['Amount'] = new_amount

    print(f"Current Category: {expense['Category']}")
    new_category = get_valid_category("Select new category (press Enter to keep current): ")
    if new_category is not None:
        expense['Category'] = new_category

    print("Expense updated successfully!")

def delete_expense():
    """Allows the user to delete an existing expense."""
    view_expenses()
    if not expenses:
        return

    print("\n--- Delete Expense ---")
    index = get_expense_index("Enter the number of the expense to delete: ")

    confirm = input(f"Are you sure you want to delete expense No. {index + 1} ('{expenses[index]['Description']}')? (yes/no): ").lower()
    if confirm == 'yes':
        deleted_expense = expenses.pop(index)
        print(f"Expense '{deleted_expense['Description']}' deleted successfully!")
    else:
        print("Expense deletion cancelled.")

# --- Data Analysis and Reporting ---

def summarize_expenses():
    """Provides a summary of expenses including total spending, by category, and highest/lowest."""
    if not expenses:
        print("\nNo expenses to summarize.")
        return

    total_spending = sum(expense['Amount'] for expense in expenses)

    spending_by_category = defaultdict(float)
    for expense in expenses:
        spending_by_category[expense['Category']] += expense['Amount']

    print("\n--- Expense Summary ---")
    print(f"Total Spending: ${total_spending:.2f}")

    print("\nSpending by Category:")
    # Sort categories alphabetically for consistent display
    for category, amount in sorted(spending_by_category.items()):
        print(f"- {category}: ${amount:.2f}")

    # Calculate average daily/weekly/monthly expenses (over recorded period)
    if len(expenses) > 1:
        # Convert expense dates to datetime objects for calculation
        dates = sorted([datetime.datetime.strptime(e['Date'], "%Y-%m-%d") for e in expenses])
        first_date = dates[0]
        last_date = dates[-1]

        num_days = (last_date - first_date).days + 1
        if num_days > 0:
            print(f"\nAverage Daily Spending (over recorded period): ${total_spending / num_days:.2f}")

        num_weeks = num_days / 7
        if num_weeks > 0:
            print(f"Average Weekly Spending (over recorded period): ${total_spending / num_weeks:.2f}")

        # Simple monthly average: sum total spending / number of unique months
        unique_months = set(datetime.datetime.strptime(e['Date'], "%Y-%m-%d").strftime("%Y-%m") for e in expenses)
        num_months = len(unique_months)
        if num_months > 0:
            print(f"Average Monthly Spending (over recorded period): ${total_spending / num_months:.2f}")
    elif len(expenses) == 1:
        print("\nOnly one expense recorded. Averages over time require more data.")
    else:
        print("\nNo expenses to calculate averages.")


    find_highest_lowest_expenses()

def find_highest_lowest_expenses():
    """Identifies and displays the highest and lowest individual expenses."""
    if not expenses:
        return

    # Find highest and lowest expense using max/min with a key
    highest_expense = max(expenses, key=lambda x: x['Amount'])
    lowest_expense = min(expenses, key=lambda x: x['Amount'])

    print("\nHighest Expense:")
    print(f"  Date: {highest_expense['Date']}, Description: {highest_expense['Description']}, Amount: ${highest_expense['Amount']:.2f}, Category: {highest_expense['Category']}")

    print("Lowest Expense:")
    print(f"  Date: {lowest_expense['Date']}, Description: {lowest_expense['Description']}, Amount: ${lowest_expense['Amount']:.2f}, Category: {lowest_expense['Category']}")

# --- Budgeting Functions ---

def set_budget():
    """Allows the user to set or update budget limits for categories."""
    print("\n--- Set Category Budget ---")
    category = get_valid_category("Select a category to set budget for: ")
    if category is None:
        print("Budget setting cancelled.")
        return

    current_budget = budgets.get(category, 0.0) # Use 0.0 as default if no budget set
    print(f"Current budget for {category}: ${current_budget:.2f}")

    amount = get_valid_amount("Enter new budget amount for this category (enter 0 to remove budget): ")
    if amount is None:
        print("Budget setting cancelled.")
        return

    if amount == 0:
        if category in budgets:
            del budgets[category]
            print(f"Budget for {category} removed.")
        else:
            print(f"No budget set for {category}.")
    else:
        budgets[category] = amount
        print(f"Budget for {category} set to ${amount:.2f}.")
        # Immediately check if the new budget is already exceeded
        check_budget_notification(category)

def check_budget_notification(category, new_expense_amount=0):
    """Checks if a category's spending exceeds its budget and notifies the user."""
    if category in budgets:
        # Calculate current spending for the given category
        current_spending = sum(e['Amount'] for e in expenses if e['Category'] == category)
        budget_limit = budgets[category]

        # Notify if already over budget
        if current_spending > budget_limit:
            print(f"\n--- BUDGET ALERT for {category} ---")
            print(f"You have spent ${current_spending:.2f} in {category}, exceeding your budget of ${budget_limit:.2f} by ${current_spending - budget_limit:.2f}!")
        # Notify if adding the new expense will put them over budget
        elif current_spending + new_expense_amount > budget_limit and new_expense_amount > 0:
            print(f"\n--- NEAR BUDGET ALERT for {category} ---")
            print(f"Adding this expense (${new_expense_amount:.2f}) will cause you to exceed your budget!")
            print(f"Current spending: ${current_spending:.2f}, Budget: ${budget_limit:.2f}, Spending after this expense: ${current_spending + new_expense_amount:.2f}")

# --- Search Functionality ---

def search_expenses():
    """Allows users to search for expenses by keyword or date."""
    if not expenses:
        print("\nNo expenses to search.")
        return

    print("\n--- Search Expenses ---")
    print("1. Search by Description Keyword")
    print("2. Search by Exact Date")
    print("3. Search by Date Range")
    choice = input("Enter your choice: ").strip()

    search_results = []

    if choice == '1':
        keyword = input("Enter keyword to search in description: ").lower().strip()
        if not keyword:
            print("Search keyword cannot be empty.")
            return
        search_results = [e for e in expenses if keyword in e['Description'].lower()]
    elif choice == '2':
        search_date_str = get_valid_date("Enter exact date to search (YYYY-MM-DD): ")
        if search_date_str is None:
            print("Search cancelled.")
            return
        search_results = [e for e in expenses if e['Date'] == search_date_str]
    elif choice == '3':
        start_date_str = get_valid_date("Enter start date (YYYY-MM-DD): ")
        if start_date_str is None:
            print("Search cancelled.")
            return
        end_date_str = get_valid_date("Enter end date (YYYY-MM-DD): ")
        if end_date_str is None:
            print("Search cancelled.")
            return
        try:
            start_date = datetime.datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.datetime.strptime(end_date_str, "%Y-%m-%d").date()
            if start_date > end_date:
                print("Start date cannot be after end date. Please try again.")
                return
            search_results = [e for e in expenses if start_date <= datetime.datetime.strptime(e['Date'], "%Y-%m-%d").date() <= end_date]
        except ValueError:
            print("Invalid date format encountered during search range processing.")
            return
    else:
        print("Invalid choice.")
        return

    if not search_results:
        print("No matching expenses found.")
    else:
        print("\n--- Search Results ---")
        print(f"{'No.':<4} | {'Date':<10} | {'Amount':<10} | {'Category':<15} | {'Description':<30}")
        print("-" * 75)
        for i, expense in enumerate(search_results):
            print(f"{i + 1:<4} | {expense['Date']:<10} | {expense['Amount']:<10.2f} | {expense['Category']:<15} | {expense['Description']:<30}")
        print("-" * 75)

# --- Export to Excel ---

def export_to_excel():
    """Exports all recorded expenses to an Excel spreadsheet."""
    if not expenses:
        print("\nNo expenses to export.")
        return

    file_name = input("Enter filename for Excel export (e.g., my_expenses.xlsx): ").strip()
    if not file_name:
        print("Filename cannot be empty. Export cancelled.")
        return
    if not file_name.endswith(".xlsx"):
        file_name += ".xlsx"

    try:
        workbook = openpyxl.Workbook()
        sheet = workbook.active
        sheet.title = "Expense Data"

        # Write headers
        headers = ["Date", "Description", "Amount", "Category"]
        sheet.append(headers)

        # Write data rows
        for expense in expenses:
            # Ensure data types are compatible if openpyxl is strict
            sheet.append([expense['Date'], expense['Description'], float(expense['Amount']), expense['Category']])

        workbook.save(file_name)
        print(f"Expenses successfully exported to '{file_name}'")
    except Exception as e:
        print(f"Error exporting to Excel: {e}")
        print("Please ensure you have 'openpyxl' installed (`pip install openpyxl`).")

# --- Visualization ---

def plot_expenses():
    """Generates graphical visualizations of expense data."""
    if not expenses:
        print("\nNo expenses to visualize.")
        return

    print("\n--- Expense Visualizations ---")
    print("1. Spending by Category (Bar Chart)")
    print("2. Monthly Spending Trend (Line Chart)")
    choice = input("Enter your choice: ").strip()

    if choice == '1':
        category_spending = defaultdict(float)
        for expense in expenses:
            category_spending[expense['Category']] += expense['Amount']

        # Sort categories for consistent plotting
        categories_labels = sorted(list(category_spending.keys()))
        amounts = [category_spending[cat] for cat in categories_labels]

        plt.figure(figsize=(10, 6))
        plt.bar(categories_labels, amounts, color='skyblue')
        plt.xlabel("Category")
        plt.ylabel("Amount ($)")
        plt.title("Spending by Category")
        plt.xticks(rotation=45, ha='right') # Rotate labels for better readability
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.tight_layout() # Adjust layout to prevent labels overlapping
        plt.show()

    elif choice == '2':
        monthly_spending = defaultdict(float)
        for expense in expenses:
            date_obj = datetime.datetime.strptime(expense['Date'], "%Y-%m-%d")
            month_year = date_obj.strftime("%Y-%m") # Format to "YYYY-MM"
            monthly_spending[month_year] += expense['Amount']

        # Sort months for proper trend display (e.g., 2023-01, 2023-02, ...)
        sorted_months = sorted(monthly_spending.keys())
        amounts = [monthly_spending[month] for month in sorted_months]

        plt.figure(figsize=(12, 6))
        plt.plot(sorted_months, amounts, marker='o', linestyle='-', color='green')
        plt.xlabel("Month")
        plt.ylabel("Amount ($)")
        plt.title("Monthly Spending Trend")
        plt.xticks(rotation=45, ha='right')
        plt.grid(True)
        plt.tight_layout()
        plt.show()

    else:
        print("Invalid choice.")
        print("Please ensure you have 'matplotlib' installed (`pip install matplotlib`).")

# --- File I/O for Persistence ---

def load_data():
    """Loads expenses and budgets from JSON files."""
    global expenses, budgets
    # Load expenses
    if os.path.exists(EXPENSES_FILE):
        try:
            with open(EXPENSES_FILE, 'r') as f:
                expenses = json.load(f)
            print(f"Loaded {len(expenses)} expenses from {EXPENSES_FILE}")
        except json.JSONDecodeError:
            print(f"Error reading {EXPENSES_FILE}. File might be corrupted or empty. Starting with empty expenses.")
            expenses = []
        except Exception as e:
            print(f"An unexpected error occurred while loading expenses from {EXPENSES_FILE}: {e}")
            expenses = []
    else:
        print(f"'{EXPENSES_FILE}' not found. Starting with no expenses.")

    # Load budgets
    if os.path.exists(BUDGETS_FILE):
        try:
            with open(BUDGETS_FILE, 'r') as f:
                budgets = json.load(f)
            print(f"Loaded {len(budgets)} budgets from {BUDGETS_FILE}")
        except json.JSONDecodeError:
            print(f"Error reading {BUDGETS_FILE}. File might be corrupted or empty. Starting with empty budgets.")
            budgets = {}
        except Exception as e:
            print(f"An unexpected error occurred while loading budgets from {BUDGETS_FILE}: {e}")
            budgets = {}
    else:
        print(f"'{BUDGETS_FILE}' not found. Starting with no budgets.")


def save_data():
    """Saves expenses and budgets to JSON files."""
    try:
        with open(EXPENSES_FILE, 'w') as f:
            json.dump(expenses, f, indent=4) # Use indent for pretty printing
        print(f"Expenses saved to {EXPENSES_FILE}")
    except Exception as e:
        print(f"Error saving expenses to {EXPENSES_FILE}: {e}")

    try:
        with open(BUDGETS_FILE, 'w') as f:
            json.dump(budgets, f, indent=4) # Use indent for pretty printing
        print(f"Budgets saved to {BUDGETS_FILE}")
    except Exception as e:
        print(f"Error saving budgets to {BUDGETS_FILE}: {e}")

# --- Main Application Loop ---

def main_menu():
    """Displays the main menu and handles user interaction."""
    print("Welcome to the Advanced Expense Tracker!")
    load_data() # Load data at the start of the application

    while True:
        print("\n--- Main Menu ---")
        print("1. Add New Expense")
        print("2. View All Expenses")
        print("3. Edit Expense")
        print("4. Delete Expense")
        print("5. Summarize Expenses & Analysis")
        print("6. Set Category Budget")
        print("7. Search Expenses")
        print("8. Export Expenses to Excel")
        print("9. Visualize Expenses")
        print("10. Exit")

        choice = input("Enter your choice: ").strip()

        if choice == '1':
            add_expense()
        elif choice == '2':
            view_expenses()
        elif choice == '3':
            edit_expense()
        elif choice == '4':
            delete_expense()
        elif choice == '5':
            summarize_expenses()
        elif choice == '6':
            set_budget()
        elif choice == '7':
            search_expenses()
        elif choice == '8':
            export_to_excel()
        elif choice == '9':
            plot_expenses()
        elif choice == '10':
            save_data() # Save data before exiting
            print("Thank you for using the Expense Tracker. Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

# --- Entry Point ---
if __name__ == "__main__":
    main_menu()






   #Explanation of Data Structures and Algorithms Used:
 '''
 Data Structures:
 * list of dict (for self.expenses):
   * Purpose: This is the primary data structure for storing all expense records. Each expense is represented as a dictionary.
   * Structure of each dict:
     * "amount": float
     * "description": str
     * "date": str (in "YYYY-MM-DD" format)
     * "category": str
   * Advantages:
     * Flexibility: Dictionaries are ideal for representing structured data where each item has named attributes.
     * Dynamic Size: Lists can grow or shrink as expenses are added or deleted.
     * Easy Access: Elements can be accessed by their index in the list, and individual expense details by their keys in the dictionary.
   * Example: [{"amount": 50.0, "description": "Coffee", "date": "2023-10-26", "category": "Food"}, {"amount": 25.5, "description": "Bus fare", "date": "2023-10-26", "category": "Transportation"}]
 * list (for self.categories):
   * Purpose: Stores a predefined set of expense categories as strings.
   * Advantages: Simple and efficient for iterating through and displaying available categories. Allows for easy addition or removal of categories.
 * dict (for self.budgets):
   * Purpose: Stores budget limits for each category.
   * Structure: Keys are category names (strings), and values are the budget amounts (floats).
   * Advantages: Provides quick lookup of budgets for a specific category.
 * collections.defaultdict(float) (used in get_summary and visualize_expenses):
   * Purpose: Used for aggregating spending by category. When a new category is encountered, it automatically initializes its value to 0.0 (because float is the default factory), preventing KeyError.
   * Advantages: Simplifies the process of summing up values for different categories without explicit checks for key existence.
Algorithms:
 * CRUD Operations (Add, View, Edit, Delete):
   * Add: Appends a new expense dictionary to the self.expenses list.
   * View: Iterates through self.expenses and prints each expense's details.
   * Edit: Prompts the user for an expense index, then allows modification of specific fields within the chosen expense dictionary.
   * Delete: Prompts the user for an expense index and uses del self.expenses[index] to remove the entry.
 * Data Persistence (Load/Save Expenses and Budgets):
   * Mechanism: Uses Python's built-in json module.
   * Algorithm:
     * Save: Serializes the self.expenses list (and self.budgets dictionary) into a JSON formatted string and writes it to a file (expenses.json, budgets.json).
     * Load: Reads the JSON string from the file, deserializes it back into a Python list/dictionary, and assigns it to self.expenses (or self.budgets). Includes error handling for JSONDecodeError if the file is corrupt.
 * Input Validation and Error Handling:
   * Mechanism: Uses while True loops with try-except blocks.
   * Algorithm:
     * For amount: float() conversion and checking for positive values.
     * For date: datetime.datetime.strptime() to validate the "YYYY-MM-DD" format.
     * For category: Validating user's numerical input against the range of available categories.
     * For expense index: Validating numerical input and ensuring it's within the bounds of the self.expenses list.
 * Expense Export to Excel (openpyxl):
   * Algorithm:
     * Creates a new Excel workbook and selects the active sheet.
     * Appends a header row to the sheet.
     * Iterates through each expense dictionary in self.expenses.
     * Extracts the required values (date, description, amount, category).
     * Appends these values as a new row to the Excel sheet.
     * Saves the workbook to the specified filename.
 * Expense Summary and Analysis:
   * Total Spending: Uses sum() with a generator expression over expense["amount"].
   * Spending by Category: Iterates through expenses, uses defaultdict(float) to accumulate amounts for each category.
   * Average Daily/Weekly/Monthly: Calculates the number of days between the earliest and latest expense dates. Divides total spending by the number of days for daily average, then approximates weekly/monthly. Sorts expenses by date for accurate first_date and last_date calculation.
   * Highest/Lowest Expenses: Uses max() and min() with a key argument (lambda function) to find the expense dictionary with the highest/lowest 'amount'.
 * Graphical Visualization (matplotlib.pyplot):
   * Algorithm:
     * Aggregates spending by category (similar to summary).
     * Extracts category names and their corresponding amounts into separate lists.
     * Uses plt.pie() to create a pie chart, with autopct for percentage display.
     * plt.title() sets the chart title, and plt.axis('equal') ensures a circular pie chart.
     * plt.show() displays the chart.
 * Budget Tracking:
   * Algorithm:
     * When adding an expense, it sums up all spending for the current month (this implementation sums all spending for the category for simplicity; a more advanced version would filter by month).
     * Compares the aggregated spending for that category against the user-defined budget.
     * If spending exceeds the budget, it prints an alert.
 * Search Functionality:
   * Keyword Search: Iterates through expenses, converts description and keyword to lowercase, and checks for substring presence (keyword in description).
   * Date Search: Iterates through expenses and checks if the expense date matches the search date.
How to Run the Application:
 * Save the Code:
   * Save the provided Python code into a file named expense_tracker.py.
 * Install Required Libraries:
   * Open your terminal or command prompt.
   * Run the following commands to install openpyxl and matplotlib:
     pip install openpyxl
pip install matplotlib

 * Run the Application:
   * Navigate to the directory where you saved expense_tracker.py in your terminal.
   * Run the script using:
     python expense_tracker.py

Using the Application:
Once you run the application, you will see a menu:
--- Expense Tracker Menu ---
1. Add Expense
2. View Expenses
3. Edit Expense
4. Delete Expense
5. Export Expenses to Excel
6. View Expense Summary & Analysis
7. Visualize Expenses by Category
8. Set Category Budget
9. Search Expenses
10. Exit
Enter your choice:

 * Add Expense (1):
   * Prompts you to enter amount, description, date (YYYY-MM-DD), and choose a category from a numbered list.
   * Validates input.
   * Automatically checks if the budget for the chosen category has been exceeded.
 * View Expenses (2):
   * Displays all recorded expenses with their details.
 * Edit Expense (3):
   * Shows all expenses with numbers. You select an expense by its number.
   * Then you can choose which field (amount, description, date, category) to edit. Type 'done' to finish editing.
 * Delete Expense (4):
   * Shows all expenses with numbers. You select an expense by its number to delete it.
 * Export Expenses to Excel (5):
   * Creates an expenses.xlsx file in the same directory as your Python script.
   * This file will contain all your recorded expenses, neatly organized with headers.
 * View Expense Summary & Analysis (6):
   * Provides total spending, spending broken down by category, average daily/weekly/monthly spending, and the highest/lowest individual expenses.
 * Visualize Expenses by Category (7):
   * Opens a new window displaying a pie chart showing the percentage breakdown of your spending across different categories.
 * Set Category Budget (8):
   * Allows you to choose a category and set a budget amount for it. This budget is saved and used for notifications when you add expenses.
 * Search Expenses (9):
   * Allows you to search by a keyword present in the description or by a specific date.
 * Exit (10):
   * Saves all your current expenses and budgets to expenses.json and budgets.json files, then exits the application. When you run the application again, it will load these saved expenses and budgets.
This solution provides a robust and feature-rich Expense Tracker application as requested, including data persistence, error handling, detailed analysis, visualization, and budget management.


'''

