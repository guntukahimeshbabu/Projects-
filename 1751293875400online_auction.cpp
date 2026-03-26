#include <iostream>
#include <vector>
#include <string>
#include <map>
#include <algorithm>
#include <limits> // Required for numeric_limits

// --- Class: Item ---
class Item {
public:
    std::string itemID;
    std::string name;
    std::string description;
    double startingBid;
    double highestBid;
    std::string highestBidderID; // ID of the bidder who placed the highest bid
    bool isSold;

    Item(std::string id, std::string n, std::string desc, double startBid)
        : itemID(id), name(n), description(desc), startingBid(startBid),
          highestBid(startBid), highestBidderID(""), isSold(false) {}

    void displayItem() const {
        std::cout << "  Item ID: " << itemID << std::endl;
        std::cout << "  Name: " << name << std::endl;
        std::cout << "  Description: " << description << std::endl;
        std::cout << "  Starting Bid: $" << startingBid << std::endl;
        std::cout << "  Current Highest Bid: $" << highestBid << std::endl;
        if (!highestBidderID.empty()) {
            std::cout << "  Highest Bidder: " << highestBidderID << std::endl;
        } else {
            std::cout << "  No bids yet." << std::endl;
        }
        std::cout << "  Status: " << (isSold ? "SOLD" : "Active") << std::endl;
    }
};

// --- Class: Bidder ---
class Bidder {
public:
    std::string bidderID;
    std::string name;
    std::string email;
    double balance; // Simple balance for demonstration

    Bidder(std::string id, std::string n, std::string e, double bal)
        : bidderID(id), name(n), email(e), balance(bal) {}

    void displayBidder() const {
        std::cout << "  Bidder ID: " << bidderID << std::endl;
        std::cout << "  Name: " << name << std::endl;
        std::cout << "  Email: " << email << std::endl;
        std::cout << "  Balance: $" << balance << std::endl;
    }
};

// --- Class: Auction ---
class Auction {
public:
    std::string auctionID;
    std::vector<Item> items;
    std::vector<Bidder> bidders;

    Auction(std::string id) : auctionID(id) {}

    // --- Feature: Register Bidder ---
    void registerBidder(const Bidder& newBidder) {
        // Check if bidder ID already exists
        for (const auto& bidder : bidders) {
            if (bidder.bidderID == newBidder.bidderID) {
                std::cout << "Error: Bidder with ID " << newBidder.bidderID << " already exists." << std::endl;
                return;
            }
        }
        bidders.push_back(newBidder);
        std::cout << "Bidder " << newBidder.name << " registered successfully." << std::endl;
    }

    // --- Feature: List Item ---
    void listItem(const Item& newItem) {
        // Check if item ID already exists
        for (const auto& item : items) {
            if (item.itemID == newItem.itemID) {
                std::cout << "Error: Item with ID " << newItem.itemID << " already exists." << std::endl;
                return;
            }
        }
        items.push_back(newItem);
        std::cout << "Item '" << newItem.name << "' listed successfully." << std::endl;
    }

    // --- Feature: Place Bid ---
    void placeBid(const std::string& itemID, const std::string& bidderID, double bidAmount) {
        // Find item
        Item* targetItem = nullptr;
        for (auto& item : items) {
            if (item.itemID == itemID) {
                targetItem = &item;
                break;
            }
        }

        if (!targetItem) {
            std::cout << "Error: Item with ID " << itemID << " not found." << std::endl;
            return;
        }

        if (targetItem->isSold) {
            std::cout << "Error: Item '" << targetItem->name << "' has already been sold." << std::endl;
            return;
        }

        // Find bidder
        Bidder* targetBidder = nullptr;
        for (auto& bidder : bidders) {
            if (bidder.bidderID == bidderID) {
                targetBidder = &bidder;
                break;
            }
        }

        if (!targetBidder) {
            std::cout << "Error: Bidder with ID " << bidderID << " not found." << std::endl;
            return;
        }

        // Validate bid
        if (bidAmount <= targetItem->highestBid) {
            std::cout << "Error: Your bid $" << bidAmount << " must be higher than the current highest bid of $" << targetItem->highestBid << "." << std::endl;
            return;
        }

        if (bidAmount > targetBidder->balance) {
            std::cout << "Error: Bidder " << targetBidder->name << " does not have sufficient balance ($" << targetBidder->balance << ") to place a bid of $" << bidAmount << "." << std::endl;
            return;
        }

        // Place bid
        targetItem->highestBid = bidAmount;
        targetItem->highestBidderID = bidderID;
        std::cout << "Bid of $" << bidAmount << " placed by " << targetBidder->name << " on '" << targetItem->name << "' successfully." << std::endl;
    }

