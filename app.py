import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Retail Sales BI Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("data/retail_sales_dataset.csv")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Total Amount"] = pd.to_numeric(df["Total Amount"], errors="coerce")
    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")
    return df.dropna(subset=["Date", "Total Amount", "Quantity"])

df = load_data()

# Dashboard title
st.title("📊 Retail Sales Executive Dashboard")
st.markdown("### Business Performance Overview")
st.caption("Interactive Retail Sales Analysis")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

categories = st.sidebar.multiselect(
    "Product Category",
    options=sorted(df["Product Category"].dropna().unique()),
    default=sorted(df["Product Category"].dropna().unique())
)

genders = st.sidebar.multiselect(
    "Gender",
    options=sorted(df["Gender"].dropna().unique()),
    default=sorted(df["Gender"].dropna().unique())
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

age_min = int(df["Age"].min())
age_max = int(df["Age"].max())

age_range = st.sidebar.slider(
    "Customer Age",
    age_min,
    age_max,
    (age_min, age_max)
)

# Apply filters
filtered_df = df[
    (df["Product Category"].isin(categories)) &
    (df["Gender"].isin(genders)) &
    (df["Age"].between(age_range[0], age_range[1]))
].copy()

if len(date_range) == 2:
    filtered_df = filtered_df[
        filtered_df["Date"].dt.date.between(date_range[0], date_range[1])
    ]

st.divider()

# KPI calculations
total_revenue = filtered_df["Total Amount"].sum()
total_transactions = len(filtered_df)
total_quantity = filtered_df["Quantity"].sum()
average_sale = filtered_df["Total Amount"].mean() if not filtered_df.empty else 0

# KPI Cards
c1, c2, c3, c4 = st.columns(4)

c1.metric("Total Revenue", f"{total_revenue:,.0f}")
c2.metric("Total Transactions", f"{total_transactions:,}")
c3.metric("Total Quantity Sold", f"{total_quantity:,.0f}")
c4.metric("Average Sales Amount", f"{average_sale:,.2f}")

st.divider()

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# Monthly sales trend
st.subheader("1. Monthly Sales Trend")

monthly_sales = (
    filtered_df.set_index("Date")
    .resample("ME")["Total Amount"]
    .sum()
    .reset_index()
)

fig1 = px.line(
    monthly_sales,
    x="Date",
    y="Total Amount",
    markers=True,
    title="Monthly Revenue Trend"
)
st.plotly_chart(fig1, use_container_width=True)

# Category performance
st.subheader("2. Sales by Product Category")

category_sales = (
    filtered_df.groupby("Product Category", as_index=False)
    ["Total Amount"].sum()
)

fig2 = px.bar(
    category_sales,
    x="Product Category",
    y="Total Amount",
    color="Product Category",
    title="Revenue by Product Category"
)
st.plotly_chart(fig2, use_container_width=True)

# Gender analysis
st.subheader("3. Sales by Gender")

gender_sales = (
    filtered_df.groupby("Gender", as_index=False)
    ["Total Amount"].sum()
)

fig3 = px.pie(
    gender_sales,
    names="Gender",
    values="Total Amount",
    title="Revenue Distribution by Gender",
    hole=0.4
)
st.plotly_chart(fig3, use_container_width=True)

# Automated business insights
st.subheader("💡 Automated Business Insights")

best_category = category_sales.loc[
    category_sales["Total Amount"].idxmax(), "Product Category"
]

best_revenue = category_sales["Total Amount"].max()

st.write(
    f"🏆 The best-performing product category is {best_category}, "
    f"with revenue of {best_revenue:,.0f}."
)

st.write(
    f"📈 Total revenue for the selected filters is {total_revenue:,.0f}."
)
st.write(
    f"🛒 The total number of transactions is {total_transactions:,}."
)

# Download filtered data
st.subheader("Download Filtered Data")

csv = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_retail_sales.csv",
    mime="text/csv"
)
