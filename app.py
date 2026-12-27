import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# ------------------------------------------------------------
# KONFIGURASI HALAMAN
# ------------------------------------------------------------
st.set_page_config(
    page_title="UrbanMart Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------------------------------------------------
# CSS KUSTOM (TEMA HIJAU TOSKA - SUDAH DIPERBAIKI KONTRASNYA)
# ------------------------------------------------------------
st.markdown("""
<style>
/* Background utama */
.stApp {
    background-color: #f5f7fa;
}

/* Sidebar: latar kebiruan, teks gelap */
[data-testid="stSidebar"] {
    background-color: #e8f0fe;
}
[data-testid="stSidebar"] * {
    color: #1f2937 !important;
}

/* Judul sidebar */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #00695c !important;
}

/* Kartu metric: latar putih, teks gelap */
[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 15px;
    border-radius: 10px;
    border-left: 4px solid #26a69a;
    box-shadow: 0 2px 6px rgba(0,0,0,0.05);
}
[data-testid="stMetric"] * {
    color: #1f2937 !important;
}
[data-testid="stMetricLabel"] {
    color: #6b7280 !important;
    font-size: 0.9rem !important;
}
[data-testid="stMetricValue"] {
    color: #00695c !important;
    font-size: 2rem !important;
}
[data-testid="stMetricDelta"] {
    color: #10b981 !important;
}

/* Judul utama */
h1, h2, h3 {
    color: #00695c;
}
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# LOAD DATA (CACHE agar cepat)
# ------------------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("UrbanMart_Transactions.csv")
    df["TransactionDate"] = pd.to_datetime(df["TransactionDate"])
    df["Bulan"] = df["TransactionDate"].dt.to_period("M").astype(str)
    return df

df = load_data()

# ------------------------------------------------------------
# HEADER BANNER (HIJAU TOSKA)
# ------------------------------------------------------------
st.markdown("""
<div style="background: linear-gradient(90deg, #00695c 0%, #26a69a 100%);
            padding: 25px; border-radius: 12px; margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.1);">
    <h1 style="color: white; margin: 0;">📊 URBANMART ANALYTICS DASHBOARD</h1>
    <p style="color: #e0f2f1; margin: 5px 0 0 0;">
        Aplikasi Web Interaktif Visualisasi Statistik & Tabulasi Data Transaksi
    </p>
</div>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# KPI METRICS (4 Kartu)
# ------------------------------------------------------------
total_trx = len(df)
total_pendapatan = df["TransactionValue"].sum()
rata_rata = df["TransactionValue"].mean()
median_val = df["TransactionValue"].median()
region_teratas = df["Region"].value_counts().idxmax()
region_persen = df["Region"].value_counts(normalize=True).max() * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Transaksi", f"{total_trx:,}")
col2.metric("Total Pendapatan", f"Rp {total_pendapatan/1e9:.2f} M")
col3.metric("Rata-rata Transaksi", f"Rp {rata_rata/1e6:.2f} Jt",
            f"Median: Rp {median_val/1e6:.2f} Jt")
col4.metric("Region Teratas", region_teratas, f"{region_persen:.1f}% transaksi")

st.divider()

# ------------------------------------------------------------
# SIDEBAR MENU
# ------------------------------------------------------------
st.sidebar.header("📊 Menu Navigasi")
kategori_utama = st.sidebar.radio("Kategori", ["Grafik", "Tabulasi"])

if kategori_utama == "Grafik":
    jenis_grafik = st.sidebar.selectbox(
        "Jenis Grafik",
        ["Pie", "Bar", "Line", "Heatmap", "Scatter", "Boxplot"]
    )
else:
    jenis_grafik = st.sidebar.selectbox(
        "Jenis Tabulasi",
        ["Preview Data", "Statistik Deskriptif", "Agregasi Kategori"]
    )

# ------------------------------------------------------------
# PALETTE WARNA KUSTOM
# ------------------------------------------------------------
custom_colors = ["#00695c", "#26a69a", "#e9c46a", "#f4a261", "#e76f51"]

# ------------------------------------------------------------
# KONTEN GRAFIK
# ------------------------------------------------------------
def plot_pie():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.1.1 Komposisi Pendapatan per Kelompok Usia",
        "1.1.2 Proporsi Metode Pembayaran",
        "1.1.3 Proporsi Gender Pelanggan"
    ])
    fig, ax = plt.subplots(figsize=(8, 5))
    if "Usia" in pilihan:
        data = df.groupby("CustomerAgeGroup")["TransactionValue"].sum()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors)
        ax.set_ylabel("")
        ax.set_title("Komposisi Pendapatan per Kelompok Usia", color="#00695c")
        st.pyplot(fig)
        top = data.idxmax()
        st.info(f"💡 **Temuan:** Kelompok usia {top} menyumbang porsi terbesar "
                f"({data.max()/data.sum()*100:.1f}% dari pendapatan).")
    elif "Metode" in pilihan:
        data = df["PaymentMethod"].value_counts()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors)
        ax.set_ylabel("")
        ax.set_title("Proporsi Transaksi per Metode Pembayaran", color="#00695c")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Metode {data.idxmax()} paling sering digunakan "
                f"({data.max()/data.sum()*100:.1f}% transaksi).")
    else:
        data = df["CustomerGender"].value_counts()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors[:2])
        ax.set_ylabel("")
        ax.set_title("Proporsi Gender Pelanggan", color="#00695c")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Pelanggan {data.idxmax()} mendominasi "
                f"({data.max()/data.sum()*100:.1f}%).")

