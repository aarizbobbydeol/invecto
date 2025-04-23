import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

# Parameters
num_products = 150  # Number of unique products
num_transactions = 1500  # Number of transaction records
num_days = 90  # 3 months of data
num_counters = 12

# Product categories from the sample data
categories = [
    'Dairy', 'Bakery', 'Grains', 'Snacks', 'Fruits', 'Beverages', 
    'Household', 'Personal Care', 'Vegetables', 'Meat', 
    'Frozen Foods', 'Pantry'
]

# Create product master data
def generate_products():
    products = []
    for i in range(1, num_products + 1):
        product_id = 1000 + i
        category = random.choice(categories)
        
        # Set price ranges based on category
        if category in ['Meat', 'Personal Care', 'Household']:
            base_price = random.uniform(50, 350)
        elif category in ['Fruits', 'Vegetables', 'Dairy', 'Bakery']:
            base_price = random.uniform(20, 100)
        else:
            base_price = random.uniform(30, 200)
            
        selling_price = round(base_price, 2)
        cost_price = round(selling_price * random.uniform(0.5, 0.8), 2)
        
        # Inventory parameters
        reorder_point = random.randint(20, 50)
        target_stock = random.randint(reorder_point + 10, reorder_point + 50)
        shelf_life_days = random.randint(2, 365)  # Shelf life in days
        
        products.append({
            'product_id': product_id,
            'category': category,
            'selling_price': selling_price,
            'cost_price': cost_price,
            'reorder_point': reorder_point,
            'target_stock': target_stock,
            'shelf_life_days': shelf_life_days
        })
    
    return pd.DataFrame(products)

# Generate sales transactions
def generate_transactions(products_df):
    transactions = []
    
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=num_days)
    date_range = [start_date + timedelta(days=i) for i in range(num_days)]
    
    # Create hourly patterns - busier at certain times
    hourly_weights = [0.5, 0.2, 0.1, 0.1, 0.3, 0.5, 1.0, 2.0, 3.0, 4.0, 
                     4.5, 5.0, 5.0, 4.0, 3.5, 4.0, 4.5, 5.0, 4.5, 3.5, 
                     3.0, 2.0, 1.0, 0.5]
    
    # Weekly patterns - busier on weekends
    weekday_weights = [0.8, 0.7, 0.7, 0.8, 1.0, 1.5, 1.3]
    
    # Product popularity - some products sell better than others
    product_popularity = {pid: random.uniform(0.1, 1.0) for pid in products_df['product_id']}
    
    transaction_id = 10000
    for day in date_range:
        # Weekday factor (0 = Monday, 6 = Sunday)
        weekday = day.weekday()
        weekday_factor = weekday_weights[weekday]
        
        for hour in range(8, 22):  # Store open 8am to 10pm
            # Hourly factor
            hourly_factor = hourly_weights[hour]
            
            # Determine number of transactions in this hour
            base_transactions = 5  # Base number of transactions per hour
            num_transactions_hour = int(base_transactions * hourly_factor * weekday_factor)
            
            for _ in range(num_transactions_hour):
                # Pick a random time within this hour
                minute = random.randint(0, 59)
                transaction_time = datetime.combine(day, datetime.min.time()) + timedelta(hours=hour, minutes=minute)
                
                # Pick a random counter
                counter_id = random.randint(1, num_counters)
                
                # Pick a random number of items in this transaction (1 to 10)
                num_items = random.randint(1, 10)
                
                # Select products for this transaction based on popularity
                selected_products = random.choices(
                    list(product_popularity.keys()),
                    weights=[product_popularity[pid] for pid in product_popularity.keys()],
                    k=min(num_items, len(product_popularity))
                )
                
                # Create transaction items
                for product_id in selected_products:
                    product_row = products_df[products_df['product_id'] == product_id].iloc[0]
                    
                    # Generate quantity sold
                    quantity = random.randint(1, 5)
                    
                    # Calculate total
                    selling_price = product_row['selling_price']
                    total_amount = quantity * selling_price
                    
                    # Apply random discount (0-10%)
                    discount_pct = random.uniform(0, 0.1)
                    discount_amount = round(total_amount * discount_pct, 2)
                    final_amount = round(total_amount - discount_amount, 2)
                    
                    transactions.append({
                        'transaction_id': transaction_id,
                        'product_id': product_id,
                        'date': day,
                        'timestamp': transaction_time,
                        'counter_id': counter_id,
                        'quantity': quantity,
                        'unit_price': selling_price,
                        'discount_amount': discount_amount,
                        'total_amount': final_amount
                    })
                
                transaction_id += 1
    
    return pd.DataFrame(transactions)

