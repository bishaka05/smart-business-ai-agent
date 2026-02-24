import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(page_title="Smart Business AI Agent", layout="wide")
st.title("🏢 Smart Business AI Agent")

# -------------------------------
# Load Dataset
# -------------------------------
@st.cache_data
def load_data():
    file_name = "Sample - Superstore.csv"
    
    if not os.path.exists(file_name):
        st.error(f"File '{file_name}' not found in project folder.")
        st.stop()
        
    df = pd.read_csv(file_name, encoding="latin1")
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])
    return df

df = load_data()

# -------------------------------
# SIDEBAR FILTERS
# -------------------------------
st.sidebar.subheader("🔍 Filters")

selected_region = st.sidebar.multiselect(
    "Select Region",
    df["Region"].unique(),
    default=df["Region"].unique()
)

selected_category = st.sidebar.multiselect(
    "Select Category",
    df["Category"].unique(),
    default=df["Category"].unique()
)

# -------------------------------
# DATE FILTER (100% Safe)
# -------------------------------

# 1. Convert Order Date to pure date (ignore time)
df["Order_Date_only"] = df["Order Date"].dt.date

# 2. Sidebar date input
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(df["Order Date"].min().date(), df["Order Date"].max().date())
)

# 3. Ensure start_date and end_date are Python date objects
if isinstance(date_range, tuple) or isinstance(date_range, list):
    if len(date_range) == 2:
        start_date = date_range[0]
        end_date = date_range[1]
    else:
        start_date = end_date = date_range[0]
else:
    start_date = end_date = date_range

# 4. Apply filters safely
filtered_df = df[
    (df["Region"].isin(selected_region)) &
    (df["Category"].isin(selected_category)) &
    (df["Order_Date_only"] >= start_date) &
    (df["Order_Date_only"] <= end_date)
]

# -------------------------------
# Sidebar Menu
# -------------------------------
menu = st.sidebar.selectbox(
    "📌 Select Section",
    ["Dashboard", "Analytics", "AI Agent"]
)

# ==================================================
# DASHBOARD
# ==================================================
if menu == "Dashboard":
    
    st.subheader("📊 Business Overview")

    total_sales = filtered_df["Sales"].sum()
    total_profit = filtered_df["Profit"].sum()
    total_orders = filtered_df["Order ID"].nunique()
    total_customers = filtered_df["Customer ID"].nunique()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Sales", f"${total_sales:,.2f}")
    col2.metric("Total Profit", f"${total_profit:,.2f}")
    col3.metric("Total Orders", total_orders)
    col4.metric("Total Customers", total_customers)

    st.markdown("---")

    st.subheader("📈 Sales Trend Over Time")
    sales_trend = filtered_df.groupby("Order Date")["Sales"].sum()
    st.line_chart(sales_trend)

# ==================================================
# ANALYTICS
# ==================================================
elif menu == "Analytics":

    st.subheader("📦 Top 10 Products by Sales")
    top_products = (
        filtered_df.groupby("Product Name")["Sales"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )
    st.dataframe(top_products)

    st.markdown("---")

    st.subheader("🌍 Sales by Region")
    region_sales = filtered_df.groupby("Region")["Sales"].sum()
    fig1, ax1 = plt.subplots()
    region_sales.plot(kind="bar", ax=ax1)
    st.pyplot(fig1)

    st.markdown("---")

    st.subheader("📂 Profit by Category")
    category_profit = filtered_df.groupby("Category")["Profit"].sum()
    fig2, ax2 = plt.subplots()
    category_profit.plot(kind="bar", ax=ax2)
    st.pyplot(fig2)

    st.markdown("---")

    st.subheader("⚠ Loss Making Products")
    loss_products = filtered_df[filtered_df["Profit"] < 0]
    st.dataframe(loss_products[["Product Name", "Sales", "Profit"]])

    st.markdown("---")

    # ==============================
    # LOW STOCK SECTION
    # ==============================
    st.markdown("---")
    st.subheader("📦 Low Stock Products (Quantity Highlighted)")

    stock_data = (
        filtered_df.groupby("Product Name")["Quantity"]
        .sum()
        .reset_index()
        .sort_values(by="Quantity")
    )

    LOW_STOCK_THRESHOLD = 30

    # Only highlight Quantity column
    def highlight_quantity(val):
        if val < LOW_STOCK_THRESHOLD:
            return "background-color: yellow"
        return ""

    styled_stock = stock_data.style.applymap(
        highlight_quantity,
        subset=["Quantity"]
    )

    st.dataframe(styled_stock, use_container_width=True)

    low_stock_items = stock_data[stock_data["Quantity"] < LOW_STOCK_THRESHOLD]

    if not low_stock_items.empty:
        st.warning(f"⚠ {len(low_stock_items)} products are low in stock! Consider restocking.")    
    
# ==================================================
# SMART AI AGENT
# ==================================================
elif menu == "AI Agent":

    st.subheader("🤖 Smart Business AI")
    question = st.text_input("Ask anything about your business")

    if question:
        q = question.lower()

        # TOTAL PROFIT
        if "profit" in q and "total" in q or "overall profit" in q or "how much profit" in q:
            profit = filtered_df["Profit"].sum()
            st.success(f"Total Profit is ${profit:,.2f}")

        # TOTAL SALES
        elif "sales" in q and "total" in q or "overall sales" in q or "how much sales" in q:
            sales = filtered_df["Sales"].sum()
            st.success(f"Total Sales is ${sales:,.2f}")

        # TOP PRODUCT
        elif "top" in q and "product" in q or "most selling product" in q:
            top = filtered_df.groupby("Product Name")["Sales"].sum().idxmax()
            st.success(f"Top Selling Product: {top}")

        # BEST CATEGORY
        elif "best category" in q or "highest profit category" in q or ("category" in q and "profit" in q):
            best_cat = filtered_df.groupby("Category")["Profit"].sum().idxmax()
            st.success(f"Most Profitable Category: {best_cat}")

        # LOSS PRODUCTS
        elif "loss" in q:
            loss = filtered_df[filtered_df["Profit"] < 0]
            if not loss.empty:
                st.write(loss[["Product Name", "Profit"]])
            else:
                st.success("No products are in loss 🎉")

        # REGION PERFORMANCE
        elif "region" in q:
            region_sales = filtered_df.groupby("Region")["Sales"].sum()
            st.write(region_sales)

        # STATE PERFORMANCE
        elif "state" in q:
            state_profit = filtered_df.groupby("State")["Profit"].sum()
            st.write(state_profit.sort_values(ascending=False).head(10))

        # DISCOUNT ANALYSIS
        elif "discount" in q:
            discount_profit = filtered_df.groupby("Discount")["Profit"].mean()
            st.write(discount_profit)

        # BUSINESS IMPROVEMENT SUGGESTION
        elif "improve" in q or "suggestion" in q or "how to increase profit" in q:
            low_profit_cat = filtered_df.groupby("Category")["Profit"].sum().idxmin()
            st.warning(f"Focus on improving {low_profit_cat} category to increase profit.")

        else:
            st.info("Try asking about sales, profit, top products, loss, region, state, discount, or improvement suggestions.")