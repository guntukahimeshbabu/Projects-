#include <iostream>
#include <string>
#include <map>
#include <limits> // Required for numeric_limits

int main() {
    // Define a map to store caloric values per 100g for common food items
    std::map<std::string, double> foodCalorieData = {
        {"apple", 52.0},
        {"banana", 89.0},
        {"chicken breast", 165.0},
        {"rice (cooked)", 130.0},
        {"broccoli", 34.0},
        {"bread (white)", 265.0},
        {"milk (whole)", 61.0},
        {"egg", 155.0}
    };

    double totalCalories = 0.0;
    std::string foodType;
    double quantityGrams;

    std::cout << "Caloric Intake Calculator" << std::endl;
    std::cout << "Enter food items and their quantities (in grams). Type 'done' to finish." << std::endl;

    while (true) {
        std::cout << "\nEnter food type (e.g., apple, chicken breast): ";
        std::getline(std::cin, foodType);

        if (foodType == "done") {
            break;
        }

        // Convert input to lowercase for case-insensitive comparison
        for (char &c : foodType) {
            c = std::tolower(c);
        }

        if (foodCalorieData.count(foodType)) {
            std::cout << "Enter quantity in grams for " << foodType << ": ";
            while (!(std::cin >> quantityGrams) || quantityGrams < 0) {
                std::cout << "Invalid input. Please enter a positive number for quantity: ";
                std::cin.clear(); // Clear the error flag
                std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n'); // Discard invalid input
            }
            std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n'); // Consume the newline character

            double caloriesPer100g = foodCalorieData[foodType];
            double caloriesConsumed = (caloriesPer100g / 100.0) * quantityGrams;
            totalCalories += caloriesConsumed;
            std::cout << "Added " << caloriesConsumed << " calories from " << quantityGrams << "g of " << foodType << "." << std::endl;
        } else {
            std::cout << "Food item '" << foodType << "' not found in our database. Please try again or add it manually." << std::endl;
            // Optionally, you could prompt the user to enter calories per 100g for new items here.
        }
    }

    std::cout << "\nTotal caloric intake: " << totalCalories << " calories." << std::endl;

    return 0;
}