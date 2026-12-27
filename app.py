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
# CSS KUSTOM: TEMA GELAP ELEGAN (CHARCOAL + EMERALD)
# ------------------------------------------------------------
st.markdown("""
<style>
/* Background utama: abu-abu gelap lembut (bukan navy/coklat) */
.stApp {
    background-color: #111827;
    color: #f9fafb;
}

/* Sidebar: sedikit lebih terang dari background utama */
[data-testid="stSidebar"] {
    background-color: #1f2937;
    border-right: 1px solid #374151;
}
[data-testid="stSidebar"] * {
    color: #f9fafb !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #10b981 !important;
}

/* Teks umum */
html, body, [class*="css"] {
    color: #f9fafb;
}

/* Dropdown & input: latar gelap, teks terang */
div[data-baseweb="select"] > div {
    background-color: #1f2937 !important;
    border: 1px solid #374151 !important;
    color: #f9fafb !important;
}
div[data-baseweb="select"] * {
    color: #f9fafb !important;
}
ul[role="listbox"] {
    background-color: #1f2937 !important;
}
ul[role="listbox"] li {
    color: #f9fafb !important;
}
ul[role="listbox"] li:hover {
    background-color: #374151 !important;
}

/* Radio button */
[data-testid="stRadio"] label {
    color: #f9fafb !important;
}

/* Kartu metric: latar lebih gelap, aksen emerald */
[data-testid="stMetric"] {
    background-color: #1f2937;
    padding: 15px;
    border-radius: 10px;
    border-left: 4px solid #10b981;
    box-shadow: 0 4px 10px rgba(0,0,0,0.3);
}
[data-testid="stMetricLabel"] {
    color: #9ca3af !important;
    font-size: 0.9rem !important;
}
[data-testid="stMetricValue"] {
    color: #f9fafb !important;
    font-size: 2rem !important;
}
[data-testid="stMetricDelta"] {
    color: #10b981 !important;
}

/* Info box (kotak insight) */
[data-testid="stAlert"] {
    background-color: #1f2937 !important;
    color: #f9fafb !important;
    border: 1px solid #10b981 !important;
}
[data-testid="stAlert"] * {
    color: #f9fafb !important;
}

/* Divider */
hr {
    border-color: #374151;
}

/* Judul utama */
h1, h2, h3 {
    color: #f9fafb;
}

/* DataFrame / tabel */
[data-testid="stDataFrame"] {
    background-color: #1f2937;
    color: #f9fafb;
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
# HEADER BANNER (EMERALD GELAP)
# ------------------------------------------------------------
st.markdown("""
<div style="background: linear-gradient(90deg, #064e3b 0%, #10b981 100%);
            padding: 25px; border-radius: 12px; margin-bottom: 20px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);">
    <h1 style="color: #f9fafb; margin: 0;">📊 URBANMART ANALYTICS DASHBOARD</h1>
    <p style="color: #d1fae5; margin: 5px 0 0 0;">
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
# PALETTE WARNA KUSTOM (EMERALD + WARM)
# ------------------------------------------------------------
custom_colors = ["#10b981", "#34d399", "#fbbf24", "#f59e0b", "#f97316"]

# ------------------------------------------------------------
# KONTEN GRAFIK
# ------------------------------------------------------------
def plot_pie():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.1.1 Komposisi Pendapatan per Kelompok Usia",
        "1.1.2 Proporsi Metode Pembayaran",
        "1.1.3 Proporsi Gender Pelanggan"
    ])
    fig, ax = plt.subplots(figsize=(8, 5), facecolor="#1f2937")
    if "Usia" in pilihan:
        data = df.groupby("CustomerAgeGroup")["TransactionValue"].sum()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors,
                      textprops={'color': '#f9fafb'})
        ax.set_ylabel("")
        ax.set_title("Komposisi Pendapatan per Kelompok Usia",
                     color="#f9fafb")
        st.pyplot(fig)
        top = data.idxmax()
        st.info(f"💡 **Temuan:** Kelompok usia {top} menyumbang porsi terbesar "
                f"({data.max()/data.sum()*100:.1f}% dari pendapatan).")
    elif "Metode" in pilihan:
        data = df["PaymentMethod"].value_counts()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors,
                      textprops={'color': '#f9fafb'})
        ax.set_ylabel("")
        ax.set_title("Proporsi Transaksi per Metode Pembayaran",
                     color="#f9fafb")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Metode {data.idxmax()} paling sering digunakan "
                f"({data.max()/data.sum()*100:.1f}% transaksi).")
    else:
        data = df["CustomerGender"].value_counts()
        data.plot.pie(autopct="%1.1f%%", ax=ax, startangle=90,
                      colors=custom_colors[:2],
                      textprops={'color': '#f9fafb'})
        ax.set_ylabel("")
        ax.set_title("Proporsi Gender Pelanggan", color="#f9fafb")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Pelanggan {data.idxmax()} mendominasi "
                f"({data.max()/data.sum()*100:.1f}%).")

