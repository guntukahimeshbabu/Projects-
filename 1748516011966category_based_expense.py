#Taks3
#CATEGORY BASED EXPENSE VIEWER


import json
from collections import defaultdict

class Expense:
    """Represents a single expense entry."""
    def __init__(self, amount, category, description=""):
        if not isinstance(amount, (int, float)) or amount <= 0:
            raise ValueError("Amount must be a positive number.")
        if not isinstance(category, str) or not category.strip():
            raise ValueError("Category cannot be empty.")
        self.amount = float(amount)
        self.category = category.strip().capitalize()
        self.description = description.strip()

    def __str__(self):
        return f"Amount: ${self.amount:.2f}, Category: {self.category}, Description: {self.description}"

    def to_dict(self):
        return {
            "amount": self.amount,
            "category": self.category,
            "description": self.description
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["amount"], data["category"], data.get("description", ""))

class ExpenseTracker:
    """Manages expenses, categories, and provides reporting."""
    def __init__(self, data_file="expenses.json", categories_file="categories.json"):
        self.data_file = data_file
        self.categories_file = categories_file
        self.expenses = []
        self.categories = set()
        self._load_data()
        self._load_categories()

        self.default_categories = {
            "Groceries", "Transportation", "Entertainment", "Utilities",
            "Dining Out", "Shopping", "Presents", "Healthcare", "Education",
            "Rent", "Salary", "Miscellaneous"
        }
        # Add default categories if they don't exist
        for cat in self.default_categories:
            self.categories.add(cat)
        self._save_categories() # Ensure default categories are saved initially

    def _load_data(self):
        """Loads expenses from the data file."""
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                self.expenses = [Expense.from_dict(item) for item in data]
        except FileNotFoundError:
            self.expenses = []
        except json.JSONDecodeError:
            print("Error: Could not decode existing expense data. Starting fresh.")
            self.expenses = []

    def _save_data(self):
        """Saves expenses to the data file."""
        with open(self.data_file, 'w') as f:
            json.dump([expense.to_dict() for expense in self.expenses], f, indent=4)

    def _load_categories(self):
        """Loads categories from the categories file."""
        try:
            with open(self.categories_file, 'r') as f:
                self.categories = set(json.load(f))
        except FileNotFoundError:
            self.categories = set()
        except json.JSONDecodeError:
            print("Error: Could not decode existing category data. Starting fresh.")
            self.categories = set()

    def _save_categories(self):
        """Saves categories to the categories file."""
        with open(self.categories_file, 'w') as f:
            json.dump(list(self.categories), f, indent=4)

    def add_expense(self, amount, category, description=""):
        """Adds a new expense."""
        category = category.strip().capitalize()
        if category not in self.categories:
            print(f"Warning: Category '{category}' not found. Adding it as a new custom category.")
            self.add_custom_category(category) # Automatically add unknown categories
        try:
            expense = Expense(amount, category, description)
            self.expenses.append(expense)
            self._save_data()
            print("Expense added successfully!")
        except ValueError as e:
            print(f"Error adding expense: {e}")

    def view_expenses(self, category=None):
        """Displays all recorded expenses, optionally filtered by category."""
        if not self.expenses:
            print("No expenses recorded yet.")
            return

        filtered_expenses = self.expenses
        if category:
            category = category.strip().capitalize()
            filtered_expenses = [e for e in self.expenses if e.category == category]
            if not filtered_expenses:
                print(f"No expenses found for category: '{category}'.")
                return

        print("\n--- Your Expenses ---")
        for i, expense in enumerate(filtered_expenses):
            print(f"{i+1}. {expense}")
        print("---------------------\n")

    def list_categories(self):
        """Lists all available categories."""
        if not self.categories:
            print("No categories defined.")
            return
        print("\n--- Available Categories ---")
        for cat in sorted(list(self.categories)):
            print(f"- {cat}")
        print("----------------------------\n")

    def add_custom_category(self, category_name):
        """Adds a new custom category."""
        category_name = category_name.strip().capitalize()
        if not category_name:
            print("Category name cannot be empty.")
            return False
        if category_name in self.categories:
            print(f"Category '{category_name}' already exists.")
            return False
        self.categories.add(category_name)
        self._save_categories()
        print(f"Custom category '{category_name}' added.")
        return True

    def remove_custom_category(self, category_name):
        """Removes a custom category."""
        category_name = category_name.strip().capitalize()
        if category_name in self.default_categories:
            print(f"Cannot remove default category: '{category_name}'.")
            return False
        if category_name not in self.categories:
            print(f"Category '{category_name}' does not exist.")
            return False
        
        # Check if any expenses are associated with this category
        expenses_in_category = [e for e in self.expenses if e.category == category_name]
        if expenses_in_category:
            print(f"Warning: There are {len(expenses_in_category)} expenses associated with '{category_name}'.")
            confirm = input("Removing this category will not remove its associated expenses. Do you want to proceed? (yes/no): ").lower()
            if confirm != 'yes':
                print("Category removal cancelled.")
                return False

        self.categories.remove(category_name)
        self._save_categories()
        print(f"Custom category '{category_name}' removed.")
        return True

    def generate_category_summary(self):
        """Generates a summary of spending per category."""
        if not self.expenses:
            print("No expenses to summarize.")
            return

        category_totals = defaultdict(float)
        category_counts = defaultdict(int)

        for expense in self.expenses:
            category_totals[expense.category] += expense.amount
            category_counts[expense.category] += 1

        print("\n--- Category-Based Spending Summary ---")
        total_overall_spending = sum(category_totals.values())

        if total_overall_spending == 0:
            print("No spending recorded yet.")
            return

        for category in sorted(category_totals.keys()):
            total_spending = category_totals[category]
            num_expenses = category_counts[category]
            average_spending = total_spending / num_expenses
            percentage_of_total = (total_spending / total_overall_spending) * 100

            print(f"\nCategory: {category}")
            print(f"  Total Spending: ${total_spending:.2f}")
            print(f"  Average Spending: ${average_spending:.2f}")
            print(f"  Number of Expenses: {num_expenses}")
            print(f"  Percentage of Total Spending: {percentage_of_total:.2f}%")
        print("---------------------------------------\n")

    def get_category_statistics(self):
        """Calculates and displays various category statistics."""
        if not self.expenses:
            print("No expenses to analyze statistics.")
            return

        category_totals = defaultdict(float)
        for expense in self.expenses:
            category_totals[expense.category] += expense.amount

        if not category_totals:
            print("No spending recorded across categories.")
            return

        # Category with highest expenses
        highest_category = max(category_totals, key=category_totals.get)
        highest_amount = category_totals[highest_category]

        # Category with lowest expenses
        lowest_category = min(category_totals, key=category_totals.get)
        lowest_amount = category_totals[lowest_category]

        print("\n--- Category Statistics ---")
        print(f"Category with Highest Expenses: '{highest_category}' (${highest_amount:.2f})")
        print(f"Category with Lowest Expenses: '{lowest_category}' (${lowest_amount:.2f})")
        print("\nPercentage of Total Spending per Category:")

        total_spending = sum(category_totals.values())
        if total_spending == 0:
            print("No total spending to calculate percentages.")
            return

        # For textual bar chart (simple representation)
        print("\n--- Textual Bar Chart (Spending per Category) ---")
        max_bar_length = 50
        for category, amount in sorted(category_totals.items()):
            percentage = (amount / total_spending) * 100
            bar_length = int(max_bar_length * (amount / highest_amount))
            bar = '#' * bar_length
            print(f"{category:<15} | {bar} {percentage:.2f}% (${amount:.2f})")
        print("---------------------------------------\n")

        # Data for a pie chart (textual representation - useful for plotting externally)
        print("\n--- Pie Chart Data (for external visualization) ---")
        for category, amount in sorted(category_totals.items()):
            percentage = (amount / total_spending) * 100
            print(f"{category}: {percentage:.2f}%")
        print("--------------------------------------------------\n")

    def set_budget(self, category, budget_amount):
        """
        Optional: Allows users to set budgets for different categories.
        (This would require a separate budget tracking mechanism, potentially
        a new dictionary in the ExpenseTracker class or a separate Budgets class).
        For this example, I'll demonstrate a simple in-memory budget for a session.
        A more robust solution would persist budgets.
        """
        # For simplicity, let's store budgets in a temporary dictionary for this session
        if not hasattr(self, 'budgets'):
            self.budgets = {}

        category = category.strip().capitalize()
        if category not in self.categories:
            print(f"Error: Category '{category}' does not exist. Please add it first.")
            return False

        try:
            budget_amount = float(budget_amount)
            if budget_amount <= 0:
                raise ValueError("Budget amount must be a positive number.")
            self.budgets[category] = budget_amount
            print(f"Budget of ${budget_amount:.2f} set for category '{category}'.")
            return True
        except ValueError as e:
            print(f"Error setting budget: {e}")
            return False

    def check_budgets(self):
        """
        Optional: Checks current spending against set budgets and provides notifications.
        """
        if not hasattr(self, 'budgets') or not self.budgets:
            print("No budgets have been set.")
            return

        category_totals = defaultdict(float)
        for expense in self.expenses:
            category_totals[expense.category] += expense.amount

        print("\n--- Budget Check ---")
        for category, budget_limit in self.budgets.items():
            current_spending = category_totals.get(category, 0)
            if current_spending > budget_limit:
                exceeded_by = current_spending - budget_limit
                print(f"🚨 WARNING: You have exceeded your budget for '{category}'!")
                print(f"   Budget: ${budget_limit:.2f}, Spent: ${current_spending:.2f}, Exceeded by: ${exceeded_by:.2f}")
            else:
                remaining = budget_limit - current_spending
                print(f"✅ For '{category}': Spent ${current_spending:.2f} out of ${budget_limit:.2f}. Remaining: ${remaining:.2f}")
        print("--------------------\n")

