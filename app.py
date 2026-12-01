
import streamlit as st
import pandas as pd
import plotly.express as px

# Page settings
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

    df = df.dropna(subset=["Date", "Total Amount", "Quantity"])

    return df


df = load_data()

# Check dataset
required_columns = [
    "Date", "Total Amount", "Quantity",
    "Age", "Product Category", "Gender"
]

missing_columns = [col for col in required_columns if col not in df.columns]

if missing_columns:
    st.error(f"Missing columns: {', '.join(missing_columns)}")
    st.stop()

if df.empty:
    st.error("The dataset has no valid records.")
    st.stop()

# Dashboard title
st.title("📊 Retail Sales Executive Dashboard")
st.markdown("### Business Performance Overview")
st.caption("Interactive Retail Sales Analysis")

# Sidebar filters
st.sidebar.header("Dashboard Filters")

category_options = sorted(df["Product Category"].dropna().unique().tolist())
gender_options = sorted(df["Gender"].dropna().unique().tolist())

categories = st.sidebar.multiselect(
    "Product Category",
    options=category_options,
    default=category_options
)

genders = st.sidebar.multiselect(
    "Gender",
    options=gender_options,
    default=gender_options
)

min_date = df["Date"].min().date()
max_date = df["Date"].max().date()

date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Age filter
age_values = df["Age"].dropna()

if not age_values.empty:
    age_min = int(age_values.min())
    age_max = int(age_values.max())

    age_range = st.sidebar.slider(
        "Customer Age",
        min_value=age_min,
        max_value=age_max,
        value=(age_min, age_max)
    )
else:
    age_range = None
    st.sidebar.caption("Age filter is unavailable.")

# Apply filters
filtered_df = df[
    (df["Product Category"].isin(categories)) &
    (df["Gender"].isin(genders))
].copy()

if age_range is not None:
    filtered_df = filtered_df[
        filtered_df["Age"].between(age_range[0], age_range[1])
    ]

if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
    filtered_df = filtered_df[
        filtered_df["Date"].dt.date.between(
            date_range[0], date_range[1]
        )
    ]

st.divider()

# KPI calculations
total_revenue = filtered_df["Total Amount"].sum()
total_transactions = len(filtered_df)
total_quantity = filtered_df["Quantity"].sum()

average_sale = (
    filtered_df["Total Amount"].mean()
    if not filtered_df.empty else 0
)

# Overall dataset values for comparison
overall_revenue = df["Total Amount"].sum()
overall_transactions = len(df)
overall_quantity = df["Quantity"].sum()
overall_average = df["Total Amount"].mean()

def calculate_delta(current, overall):
    if overall == 0:
        return 0
    return ((current - overall) / overall) * 100

# KPI Cards
st.subheader("Key Performance Indicators")

c1, c2, c3, c4 = st.columns(4)

c1.metric(
    "Total Revenue",
    f"{total_revenue:,.0f}",
    f"{calculate_delta(total_revenue, overall_revenue):+.1f}%"
)

c2.metric(
    "Total Transactions",
    f"{total_transactions:,}",
    f"{calculate_delta(total_transactions, overall_transactions):+.1f}%"
)

c3.metric(
    "Total Quantity Sold",
    f"{total_quantity:,.0f}",
    f"{calculate_delta(total_quantity, overall_quantity):+.1f}%"
)

c4.metric(
    "Average Sales Amount",
    f"{average_sale:,.2f}",
    f"{calculate_delta(average_sale, overall_average):+.1f}%"
)

st.caption(
    "KPI percentage changes compare the filtered results "
    "with the overall dataset."
)

st.divider()

# Empty data handling
if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.info("Please change your filters to display the dashboard.")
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
    title="Monthly Revenue Trend",
    template="plotly_white"
)

st.plotly_chart(fig1, use_container_width=True)

# Category performance
st.subheader("2. Sales by Product Category")

category_sales = (
    filtered_df.groupby("Product Category", as_index=False)
    ["Total Amount"].sum()
)

if not category_sales.empty:
    fig2 = px.bar(
        category_sales,
        x="Product Category",
        y="Total Amount",
        color="Product Category",
        title="Revenue by Product Category",
        template="plotly_white"
    )

    st.plotly_chart(fig2, use_container_width=True)
else:
    st.info("No category data available.")

# Gender analysis
st.subheader("3. Sales by Gender")

gender_sales = (
    filtered_df.groupby("Gender", as_index=False)
    ["Total Amount"].sum()
)

if not gender_sales.empty:
    fig3 = px.pie(
        gender_sales,
        names="Gender",
        values="Total Amount",
        title="Revenue Distribution by Gender",
        hole=0.4
    )

    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info("No gender data available.")

# Automated business insights
st.subheader("💡 Automated Business Insights")

if not category_sales.empty:
    best_category_row = category_sales.loc[
        category_sales["Total Amount"].idxmax()
    ]

    best_category = best_category_row["Product Category"]
    best_revenue = best_category_row["Total Amount"]

    st.success(
        f"🏆 Best-performing category: {best_category} "
        f"with revenue of {best_revenue:,.2f}."
    )

st.write(
    f"📈 Total revenue for the selected filters: "
    f"{total_revenue:,.2f}"
)

st.write(
    f"🛒 Total transactions: {total_transactions:,}"
)

st.write(
    f"📦 Total quantity sold: {total_quantity:,.0f}"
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

# Footer
st.divider()
st.caption("Retail Sales BI Dashboard | Built with Python and Streamlit")
