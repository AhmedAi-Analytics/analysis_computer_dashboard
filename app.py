
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Computer Shop Sales Dashboard",
    page_icon="💻",
    layout="wide"
)

st.title("💻 Computer Shop Sales Dashboard")
st.markdown(
    "Interactive Sales Analysis Dashboard | "
    "**Python, Pandas, Matplotlib & Seaborn**"
)

sns.set_theme(style="whitegrid")

# ==========================================
# 2. LOAD AND CLEAN DATA
# ==========================================

@st.cache_data
def load_data(file):
    df = pd.read_csv(file)

    # Remove duplicate records
    df = df.drop_duplicates().reset_index(drop=True)

    # Convert date column
    df["Order Date"] = pd.to_datetime(
        df["Order Date"],
        dayfirst=True,
        errors="coerce"
    )

    # Extract date information
    df["Month"] = df["Order Date"].dt.month
    df["Month_Name"] = df["Order Date"].dt.strftime("%b")

    # Convert numeric columns
    numeric_columns = ["Price", "Qty", "Amount", "Profit 10%"]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


# ==========================================
# 3. DATA SOURCE
# ==========================================

st.sidebar.header("📂 Data Source")

uploaded_file = st.sidebar.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

try:
    if uploaded_file is not None:
        df = load_data(uploaded_file)
    else:
        df = load_data("computer shop.csv")

except FileNotFoundError:
    st.error(
        "CSV file not found. Please keep computer shop.csv "
        "in the same folder as app.py or upload it."
    )
    st.stop()

except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()


# Check required columns
required_columns = [
    "Year", "Region", "Category", "Product",
    "Amount", "Profit 10%", "Qty",
    "Price", "Order Date"
]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    st.error(f"Missing required columns: {missing_columns}")
    st.stop()


# ==========================================
# 4. SIDEBAR FILTERS
# ==========================================

st.sidebar.divider()
st.sidebar.header("🔍 Dashboard Filters")

years = sorted(df["Year"].dropna().unique().tolist())

regions = sorted(df["Region"].dropna().unique().tolist())

categories = sorted(df["Category"].dropna().unique().tolist())

products = sorted(df["Product"].dropna().unique().tolist())

selected_years = st.sidebar.multiselect(
    "Select Year",
    years,
    default=years
)

selected_regions = st.sidebar.multiselect(
    "Select Region",
    regions,
    default=regions
)

selected_categories = st.sidebar.multiselect(
    "Select Category",
    categories,
    default=categories
)

selected_products = st.sidebar.multiselect(
    "Select Product",
    products,
    default=products
)

# Apply filters
filtered_df = df[
    (df["Year"].isin(selected_years)) &
    (df["Region"].isin(selected_regions)) &
    (df["Category"].isin(selected_categories)) &
    (df["Product"].isin(selected_products))
].copy()

if filtered_df.empty:
    st.warning("No data available for selected filters.")
    st.stop()


# ==========================================
# 5. DATA OVERVIEW
# ==========================================

st.subheader("📋 Dataset Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Records", f"{len(df):,}")
col2.metric("Unique Records", f"{len(df):,}")
col3.metric("Filtered Records", f"{len(filtered_df):,}")

st.divider()


# ==========================================
# 6. KEY PERFORMANCE INDICATORS
# ==========================================

st.subheader("📊 Key Performance Indicators")

total_revenue = filtered_df["Amount"].sum()

total_profit = filtered_df["Profit 10%"].sum()

total_quantity = filtered_df["Qty"].sum()

total_orders = len(filtered_df)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Revenue",
    f"{total_revenue:,.0f}"
)

col2.metric(
    "Total Profit",
    f"{total_profit:,.2f}"
)

col3.metric(
    "Units Sold",
    f"{total_quantity:,.0f}"
)

col4.metric(
    "Total Records",
    f"{total_orders:,}"
)

st.divider()


# ==========================================
# 7. REVENUE BY CATEGORY
# ==========================================

st.subheader("📈 Sales Performance Analysis")

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Revenue by Category**")

    cat_data = (
        filtered_df.groupby("Category")["Amount"]
        .sum()
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.barh(cat_data.index, cat_data.values)

    ax.set_xlabel("Revenue")
    ax.set_ylabel("Category")
    ax.set_title("Revenue by Category")

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# 8. REVENUE BY REGION
# ==========================================

with col2:
    st.markdown("**Revenue by Region**")

    reg_data = (
        filtered_df.groupby("Region")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(reg_data.index, reg_data.values)

    ax.set_ylabel("Revenue")
    ax.set_title("Revenue by Region")

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# 9. REVENUE BY PRODUCT
# ==========================================

col1, col2 = st.columns(2)

with col1:
    st.markdown("**Top Revenue Generating Products**")

    prod_data = (
        filtered_df.groupby("Product")["Amount"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .sort_values()
    )

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.barh(prod_data.index, prod_data.values)

    ax.set_xlabel("Revenue")
    ax.set_title("Top 10 Products by Revenue")

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


# ==========================================
# 10. MONTHLY REVENUE TREND
# ==========================================

with col2:
    st.markdown("**Monthly Revenue Trend**")

    monthly_data = (
        filtered_df.dropna(subset=["Order Date"])
        .groupby("Month")["Amount"]
        .sum()
        .reindex(range(1, 13), fill_value=0)
    )

    month_labels = [
        "Jan", "Feb", "Mar", "Apr",
        "May", "Jun", "Jul", "Aug",
        "Sep", "Oct", "Nov", "Dec"
    ]

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        month_labels,
        monthly_data.values,
        marker="o",
        linewidth=2
    )

    ax.set_ylabel("Revenue")
    ax.set_xlabel("Month")
    ax.set_title("Monthly Revenue Trend")

    plt.tight_layout()
    st.pyplot(fig)
    plt.close(fig)


st.divider()


# ==========================================
# 11. STATISTICAL SUMMARY
# ==========================================

st.subheader("📊 Statistical Summary")

summary = filtered_df[
    ["Price", "Qty", "Amount", "Profit 10%"]
].describe().round(2)

st.dataframe(
    summary,
    use_container_width=True
)


# ==========================================
# 12. FILTERED DATA TABLE
# ==========================================

st.subheader("📁 Filtered Sales Records")

st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True
)

# Download filtered CSV
csv_data = filtered_df.to_csv(index=False).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered CSV",
    data=csv_data,
    file_name="computer_shop_filtered_data.csv",
    mime="text/csv"
)


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="text-align:center; color:gray;">
        Computer Shop Sales Dashboard |
        Built with Python & Streamlit
    </div>
    """,
    unsafe_allow_html=True
)
