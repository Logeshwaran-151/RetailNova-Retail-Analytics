
import pandas as pd
import numpy as np
import os

# =====================================
# 1. LOAD ALL DATASETS
# =====================================

path = r"E:\PycharmProjects\PythonProject\dataset"

orders = pd.read_csv(os.path.join(path, "orders.csv.csv"))
products = pd.read_csv(os.path.join(path, "Products.csv.csv"))
stores = pd.read_csv(os.path.join(path, "Stores.csv.csv"))
inventory = pd.read_csv(os.path.join(path, "Inventory.csv.csv"))
deliveries = pd.read_csv(os.path.join(path, "Deliveries.csv.csv"))

# Clean column names
for df in [orders, products, stores, inventory, deliveries]:
    df.columns = df.columns.str.strip().str.replace("\ufeff", "", regex=False)

print("ALL DATASETS LOADED SUCCESSFULLY!")

# =====================================
# 2. DATASET INSPECTION
# =====================================

print("\nDATASET SHAPES")
print("Orders:", orders.shape)
print("Products:", products.shape)
print("Stores:", stores.shape)
print("Inventory:", inventory.shape)
print("Deliveries:", deliveries.shape)

print("\nORDERS INFORMATION")
print(orders.info())

# =====================================
# 3. DATA QUALITY CHECK
# =====================================

datasets = {
    "Orders": orders,
    "Products": products,
    "Stores": stores,
    "Inventory": inventory,
    "Deliveries": deliveries
}

for name, df in datasets.items():
    print(f"\n{name} - Missing Values")
    print(df.isnull().sum())

    print(f"{name} - Duplicate Rows")
    print(df.duplicated().sum())

# Remove duplicate complete rows
orders = orders.drop_duplicates()
products = products.drop_duplicates()
stores = stores.drop_duplicates()
inventory = inventory.drop_duplicates()
deliveries = deliveries.drop_duplicates()

# =====================================
# 4. REVENUE AND BUSINESS KPIs
# =====================================

orders["Revenue"] = orders["Quantity"] * orders["UnitPrice"]

total_revenue = orders["Revenue"].sum()
total_orders = orders["OrderID"].nunique()
total_quantity = orders["Quantity"].sum()
average_order_value = orders.groupby("OrderID")["Revenue"].sum().mean()

print("\nRETAILNOVA BUSINESS KPIs")
print("Total Revenue:", round(total_revenue, 2))
print("Total Orders:", total_orders)
print("Total Units Sold:", total_quantity)
print("Average Order Value:", round(average_order_value, 2))

# =====================================
# 5. PRODUCT PERFORMANCE
# =====================================

product_analysis = orders.groupby("ProductID").agg(
    Total_Quantity=("Quantity", "sum"),
    Total_Revenue=("Revenue", "sum")
).reset_index()

# Add product names when the expected columns exist
if {"ProductID", "ProductName"}.issubset(products.columns):
    product_analysis = product_analysis.merge(
        products[["ProductID", "ProductName"]],
        on="ProductID",
        how="left"
    )

product_analysis = product_analysis.sort_values(
    by="Total_Revenue",
    ascending=False
)

print("\nTOP 5 PRODUCTS")
print(product_analysis.head(5).to_string(index=False))

# =====================================
# 6. STORE PERFORMANCE
# =====================================

store_analysis = orders.groupby("StoreID").agg(
    Total_Orders=("OrderID", "nunique"),
    Total_Revenue=("Revenue", "sum"),
    Total_Quantity=("Quantity", "sum")
).reset_index()

# Store analysis works even if store names cannot be joined
if {"StoreID", "StoreName"}.issubset(stores.columns):
    store_analysis = store_analysis.merge(
        stores[["StoreID", "StoreName"]],
        on="StoreID",
        how="left"
    )

print("\nSTORE PERFORMANCE")
print(store_analysis.sort_values(
    "Total_Revenue", ascending=False
).to_string(index=False))

# =====================================
# 7. INVENTORY RISK ANALYSIS
# =====================================

low_stock = inventory[
    inventory["StockQty"] <= inventory["ReorderLevel"]
].copy()

print("\nLOW STOCK ANALYSIS")
print(low_stock.to_string(index=False))
print("Low Stock Records:", len(low_stock))

# =====================================
# 8. DELIVERY PERFORMANCE
# =====================================

deliveries["ExpectedDate"] = pd.to_datetime(
    deliveries["ExpectedDate"], errors="coerce"
)

deliveries["ActualDate"] = pd.to_datetime(
    deliveries["ActualDate"], errors="coerce"
)

deliveries["Days_Late"] = (
    deliveries["ActualDate"] - deliveries["ExpectedDate"]
).dt.days

late_deliveries = deliveries[
    deliveries["Days_Late"] > 0
].copy()

late_percentage = (
    len(late_deliveries) / len(deliveries) * 100
    if len(deliveries) > 0 else 0
)

print("\nDELIVERY PERFORMANCE")
print("Total Deliveries:", len(deliveries))
print("Late Deliveries:", len(late_deliveries))
print("Late Delivery Percentage:", round(late_percentage, 2), "%")

# =====================================
# 9. EXPORT ANALYSIS RESULTS
# =====================================

output_path = os.path.join(path, "analysis_output")
os.makedirs(output_path, exist_ok=True)

product_analysis.to_csv(
    os.path.join(output_path, "product_analysis.csv"),
    index=False
)

store_analysis.to_csv(
    os.path.join(output_path, "store_analysis.csv"),
    index=False
)

low_stock.to_csv(
    os.path.join(output_path, "low_stock_analysis.csv"),
    index=False
)

late_deliveries.to_csv(
    os.path.join(output_path, "late_delivery_analysis.csv"),
    index=False
)

orders.to_csv(
    os.path.join(output_path, "orders_analysis.csv"),
    index=False
)

print("\n=================================")
print("RETAILNOVA PYTHON ANALYSIS DONE!")
print("Analysis files saved in:", output_path)
print("=================================")