def plot_bar():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.2.1 Jumlah Transaksi per Region",
        "1.2.2 Jumlah Transaksi per Kategori Produk",
        "1.2.3 Total Belanja per Kelompok Usia"
    ])
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#1f2937")
    ax.set_facecolor("#1f2937")
    if "Region" in pilihan:
        sns.countplot(data=df, x="Region", ax=ax, palette="viridis",
                      order=df["Region"].value_counts().index)
        ax.set_title("Jumlah Transaksi per Region", color="#f9fafb")
        plt.xticks(rotation=30, color="#f9fafb")
        plt.yticks(color="#f9fafb")
        st.pyplot(fig)
        top = df["Region"].value_counts().idxmax()
        st.info(f"💡 **Temuan:** Region {top} memiliki jumlah transaksi terbanyak.")
    elif "Kategori Produk" in pilihan:
        sns.countplot(data=df, x="ProductCategory", ax=ax, palette="viridis",
                      order=df["ProductCategory"].value_counts().index)
        ax.set_title("Jumlah Transaksi per Kategori Produk", color="#f9fafb")
        plt.xticks(color="#f9fafb")
        plt.yticks(color="#f9fafb")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Kategori {df['ProductCategory'].value_counts().idxmax()} "
                "paling sering dibeli.")
    else:
        data = df.groupby("CustomerAgeGroup")["TransactionValue"].sum().sort_values()
        data.plot(kind="bar", ax=ax, color="#10b981")
        ax.set_title("Total Belanja per Kelompok Usia", color="#f9fafb")
        plt.xticks(rotation=0, color="#f9fafb")
        plt.yticks(color="#f9fafb")
        st.pyplot(fig)
        st.info(f"💡 **Temuan:** Kelompok usia {data.idxmax()} memiliki total belanja terbesar.")

def plot_line():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.3.1 Tren Total Transaksi Bulanan",
        "1.3.2 Tren Jumlah Transaksi Bulanan"
    ])
    fig, ax = plt.subplots(figsize=(11, 5), facecolor="#1f2937")
    ax.set_facecolor("#1f2937")
    if "Total" in pilihan:
        tren = df.groupby("Bulan")["TransactionValue"].sum() / 1e9
        tren.plot(kind="line", marker="o", ax=ax, color="#10b981", linewidth=2)
        ax.set_title("Tren Total Transaksi Bulanan (Miliar Rp)",
                     color="#f9fafb")
        ax.set_ylabel("Miliar Rp", color="#f9fafb")
    else:
        tren = df.groupby("Bulan").size()
        tren.plot(kind="line", marker="o", ax=ax, color="#f59e0b", linewidth=2)
        ax.set_title("Tren Jumlah Transaksi Bulanan", color="#f9fafb")
        ax.set_ylabel("Jumlah Transaksi", color="#f9fafb")
    plt.xticks(rotation=45, color="#f9fafb")
    plt.yticks(color="#f9fafb")
    plt.tight_layout()
    st.pyplot(fig)
    st.info("💡 **Temuan:** Tren menunjukkan pola musiman pada periode tertentu.")

def plot_heatmap():
    fig, ax = plt.subplots(figsize=(8, 6), facecolor="#1f2937")
    ax.set_facecolor("#1f2937")
    df_agg = df.groupby("CustomerID")["TransactionValue"].agg(["count", "sum", "mean"])
    df_agg.columns = ["frekuensi", "total_belanja", "rata2_nilai"]
    corr = df_agg.corr()
    sns.heatmap(corr, annot=True, cmap="YlGnBu", fmt=".2f",
                vmin=-1, vmax=1, ax=ax, square=True,
                annot_kws={"color": "#f9fafb"})
    ax.set_title("Heatmap Korelasi (Level Pelanggan)", color="#f9fafb")
    plt.xticks(color="#f9fafb")
    plt.yticks(color="#f9fafb")
    st.pyplot(fig)
    r = corr.loc["frekuensi", "total_belanja"]
    st.info(f"💡 **Temuan:** Korelasi frekuensi vs total belanja = {r:.2f} (kuat positif).")

def plot_scatter():
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#1f2937")
    ax.set_facecolor("#1f2937")
    df_agg = df.groupby("CustomerID")["TransactionValue"].agg(["count", "sum"])
    df_agg.columns = ["frekuensi", "total_belanja"]
    sns.regplot(data=df_agg, x="frekuensi", y=df_agg["total_belanja"]/1e6,
                scatter_kws={"alpha": 0.3, "s": 15, "color": "#34d399"},
                line_kws={"color": "#f97316"}, ax=ax)
    ax.set_title("Frekuensi vs Total Belanja Pelanggan", color="#f9fafb")
    ax.set_xlabel("Frekuensi Transaksi", color="#f9fafb")
    ax.set_ylabel("Total Belanja (Juta Rp)", color="#f9fafb")
    plt.xticks(color="#f9fafb")
    plt.yticks(color="#f9fafb")
    st.pyplot(fig)
    st.info("💡 **Temuan:** Semakin sering bertransaksi, semakin besar total belanja.")

def plot_boxplot():
    pilihan = st.selectbox("Pilihan Visualisasi", [
        "1.6.1 Nilai Transaksi per Kategori Produk",
        "1.6.2 Nilai Transaksi per Metode Pembayaran"
    ])
    fig, ax = plt.subplots(figsize=(9, 5), facecolor="#1f2937")
    ax.set_facecolor("#1f2937")
    if "Produk" in pilihan:
        sns.boxplot(data=df, x="ProductCategory", y=df["TransactionValue"]/1e6,
                    ax=ax, palette="Set2")
        ax.set_title("Distribusi Nilai Transaksi per Kategori Produk",
                     color="#f9fafb")
    else:
        sns.boxplot(data=df, x="PaymentMethod", y=df["TransactionValue"]/1e6,
                    ax=ax, palette="Set3")
        ax.set_title("Distribusi Nilai Transaksi per Metode Pembayaran",
                     color="#f9fafb")
    ax.set_ylabel("Nilai Transaksi (Juta Rp)", color="#f9fafb")
    plt.xticks(color="#f9fafb")
    plt.yticks(color="#f9fafb")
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