# Generate inventory data
def generate_inventory(products_df, transactions_df):
    inventory_records = []
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=num_days)
    date_range = [start_date + timedelta(days=i) for i in range(num_days + 1)]
    
    # Initial stock levels for all products
    current_stock = {pid: random.randint(50, 200) for pid in products_df['product_id']}
    
    # Group transactions by product and date
    sales_by_date = transactions_df.groupby(['product_id', 'date'])['quantity'].sum().reset_index()
    
    # Create a dictionary for easy lookup
    sales_dict = {}
    for _, row in sales_by_date.iterrows():
        product_id = row['product_id']
        date = row['date']
        quantity = row['quantity']
        
        if product_id not in sales_dict:
            sales_dict[product_id] = {}
        
        sales_dict[product_id][date] = quantity
    
    # Create inventory records
    for product_id in products_df['product_id']:
        product_row = products_df[products_df['product_id'] == product_id].iloc[0]
        reorder_point = product_row['reorder_point']
        target_stock = product_row['target_stock']
        
        for date_idx, date in enumerate(date_range):
            # Get sales for this product on this date
            daily_sales = sales_dict.get(product_id, {}).get(date, 0)
            
            # Starting stock is previous day's ending stock
            if date_idx == 0:
                starting_stock = current_stock[product_id]
            else:
                starting_stock = ending_stock
            
            # Update current stock based on sales
            ending_stock = starting_stock - daily_sales
            
            # If stock falls below reorder point, restock
            received_stock = 0
            if ending_stock <= reorder_point:
                received_stock = target_stock - ending_stock
                ending_stock += received_stock
            
            # Calculate wastage (higher for perishable items with shorter shelf life)
            wastage_rate = 0.005 * (100 / product_row['shelf_life_days'])
            wastage = int(starting_stock * wastage_rate)
            ending_stock -= wastage
            
            # Ensure stock doesn't go negative
            ending_stock = max(0, ending_stock)
            
            # Record inventory
            inventory_records.append({
                'product_id': product_id,
                'date': date,
                'starting_stock': starting_stock,
                'sales_quantity': daily_sales,
                'received_stock': received_stock,
                'wastage': wastage,
                'ending_stock': ending_stock
            })
            
            # Update current stock for next iteration
            current_stock[product_id] = ending_stock
    
    return pd.DataFrame(inventory_records)

# Generate datasets
products_df = generate_products()
transactions_df = generate_transactions(products_df)
inventory_df = generate_inventory(products_df, transactions_df)

# Create a consolidated sales summary (similar to the sample dataset)
sales_summary = transactions_df.groupby('product_id').agg(
    units_sold=('quantity', 'sum'),
    total_sales=('total_amount', 'sum')
).reset_index()

sales_summary = sales_summary.merge(products_df[['product_id', 'category', 'selling_price']], on='product_id')
sales_summary = sales_summary[['product_id', 'category', 'units_sold', 'selling_price', 'total_sales']]

# Save the datasets
products_df.to_csv('products.csv', index=False)
transactions_df.to_csv('transactions.csv', index=False)
inventory_df.to_csv('inventory.csv', index=False)
sales_summary.to_csv('sales_summary.csv', index=False)

print(f"Generated {len(products_df)} products")
print(f"Generated {len(transactions_df)} transaction records")
print(f"Generated {len(inventory_df)} inventory records")
print(f"Created sales summary with {len(sales_summary)} records")

# Show sample of each dataset
print("\nProducts Sample:")
print(products_df.head())

print("\nTransactions Sample:")
print(transactions_df.head())

print("\nInventory Sample:")
print(inventory_df.head())

print("\nSales Summary Sample:")
print(sales_summary.head())