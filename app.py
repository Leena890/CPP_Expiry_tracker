import sys
from datetime import datetime
import boto3
from boto3.dynamodb.conditions import Key
from lib.expiry_logic import Product

# --- CONFIG ---
USER_ID = "LEENA_ADMIN"
AWS_REGION = "us-east-1"

# --- STEP 1: AWS CONNECTION & AUTO-REPORT ---
try:
    dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
    table = dynamodb.Table('HouseholdInventory')
    print(f"✅ Cloud Connection: SUCCESS (User: {USER_ID})")

    # --- AUTO-REPORT ON LOGIN ---
    print("\n--- GENERATING YOUR INITIAL STATUS BRIEFING ---")
    manager = Product()
    print(manager.generate_report())
    print("---------------------------------------------\n")

except Exception as e:
    print(f"❌ Cloud Connection FAILED: {e}")
    sys.exit()

# --- MAIN LOOP ---
while True:
    print("\n[1: Add | 2: View | 3: Delete | 4: Categories | 5: Search | 6: Save Report | 7: Exit]")
    user_input = input("Select: ").strip()

    # CHOICE VALIDATION
    try:
        if not user_input: continue
        choice = int(user_input)
    except ValueError:
        print(f"❌ Error: '{user_input}' is not a valid number.")
        continue

    # STEP 3: ACTION HANDLING
    if choice == 1:
        name = input("Item Name: ")
        cat = input("Category: ")
        date = input("Expiry (DD-MM-YYYY): ")

        new_item = Product(name, cat, date)
        table.put_item(Item={
            'UserId': USER_ID,
            'ProductId': f"FOOD#{name.upper()}",
            'category': new_item.category,
            'date': date
        })
        print(f"✅ {name} synced to AWS!")

    elif choice == 2:
        print("\n--- FETCHING FROM CLOUD STORAGE ---")
        manager = Product()
        items = manager.get_all_products()

        if not items:
            print("No items found.")
        else:
            for i in items:
                raw_id = i.get('ProductId', 'UNKNOWN')
                raw_date = i.get('date') or i.get('expiry_date') or "01-01-2026"
                p = Product(raw_id.replace("FOOD#", ""), i.get('category'), raw_date)
                print(f"-> {p.name}: {p.get_status()} ({p.get_days_remaining()} days left)")

    elif choice == 3:
        print("\n--- SMART CLOUD DELETE ---")
        name_to_search = input("Enter item name to remove: ").strip().lower()

        # Scan the table to find the exact Key (handles old/mismatched data)
        all_items = table.scan().get('Items', [])
        found = False
        for item in all_items:
            # Matches case-insensitive (handles 'cheese' vs 'CHEESE')
            if name_to_search in item.get('ProductId', '').lower():
                table.delete_item(
                    Key={
                        'UserId': item['UserId'],
                        'ProductId': item['ProductId']
                    }
                )
                print(f"✅ Removed: {item['ProductId']} (User ID: {item['UserId']})")
                found = True

        if not found:
            print(f"❌ Could not find any item matching '{name_to_search}'")

    elif choice == 4:
        print("\n--- CATEGORY SUMMARY ---")
        all_items = table.scan().get('Items', [])
        categories = Product.get_all_categories(all_items)
        if not categories:
            print("No categories found.")
        else:
            for idx, cat in enumerate(categories, 1):
                print(f"{idx}. {cat}")

    elif choice == 5:
        print("\n--- SEARCH CLOUD INVENTORY ---")
        query = input("Search for: ")
        all_items = table.scan().get('Items', [])
        results = Product.search_items(all_items, query)
        if not results:
            print(f"No results for '{query}'")
        else:
            for res in results:
                name = res['ProductId'].replace("FOOD#", "")
                print(f"- {name} ({res.get('category', 'GENERAL')})")

    elif choice == 6:
        print("\n--- SAVING CLOUD REPORT ---")
        manager = Product()
        report_data = manager.generate_report()
        with open("expiry_report.txt", "w", encoding="utf-8") as f:
            f.write(report_data)
        print("✅ Report exported to 'expiry_report.txt'")

    elif choice == 7:
        print("Exiting CloudVault. Goodbye Lee!")
        break
