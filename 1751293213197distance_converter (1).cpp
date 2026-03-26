 
 
#include <iostream>
#include <iomanip> // For std::fixed and std::setprecision

// Conversion factors
const double MILES_TO_KM = 1.60934;
const double METERS_TO_FEET = 3.28084;
const double KM_TO_METERS = 1000.0;
const double FEET_TO_MILES = 0.000189394; // 1 foot = 1/5280 miles

void convertDistance(double distance, char unit) {
    std::cout << std::fixed << std::setprecision(4); // Set precision for output

    double miles, kilometers, meters, feet;

    switch (unit) {
        case 'M': // Miles
            miles = distance;
            kilometers = miles * MILES_TO_KM;
            meters = kilometers * KM_TO_METERS;
            feet = meters * METERS_TO_FEET;
            break;
        case 'K': // Kilometers
            kilometers = distance;
            miles = kilometers / MILES_TO_KM;
            meters = kilometers * KM_TO_METERS;
            feet = meters * METERS_TO_FEET;
            break;
        case 'E': // Meters (using 'E' to avoid conflict with 'M' for miles)
            meters = distance;
            feet = meters * METERS_TO_FEET;
            kilometers = meters / KM_TO_METERS;
            miles = kilometers / MILES_TO_KM;
            break;
        case 'F': // Feet
            feet = distance;
            meters = feet / METERS_TO_FEET;
            kilometers = meters / KM_TO_METERS;
            miles = kilometers / MILES_TO_KM;
            break;
        default:
            std::cout << "Invalid unit." << std::endl;
            return;
    }

    std::cout << "\n--- Converted Distances ---" << std::endl;
    std::cout << "Miles:      " << miles << std::endl;
    std::cout << "Kilometers: " << kilometers << std::endl;
    std::cout << "Meters:     " << meters << std::endl;
    std::cout << "Feet:       " << feet << std::endl;
}

int main() {
    double distance;
    char unit;

    std::cout << "Distance Converter Program" << std::endl;
    std::cout << "--------------------------" << std::endl;

    std::cout << "Enter the distance: ";
    std::cin >> distance;

    std::cout << "Enter the unit of the distance (M for Miles, K for Kilometers, E for Meters, F for Feet): ";
    std::cin >> unit;

    // Convert unit to uppercase for case-insensitivity
    unit = toupper(unit);

    convertDistance(distance, unit);

    return 0;
}
    