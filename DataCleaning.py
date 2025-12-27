import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Clean Your Data", layout="wide", page_icon="🧹")

st.title("🧹 Clean Your Data")
st.write("Upload a **CSV or Excel** file and clean your data easily")

# -----------------------------
# File upload
# -----------------------------
uploaded_file = st.file_uploader("📁 Upload Your File", type=["csv", "xlsx"])

if uploaded_file is not None:
    try:
        if uploaded_file.name.endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        # convert boolean columns to string (safe display)
        bool_cols = df.select_dtypes(include=['bool']).columns
        df[bool_cols] = df[bool_cols].astype(str)

    except Exception as e:
        st.error("❌ Could not read the file")
        st.exception(e)
        st.stop()

    # keep a working copy
    if "clean_df" not in st.session_state:
        st.session_state.clean_df = df.copy()

    st.success("✅ File Uploaded Successfully")

    # -----------------------------
    # Preview
    # -----------------------------
    st.write("**👀 Data Preview**")
    st.dataframe(st.session_state.clean_df.head())

    # -----------------------------
    # Data Quality Info
    # -----------------------------
    st.write("**📊 Data Quality Summary**")
    st.write("Number Of Rows: ", df.shape[0])
    st.write("Number Of Columns: ", df.shape[1])
    st.write("Total Missing Values:", st.session_state.clean_df.isnull().sum().sum())
    st.write("Duplicate Records:", st.session_state.clean_df.duplicated().sum())

    st.write("**Missing Values Per Column**")
    st.dataframe(st.session_state.clean_df.isnull().sum())

    # -----------------------------
    # Cleaning Buttons
    # -----------------------------
    st.write("**🧼 Cleaning Options**")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("❌ Remove Missing Rows"):
            st.session_state.clean_df = st.session_state.clean_df.dropna()
            st.success("Rows with missing values removed")

    with col2:
        if st.button("🩹 Fill Missing Values"):
            df_temp = st.session_state.clean_df.copy()
            for col in df_temp.columns:
                if df_temp[col].dtype == 'object':
                    df_temp[col] = df_temp[col].fillna("Unknown")
                else:
                    df_temp[col] = df_temp[col].fillna(df_temp[col].mean())
            st.session_state.clean_df = df_temp
            st.success("Missing values filled (mean / 'Unknown')")

    with col3:
        if st.button("🗑️ Remove Duplicates"):
            st.session_state.clean_df = st.session_state.clean_df.drop_duplicates()
            st.success("Duplicate records removed")

    # -----------------------------
    # Cleaned Preview
    # -----------------------------
    st.write("**✅ Cleaned Data Preview**")
    st.dataframe(st.session_state.clean_df.head())

    # -----------------------------
    # Download cleaned file
    # -----------------------------
    st.write("**⬇️ Download Cleaned File**")

    def to_csv(df):
        return df.to_csv(index=False).encode('utf-8')

    st.download_button(
        label="Download Cleaned CSV",
        data=to_csv(st.session_state.clean_df),
        file_name="cleaned_data.csv",
        mime="text/csv"
    )

else:
    st.info("Please upload a CSV or Excel file to begin.")