def plot_bar():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.2.1 Jumlah Transaksi per Region",
        "1.2.2 Jumlah Transaksi per Kategori Produk",
        "1.2.3 Total Belanja per Kelompok Usia"
    ])
    fig, ax = plt.subplots(figsize=(9, 5))
    if "Region" in pilihan:
        sns.countplot(data=df, x="Region", ax=ax, palette="viridis",
                      order=df["Region"].value_counts().index)
        ax.set_title("Jumlah Transaksi per Region", color="#00695c")
        plt.xticks(rotation=30)
        st.pyplot(fig)
        top = df["Region"].value_counts().idxmax()
        st.info(f"💡 **Temuan:** Region {top} memiliki jumlah transaksi terbanyak.")
    elif "Kategori Produk" in pilihan:
        sns.countplot(data=df, x="ProductCategory", ax=ax, palette="viridis",
                      order=df["ProductCategory"].value_counts().index)
        ax.set_title("Jumlah Transaksi per Kategori Produk", color="#00695c")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Kategori {df['ProductCategory'].value_counts().idxmax()} "
                "paling sering dibeli.")
    else:
        data = df.groupby("CustomerAgeGroup")["TransactionValue"].sum().sort_values()
        data.plot(kind="bar", ax=ax, color="#26a69a")
        ax.set_title("Total Belanja per Kelompok Usia", color="#00695c")
        plt.xticks(rotation=0)
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Kelompok usia {data.idxmax()} memiliki total belanja terbesar.")

def plot_line():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.3.1 Tren Total Transaksi Bulanan",
        "1.3.2 Tren Jumlah Transaksi Bulanan"
    ])
    fig, ax = plt.subplots(figsize=(11, 5))
    if "Total" in pilihan:
        tren = df.groupby("Bulan")["TransactionValue"].sum() / 1e9
        tren.plot(kind="line", marker="o", ax=ax, color="#00695c", linewidth=2)
        ax.set_title("Tren Total Transaksi Bulanan (Miliar Rp)", color="#00695c")
        ax.set_ylabel("Miliar Rp")
    else:
        tren = df.groupby("Bulan").size()
        tren.plot(kind="line", marker="o", ax=ax, color="#f4a261", linewidth=2)
        ax.set_title("Tren Jumlah Transaksi Bulanan", color="#00695c")
        ax.set_ylabel("Jumlah Transaksi")
    plt.xticks(rotation=45)
    plt.tight_layout()
    st.pyplot(fig)
    st.info("💡 **Temuan:** Tren menunjukkan pola musiman pada periode tertentu.")

def plot_heatmap():
    fig, ax = plt.subplots(figsize=(8, 6))
    df_agg = df.groupby("CustomerID")["TransactionValue"].agg(["count", "sum", "mean"])
    df_agg.columns = ["frekuensi", "total_belanja", "rata2_nilai"]
    corr = df_agg.corr()
    sns.heatmap(corr, annot=True, cmap="YlGnBu", fmt=".2f",
                vmin=-1, vmax=1, ax=ax, square=True)
    ax.set_title("Heatmap Korelasi (Level Pelanggan)", color="#00695c")
    st.pyplot(fig)
    r = corr.loc["frekuensi", "total_belanja"]
    st.info(f"💡 **Temuan:** Korelasi frekuensi vs total belanja = {r:.2f} (kuat positif).")

