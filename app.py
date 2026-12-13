
import streamlit as st
import pandas as pd

# --------------------------------
# PAGE CONFIGURATION
# --------------------------------

st.set_page_config(
    page_title="CSV Data Cleaner",
    page_icon="📊",
    layout="wide"
)

# --------------------------------
# MINIMAL DASHBOARD DESIGN
# --------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #ffffff;
    color: #20252d;
}

.block-container {
    max-width: 1100px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #20252d !important;
    font-weight: 600 !important;
}

p, label {
    color: #626b78;
}

[data-testid="stMetric"] {
    background: #f7f8fa;
    border: 1px solid #e8eaed;
    padding: 18px;
    border-radius: 12px;
}

.stButton > button,
.stDownloadButton > button {
    background-color: #20252d;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
    font-weight: 500;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background-color: #414b59;
    color: white;
}

[data-testid="stFileUploader"] {
    background: #fafafa;
    border: 1px dashed #cbd0d7;
    border-radius: 12px;
    padding: 15px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #e8eaed;
    border-radius: 10px;
}

hr {
    border-color: #e8eaed;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------
# DASHBOARD HEADER
# --------------------------------

st.markdown("""
<div style="margin-bottom: 8px;">
    <span style="
        color: #737b86;
        font-size: 12px;
        letter-spacing: 2px;
        font-weight: 600;">
        DATACLEAN / WORKSPACE
    </span>
</div>

<h1 style="
    color: #20252d;
    font-size: 36px;
    margin-bottom: 5px;">
    CSV Data Cleaner
</h1>

<p style="
    color: #737b86;
    font-size: 16px;
    margin-top: 0;">
    Clean, organize and analyze your sales data in seconds.
</p>

<hr style="margin-top: 25px; margin-bottom: 30px;">
""", unsafe_allow_html=True)

# --------------------------------
# CSV FILE UPLOAD
# --------------------------------

st.subheader("Upload your data")

uploaded_file = st.file_uploader(
    "Choose your sales CSV file",
    type=["csv"]
)

if uploaded_file is not None:

    try:
        # Read CSV
        df = pd.read_csv(uploaded_file)

        # Clean column names
        df.columns = df.columns.str.strip()

        st.subheader("Original Data")
        st.dataframe(df, use_container_width=True)

        if st.button("Clean CSV", type="primary"):

            original_count = len(df)

            # Check required columns
            required_columns = [
                "Product",
                "Quantity",
                "Price"
            ]

            if not all(
                column in df.columns
                for column in required_columns
            ):

                st.error(
                    "Your CSV must contain Product, Quantity and Price columns."
                )

            else:

                # --------------------------------
                # DATA CLEANING
                # --------------------------------

                cleaned_df = df.copy()

                # Remove extra spaces from product names
                cleaned_df["Product"] = (
                    cleaned_df["Product"]
                    .astype("string")
                    .str.strip()
                )

                # Remove completely empty rows
                cleaned_df = cleaned_df.dropna(how="all")

                # Remove rows with missing required values
                cleaned_df = cleaned_df.dropna(
                    subset=required_columns
                )

                # Convert Quantity and Price into numbers
                cleaned_df["Quantity"] = pd.to_numeric(
                    cleaned_df["Quantity"],
                    errors="coerce"
                )

                cleaned_df["Price"] = pd.to_numeric(
                    cleaned_df["Price"],
                    errors="coerce"
                )

                # Remove invalid numeric values
                cleaned_df = cleaned_df.dropna(
                    subset=["Quantity", "Price"]
                )

                # Remove blank product names
                cleaned_df = cleaned_df[
                    cleaned_df["Product"] != ""
                ]

                # Remove duplicate records
                cleaned_df = cleaned_df.drop_duplicates()

                # --------------------------------
                # CALCULATE SALES
                # --------------------------------

                cleaned_count = len(cleaned_df)

                rows_removed = (
                    original_count - cleaned_count
                )

                total_quantity = (
                    cleaned_df["Quantity"].sum()
                )

                cleaned_df["Revenue"] = (
                    cleaned_df["Quantity"]
                    * cleaned_df["Price"]
                )

                total_revenue = (
                    cleaned_df["Revenue"].sum()
                )

                # --------------------------------
                # SUCCESS MESSAGE
                # --------------------------------

                st.success(
                    "Your CSV file has been cleaned successfully!"
                )

                # --------------------------------
                # CLEANED DATA
                # --------------------------------

                st.subheader("Cleaned Data")

                st.dataframe(
                    cleaned_df,
                    use_container_width=True
                )

                # --------------------------------
                # SALES ANALYTICS
                # --------------------------------

                st.divider()

                st.subheader("Sales Analytics")

                product_revenue = (
                    cleaned_df
                    .groupby("Product")["Revenue"]
                    .sum()
                    .sort_values(ascending=False)
                )

                st.bar_chart(product_revenue)

                # --------------------------------
                # SALES SUMMARY
                # --------------------------------

                st.divider()

                st.subheader("Sales Summary")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Original Records",
                    original_count
                )

                col2.metric(
                    "Clean Records",
                    cleaned_count
                )

                col3.metric(
                    "Rows Removed",
                    rows_removed
                )

                col4, col5 = st.columns(2)

                col4.metric(
                    "Total Quantity Sold",
                    f"{total_quantity:,.0f}"
                )

                col5.metric(
                    "Total Revenue",
                    f"₹{total_revenue:,.2f}"
                )

                # --------------------------------
                # DOWNLOAD CLEANED CSV
                # --------------------------------

                st.divider()

                st.subheader("Download Your Files")

                download_df = cleaned_df.drop(
                    columns=["Revenue"]
                )

                csv_data = download_df.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    label="Download Cleaned CSV",
                    data=csv_data,
                    file_name="cleaned_sales.csv",
                    mime="text/csv"
                )

                # --------------------------------
                # GENERATE SALES REPORT
                # --------------------------------

                report = f"""
SALES SUMMARY REPORT
====================

Original records: {original_count}
Clean records: {cleaned_count}
Rows removed: {rows_removed}

Total quantity sold: {total_quantity:,.0f}

Total revenue: Rs. {total_revenue:,.2f}

Product-wise revenue:
"""

                for product, revenue in product_revenue.items():
                    report += (
                        f"\n{product}: Rs. {revenue:,.2f}"
                    )

                st.download_button(
                    label="Download Sales Report",
                    data=report,
                    file_name="sales_report.txt",
                    mime="text/plain"
                )

    except Exception as error:

        st.error(
            f"Something went wrong: {error}"
        )

else:

    st.info(
        "Please upload a CSV file to begin cleaning your data."
    )