def display_menu():
    """Displays the main menu options to the user."""
    print("\n--- Expense Tracker Menu ---")
    print("1. Add New Expense")
    print("2. View All Expenses")
    print("3. View Expenses by Category")
    print("4. List All Categories")
    print("5. Add Custom Category")
    print("6. Remove Custom Category")
    print("7. Generate Category Summary")
    print("8. View Category Statistics")
    print("9. Set Category Budget (Optional)")
    print("10. Check Budgets (Optional)")
    print("11. Exit")
    print("----------------------------")

def get_valid_input(prompt, type_func, error_message):
    """Helper function to get validated input from the user."""
    while True:
        try:
            value = type_func(input(prompt).strip())
            return value
        except ValueError:
            print(error_message)

def main():
    """Main function to run the Expense Tracker application."""
    tracker = ExpenseTracker()

    while True:
        display_menu()
        choice = input("Enter your choice: ").strip()

        if choice == '1':
            try:
                amount = get_valid_input("Enter amount: ", float, "Invalid amount. Please enter a number.")
                tracker.list_categories()
                category = input("Enter category (or choose from list above): ").strip()
                description = input("Enter description (optional): ").strip()
                tracker.add_expense(amount, category, description)
            except Exception as e: # Catch any unexpected errors during input
                print(f"An unexpected error occurred: {e}")

        elif choice == '2':
            tracker.view_expenses()

        elif choice == '3':
            tracker.list_categories()
            category = input("Enter category to filter by: ").strip()
            tracker.view_expenses(category)

        elif choice == '4':
            tracker.list_categories()

        elif choice == '5':
            category_name = input("Enter new custom category name: ").strip()
            tracker.add_custom_category(category_name)

        elif choice == '6':
            tracker.list_categories()
            category_name = input("Enter category to remove: ").strip()
            tracker.remove_custom_category(category_name)

        elif choice == '7':
            tracker.generate_category_summary()

        elif choice == '8':
            tracker.get_category_statistics()

        elif choice == '9':
            tracker.list_categories()
            category = input("Enter category to set budget for: ").strip()
            budget_amount = get_valid_input(f"Enter budget amount for '{category}': ", float, "Invalid budget amount. Please enter a positive number.")
            tracker.set_budget(category, budget_amount)

        elif choice == '10':
            tracker.check_budgets()

        elif choice == '11':
            print("Exiting Expense Tracker. Goodbye!")
            break

        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()

    
    
    
    
    
    
 #EXPlANATION   
    
    
 '''   # Enhanced Expense Tracker Application

This is an enhanced console-based Expense Tracker application written in Python. It allows users to record their expenses, categorize them, and view various summaries and statistics based on these categories.

## Features

1.  **Expense Categorization**: Every expense can be assigned a category (e.g., Groceries, Transportation, Entertainment).
2.  **Predefined and Custom Categories**:
    * Comes with a set of default categories.
    * Users can add, edit (implicitly by re-adding with a new name if old is removed), or remove custom categories.
3.  **Category-Based Summaries**: View total spending, average spending, and the number of expenses for each category.
4.  **Category-Based Filtering**: Filter and view expenses by a specific category.
5.  **User Interface Enhancement**:
    * Clear prompts for category selection when adding expenses.
    * Informative messages and guidance.
6.  **Category Statistics**:
    * Identifies the category with the highest and lowest expenses.
    * Calculates the percentage of total spending for each category.
    * Provides a simple textual "bar chart" and data for external "pie chart" visualization.
7.  **Data Validation and Error Handling**:
    * Ensures valid numerical inputs for amounts and budgets.
    * Handles cases where categories don't exist or are invalid.
    * Gracefully handles file loading errors.
8.  **Code Structure and Modularity**:
    * Organized using classes (`Expense` and `ExpenseTracker`) for better maintainability and readability.
    * Utilizes helper functions for common tasks like input validation.
9.  **Persistent Data Storage**: Expenses and custom categories are saved to JSON files, ensuring data is retained between sessions.
10. **Optional Advanced Features (Implemented)**:
    * **Budgeting**: Users can set budget limits for specific categories and receive notifications if they exceed them. (Note: Budgets are currently in-memory for the session and are not persisted).

## How to Use

1.  **Save the Code**: Save the provided Python code as `expense_tracker.py`.
2.  **Run the Application**: Open a terminal or command prompt, navigate to the directory where you saved the file, and run:
    ```bash
    python expense_tracker.py
    ```

3.  **Main Menu**: You will be presented with a menu of options:

    ```
    --- Expense Tracker Menu ---
    1. Add New Expense
    2. View All Expenses
    3. View Expenses by Category
    4. List All Categories
    5. Add Custom Category
    6. Remove Custom Category
    7. Generate Category Summary
    8. View Category Statistics
    9. Set Category Budget (Optional)
    10. Check Budgets (Optional)
    11. Exit
    ----------------------------
    Enter your choice:
    ```

4.  **Adding an Expense (Option 1)**:
    * You will be prompted to enter the amount, category, and an optional description.
    * If the category entered is new, it will be automatically added as a custom category.
    * The application will list available categories to help you choose.

5.  **Viewing Expenses (Options 2 & 3)**:
    * **Option 2**: Displays all recorded expenses.
    * **Option 3**: Allows you to filter expenses by a specific category.

6.  **Managing Categories (Options 4, 5, 6)**:
    * **Option 4**: Lists all predefined and custom categories.
    * **Option 5**: Allows you to add your own custom categories.
    * **Option 6**: Allows you to remove custom categories. Default categories cannot be removed.

7.  **Summaries and Statistics (Options 7 & 8)**:
    * **Option 7**: Provides a detailed summary of spending for each category, including total, average, and percentage of overall spending.
    * **Option 8**: Shows statistics like the category with the highest and lowest expenses, and a textual bar chart representation of spending distribution.

8.  **Budgeting (Options 9 & 10 - Optional)**:
    * **Option 9**: Set a budget limit for a specific category.
    * **Option 10**: Check your current spending against the set budgets.

9.  **Exit (Option 11)**: Closes the application.

## Data Storage

The application stores your expenses and custom categories in two JSON files in the same directory as the script:
* `expenses.json`: Stores all recorded expense entries.
* `categories.json`: Stores all predefined and custom categories.

## Data Structures and Algorithms

* **`Expense` Class**:
    * Represents individual expense entries.
    * Uses attributes to store `amount` (float), `category` (string), and `description` (string).
    * Methods for converting to/from dictionary for JSON serialization.

* **`ExpenseTracker` Class**:
    * **`self.expenses` (List of `Expense` objects)**: Stores all recorded expenses. This allows for easy iteration and filtering.
    * **`self.categories` (Set of Strings)**: Stores unique category names. Using a `set` ensures that each category is stored only once and provides efficient lookup (O(1) average time complexity for `in` and `add` operations).
    * **`defaultdict(float)` in `generate_category_summary` and `get_category_statistics`**:
        * Used to efficiently aggregate totals per category. When a new key (category) is accessed, it automatically initializes its value to `0.0`, avoiding `KeyError` and simplifying aggregation logic.
    * **File Handling (`json` module)**:
        * Used for persistent storage of expenses and categories. `json.dump` and `json.load` are used to serialize and deserialize data to/from JSON files.
    * **Error Handling**: `try-except` blocks are used for robust input validation (e.g., `ValueError` for invalid numbers) and file operations (`FileNotFoundError`, `json.JSONDecodeError`).
    * **Category Management**:
        * Adding and removing categories involve simple `set` operations (`add`, `remove`).
        * Checking for default categories before removal prevents unintended deletions.
    * **Statistics Calculation**:
        * Iterating through `self.expenses` to calculate sums and counts for category summaries and statistics.
        * `max()` and `min()` with a `key` argument are used to find categories with highest/lowest expenses efficiently.
    * **Modularity**: The application is structured into logical functions and classes, promoting code reusability and making it easier to understand and extend.

## Future Enhancements (beyond this current implementation)

* **GUI (Graphical User Interface)**: Integrate with libraries like Tkinter, PyQt, or Kivy for a more user-friendly visual experience.
* **Date/Time Tracking**: Add a timestamp to each expense and allow filtering/summarizing by date ranges.
* **Budget Persistence**: Save and load budget limits.
* **Predictive Text Suggestions**: Implement a simple algorithm (e.g., using prefix matching) for category suggestions when typing.
* **Grouping Categories**: Allow users to define "super-categories" (e.g., "Food" encompassing "Groceries" and "Dining Out"). This would require an additional data structure to map sub-categories to parent categories.
* **Reporting**: Generate more complex reports (e.g., monthly spending trends).
* **User Accounts**: If multiple users are intended, implement user authentication and separate data storage for each user.

---






