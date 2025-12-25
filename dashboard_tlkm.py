import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Financial Dashboard TLKM", layout="wide")

# --- 1. DATA LOADING & CLEANING FUNCTION ---
@st.cache_data
def load_data():
    # Load data
    try:
        df = pd.read_csv("PT Telkom Indonesia (Persero) Tbk (TLKM).csv")
    except FileNotFoundError:
        st.error("File CSV tidak ditemukan. Pastikan file berada di folder yang sama.")
        return None

    # Step A: Fill Missing Categories (Forward Fill)
    # The CSV has merged cells for Categories, so we fill the NaN values down
    df['Kategori'] = df['Kategori'].ffill()

    # Step B: Normalize Column Names
    # Remove extra spaces in column names like "2022  (Miliar)"
    df.columns = df.columns.str.replace(r'\s+', ' ', regex=True)

    # Step C: Reshape Data (Wide to Long Format)
    # Interactive plots work best with "Long" data format
    id_vars = ['Kategori', 'Akun']
    year_cols = [c for c in df.columns if c not in id_vars]
    
    df_melted = pd.melt(df, id_vars=id_vars, value_vars=year_cols, 
                        var_name='Tahun_Label', value_name='Nilai_Str')

    # Step D: Data Type Conversion
    # Clean currency strings: "Rp143,210" -> 143210.0
    df_melted['Nilai'] = df_melted['Nilai_Str'].astype(str).str.replace('Rp', '').str.replace(',', '').astype(float)
    
    # Extract just the year number: "2021 (Miliar)" -> 2021
    df_melted['Tahun'] = df_melted['Tahun_Label'].str.extract(r'(\d+)').astype(int)

    return df_melted

# Load the data
df = load_data()

if df is not None:
    # --- DASHBOARD HEADER ---
    st.title("Dashboard Laporan Keuangan")
    st.markdown("### PT Telkom Indonesia (Persero) Tbk (TLKM)")
    st.markdown("---")

    # --- SIDEBAR FILTERS ---
    st.sidebar.header("Filter Data")
    
    # Filter 1: Select Category
    kategori_list = df['Kategori'].unique()
    selected_kategori = st.sidebar.selectbox("Pilih Kategori Laporan:", kategori_list)
    
    # Filter Data based on Category
    df_filtered_cat = df[df['Kategori'] == selected_kategori]
    
    # Filter 2: Select Specific Accounts (Multi-select)
    akun_list = df_filtered_cat['Akun'].unique()
    selected_akun = st.sidebar.multiselect("Pilih Akun (Bisa lebih dari satu):", akun_list, default=akun_list)

    # Final Filtered DataFrame
    df_final = df_filtered_cat[df_filtered_cat['Akun'].isin(selected_akun)]

    # --- MAIN CONTENT ---

    # Row 1: KPI Metrics (Comparison 2024 vs 2023)
    st.subheader("Highlight Kinerja (YoY 2024 vs 2023)")
    
    # Create columns for metrics
    cols = st.columns(len(selected_akun))
    
    # Loop through selected accounts to show metrics
    for i, akun in enumerate(selected_akun):
        # Get data for this specific account
        data_akun = df_final[df_final['Akun'] == akun]
        
        # Get values for 2024 and 2023
        val_2024 = data_akun[data_akun['Tahun'] == 2024]['Nilai'].sum()
        val_2023 = data_akun[data_akun['Tahun'] == 2023]['Nilai'].sum()
        
        delta = val_2024 - val_2023
        delta_percent = (delta / val_2023) * 100 if val_2023 != 0 else 0
        
        # Display Metric in a card style
        # Only show first 3 to prevent clutter if many selected
        if i < 4: 
            with cols[i % 4]:
                st.metric(
                    label=akun,
                    value=f"Rp {val_2024:,.0f} M",
                    delta=f"{delta_percent:.2f}% YoY"
                )

    st.markdown("---")

    # Row 2: Charts
    st.subheader(f"Tren {selected_kategori} (2021-2024)")
    # Line Chart for Trend Analysis
    fig_line = px.line(
        df_final,
        x="Tahun",
        y="Nilai",
        color="Akun",
        markers=True,
        title="Pergerakan Nilai Akun per Tahun",
        labels={"Nilai": "Nilai (Miliar IDR)", "Tahun": "Tahun"}
    )
    fig_line.update_layout(xaxis=dict(tickmode='linear'), hovermode="x unified")
    st.plotly_chart(fig_line, use_container_width=True)

    # Tabs for each year with Donut Chart
    st.subheader("Komposisi per Tahun")
    tab1, tab2, tab3, tab4 = st.tabs(["2021", "2022", "2023", "2024"])

    with tab1:
        df_year = df_final[df_final['Tahun'] == 2021]
        fig_donut = px.pie(
            df_year,
            names="Akun",
            values="Nilai",
            title="Komposisi 2021",
            hole=0.4
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with tab2:
        df_year = df_final[df_final['Tahun'] == 2022]
        fig_donut = px.pie(
            df_year,
            names="Akun",
            values="Nilai",
            title="Komposisi 2022",
            hole=0.4
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with tab3:
        df_year = df_final[df_final['Tahun'] == 2023]
        fig_donut = px.pie(
            df_year,
            names="Akun",
            values="Nilai",
            title="Komposisi 2023",
            hole=0.4
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with tab4:
        df_year = df_final[df_final['Tahun'] == 2024]
        fig_donut = px.pie(
            df_year,
            names="Akun",
            values="Nilai",
            title="Komposisi 2024",
            hole=0.4
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    # --- RAW DATA TABLE ---
    with st.expander("Lihat Data Mentah (Tabel)"):
        # Pivot back to wide format for easier reading in table
        df_display = df_final.pivot(index=['Kategori', 'Akun'], columns='Tahun', values='Nilai').reset_index()
        # Formatting columns to have separators
        st.dataframe(df_display.style.format("{:,.0f}", subset=[2021, 2022, 2023, 2024]))