    // --- Feature: Close Auction ---
    void closeAuction() {
        std::cout << "\n--- Closing Auction: " << auctionID << " ---" << std::endl;
        for (auto& item : items) {
            if (!item.isSold) { // Only process active items
                if (!item.highestBidderID.empty()) {
                    item.isSold = true;
                    // Deduct balance from winning bidder (simple implementation)
                    Bidder* winningBidder = nullptr;
                    for (auto& bidder : bidders) {
                        if (bidder.bidderID == item.highestBidderID) {
                            winningBidder = &bidder;
                            break;
                        }
                    }
                    if (winningBidder) {
                        winningBidder->balance -= item.highestBid;
                        std::cout << "  Item '" << item.name << "' sold to " << winningBidder->name << " for $" << item.highestBid << std::endl;
                        std::cout << "  " << winningBidder->name << "'s new balance: $" << winningBidder->balance << std::endl;
                    } else {
                        std::cout << "  Error: Winning bidder not found for item " << item.name << std::endl;
                    }
                } else {
                    std::cout << "  Item '" << item.name << "' did not receive any bids and remains unsold." << std::endl;
                }
            }
        }
        std::cout << "--- Auction Closed ---" << std::endl;
    }

    // --- Display Functions ---
    void displayAllItems() const {
        if (items.empty()) {
            std::cout << "\nNo items listed in this auction yet." << std::endl;
            return;
        }
        std::cout << "\n--- Items in Auction " << auctionID << " ---" << std::endl;
        for (const auto& item : items) {
            item.displayItem();
            std::cout << "--------------------" << std::endl;
        }
    }

    void displayAllBidders() const {
        if (bidders.empty()) {
            std::cout << "\nNo bidders registered yet." << std::endl;
            return;
        }
        std::cout << "\n--- Registered Bidders ---" << std::endl;
        for (const auto& bidder : bidders) {
            bidder.displayBidder();
            std::cout << "--------------------" << std::endl;
        }
    }

    void displayWinningItemsForBidder(const std::string& bidderID) const {
        bool foundBidder = false;
        for (const auto& bidder : bidders) {
            if (bidder.bidderID == bidderID) {
                foundBidder = true;
                std::cout << "\n--- Winning Items for " << bidder.name << " (ID: " << bidderID << ") ---" << std::endl;
                bool hasWinningItems = false;
                for (const auto& item : items) {
                    if (item.isSold && item.highestBidderID == bidderID) {
                        std::cout << "  - " << item.name << " (ID: " << item.itemID << ") - Won for $" << item.highestBid << std::endl;
                        hasWinningItems = true;
                    }
                }
                if (!hasWinningItems) {
                    std::cout << "  No winning items found for this bidder." << std::endl;
                }
                break;
            }
        }
        if (!foundBidder) {
            std::cout << "Error: Bidder with ID " << bidderID << " not found." << std::endl;
        }
    }
};

// --- Helper function for clearing input buffer ---
void clearInputBuffer() {
    std::cin.ignore(std::numeric_limits<std::streamsize>::max(), '\n');
}

// --- Main function for demonstration ---
int main() {
    Auction myAuction("Spring2025");

    int choice;
    do {
        std::cout << "\n--- Online Auction System Menu ---" << std::endl;
        std::cout << "1. Register Bidder" << std::endl;
        std::cout << "2. List Item for Auction" << std::endl;
        std::cout << "3. Place Bid" << std::endl;
        std::cout << "4. Display All Items" << std::endl;
        std::cout << "5. Display All Bidders" << std::endl;
        std::cout << "6. Close Auction" << std::endl;
        std::cout << "7. View Winning Items for a Bidder" << std::endl;
        std::cout << "0. Exit" << std::endl;
        std::cout << "Enter your choice: ";
        std::cin >> choice;

        // Clear the input buffer after reading an integer
        clearInputBuffer();

        switch (choice) {
            case 1: {
                std::string id, name, email;
                double balance;
                std::cout << "Enter Bidder ID: ";
                std::getline(std::cin, id);
                std::cout << "Enter Bidder Name: ";
                std::getline(std::cin, name);
                std::cout << "Enter Bidder Email: ";
                std::getline(std::cin, email);
                std::cout << "Enter Initial Balance: $";
                std::cin >> balance;
                clearInputBuffer(); // Clear buffer after reading double
                myAuction.registerBidder(Bidder(id, name, email, balance));
                break;
            }
            case 2: {
                std::string id, name, desc;
                double startBid;
                std::cout << "Enter Item ID: ";
                std::getline(std::cin, id);
                std::cout << "Enter Item Name: ";
                std::getline(std::cin, name);
                std::cout << "Enter Item Description: ";
                std::getline(std::cin, desc);
                std::cout << "Enter Starting Bid: $";
                std::cin >>