def plot_scatter():
    fig, ax = plt.subplots(figsize=(9, 5))
    df_agg = df.groupby("CustomerID")["TransactionValue"].agg(["count", "sum"])
    df_agg.columns = ["frekuensi", "total_belanja"]
    sns.regplot(data=df_agg, x="frekuensi", y=df_agg["total_belanja"]/1e6,
                scatter_kws={"alpha": 0.3, "s": 15, "color": "#26a69a"},
                line_kws={"color": "#e76f51"}, ax=ax)
    ax.set_title("Frekuensi vs Total Belanja Pelanggan", color="#00695c")
    ax.set_xlabel("Frekuensi Transaksi")
    ax.set_ylabel("Total Belanja (Juta Rp)")
    st.pyplot(fig)
    st.info("💡 **Temuan:** Semakin sering bertransaksi, semakin besar total belanja.")

def plot_boxplot():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.6.1 Nilai Transaksi per Kategori Produk",
        "1.6.2 Nilai Transaksi per Metode Pembayaran"
    ])
    fig, ax = plt.subplots(figsize=(9, 5))
    if "Produk" in pilihan:
        sns.boxplot(data=df, x="ProductCategory", y=df["TransactionValue"]/1e6,
                    ax=ax, palette="Set2")
        ax.set_title("Distribusi Nilai Transaksi per Kategori Produk", color="#00695c")
    else:
        sns.boxplot(data=df, x="PaymentMethod", y=df["TransactionValue"]/1e6,
                    ax=ax, palette="Set3")
        ax.set_title("Distribusi Nilai Transaksi per Metode Pembayaran", color="#00695c")
    ax.set_ylabel("Nilai Transaksi (Juta Rp)")
    st.pyplot(fig)
    st.info("💡 **Temuan:** Distribusi nilai transaksi relatif seragam antar kategori.")

# ------------------------------------------------------------
# KONTEN TABULASI
# ------------------------------------------------------------
def show_tabulasi():
    pilihan = st.selectbox("Pilihan Tabulasi", [
        "Preview Data Mentah (5 Baris Pertama)",
        "Statistik Deskriptif (Modul 7.3)",
        "Total Belanja per Kategori Produk",
        "Rata-rata Nilai per Metode Pembayaran"
    ])
    if "Preview" in pilihan:
        st.subheader("Preview Data Mentah")
        st.dataframe(df.head())
    elif "Statistik Deskriptif" in pilihan:
        st.subheader("Statistik Deskriptif Variabel Numerik")
        st.dataframe(df.describe().round(2))
        st.subheader("Statistik Deskriptif per Kategori Produk")
        st.dataframe(df.groupby("ProductCategory")["TransactionValue"]
                       .agg(["count", "mean", "median", "std", "min", "max"])
                       .round(0))
    elif "Total Belanja" in pilihan:
        st.subheader("Total Belanja per Kategori Produk")
        tabel = df.groupby("ProductCategory")["TransactionValue"].sum().reset_index()
        tabel["TransactionValue"] = tabel["TransactionValue"].apply(lambda x: f"Rp {x:,.0f}")
        st.dataframe(tabel)
    else:
        st.subheader("Rata-rata Nilai per Metode Pembayaran")
        tabel = df.groupby("PaymentMethod")["TransactionValue"].mean().reset_index()
        tabel["TransactionValue"] = tabel["TransactionValue"].apply(lambda x: f"Rp {x:,.0f}")
        st.dataframe(tabel)

# ------------------------------------------------------------
# RENDER KONTEN UTAMA
# ------------------------------------------------------------
if kategori_utama == "Grafik":
    if jenis_grafik == "Pie":
        plot_pie()
    elif jenis_grafik == "Bar":
        plot_bar()
    elif jenis_grafik == "Line":
        plot_line()
    elif jenis_grafik == "Heatmap":
        plot_heatmap()
    elif jenis_grafik == "Scatter":
        plot_scatter()
    elif jenis_grafik == "Boxplot":
        plot_boxplot()
else:
    show_tabulasi()
