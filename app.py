import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="Kalkulator Diskon & PPN",
    page_icon="🛒",
    layout="centered"
)

def format_rupiah(angka: float) -> str:
    return f"Rp {angka:,.0f}".replace(",", ".")

# Inisialisasi daftar belanja di session_state
if "keranjang" not in st.session_state:
    st.session_state.keranjang = []

st.title("🛒 Kalkulator Diskon Belanja & PPN")
st.caption("Hitung potongan harga, diskon bertingkat, dan Pajak Pertambahan Nilai (PPN) dengan mudah.")

# --- FORM INPUT BARANG ---
with st.container(border=True):
    st.subheader("Input Data Belanja")
    
    nama_barang = st.text_input("Nama Barang", placeholder="Contoh: Sepatu Olahraga")
    
    col1, col2 = st.columns(2)
    with col1:
        harga_satuan = st.number_input("Harga Satuan (Rp)", min_value=0, value=100000, step=5000)
    with col2:
        jumlah = st.number_input("Jumlah (Qty)", min_value=1, value=1, step=1)

    # Pengaturan Diskon
    st.markdown("**Pengaturan Diskon**")
    jenis_diskon = st.radio(
        "Jenis Diskon",
        ["Persentase (%)", "Nominal (Rp)"],
        horizontal=True
    )

    if jenis_diskon == "Persentase (%)":
        col_d1, col_d2 = st.columns(2)
        with col_d1:
            diskon1 = st.number_input("Diskon Utama (%)", min_value=0.0, max_value=100.0, value=10.0, step=1.0)
        with col_d2:
            diskon2 = st.number_input("Diskon Tambahan / Bertingkat (%)", min_value=0.0, max_value=100.0, value=0.0, step=1.0)
    else:
        diskon_nominal = st.number_input("Potongan Harga (Rp)", min_value=0, value=0, step=1000)

    # Pengaturan PPN
    st.markdown("**Pengaturan PPN**")
    opsi_ppn = st.selectbox(
        "Tarif PPN",
        ["11% (PPN Umum)", "12% (Barang Mewah)", "0% (Bebas PPN)", "Custom (%)"]
    )

    if opsi_ppn == "11% (PPN Umum)":
        tarif_ppn = 11.0
    elif opsi_ppn == "12% (Barang Mewah)":
        tarif_ppn = 12.0
    elif opsi_ppn == "0% (Bebas PPN)":
        tarif_ppn = 0.0
    else:
        tarif_ppn = st.number_input("Masukkan Tarif PPN (%)", min_value=0.0, max_value=100.0, value=11.0, step=0.5)

# --- PERHITUNGAN ---
subtotal_awal = harga_satuan * jumlah

if jenis_diskon == "Persentase (%)":
    potongan_1 = subtotal_awal * (diskon1 / 100)
    sisa_setelah_d1 = subtotal_awal - potongan_1
    potongan_2 = sisa_setelah_d1 * (diskon2 / 100)
    total_diskon = potongan_1 + potongan_2
else:
    total_diskon = min(diskon_nominal, subtotal_awal)

harga_setelah_diskon = max(0, subtotal_awal - total_diskon)
nominal_ppn = harga_setelah_diskon * (tarif_ppn / 100)
total_bayar = harga_setelah_diskon + nominal_ppn

# --- HASIL PERHITUNGAN LANGSUNG ---
st.subheader("Rincian Perhitungan")

m1, m2, m3 = st.columns(3)
m1.metric("Total Hemat (Diskon)", format_rupiah(total_diskon))
m2.metric(f"PPN ({tarif_ppn:g}%)", format_rupiah(nominal_ppn))
m3.metric("Total Bayar", format_rupiah(total_bayar))

with st.container(border=True):
    st.write(f"**Subtotal Awal ({jumlah}x {format_rupiah(harga_satuan)}):** {format_rupiah(subtotal_awal)}")
    st.write(f"**Potongan Diskon:** -{format_rupiah(total_diskon)}")
    st.write(f"**Harga Setelah Diskon (DPP):** {format_rupiah(harga_setelah_diskon)}")
    st.write(f"**Pajak (PPN {tarif_ppn:g}%):** +{format_rupiah(nominal_ppn)}")
    st.markdown(f"### Total Akhir: **{format_rupiah(total_bayar)}**")

# --- FITUR KERANJANG BELANJA ---
if st.button("➕ Tambah ke Daftar Belanja", use_container_width=True, type="primary"):
    label_nama = nama_barang.strip() if nama_barang.strip() else f"Barang #{len(st.session_state.keranjang) + 1}"
    st.session_state.keranjang.append({
        "nama": label_nama,
        "qty": jumlah,
        "subtotal": subtotal_awal,
        "diskon": total_diskon,
        "ppn": nominal_ppn,
        "total": total_bayar
    })
    st.success(f"'{label_nama}' berhasil ditambahkan ke daftar belanja!")

if st.session_state.keranjang:
    st.subheader("🧾 Daftar Belanja Tersimpan")
    
    grand_total = 0
    grand_diskon = 0
    grand_ppn = 0

    for idx, item in enumerate(st.session_state.keranjang):
        c1, c2 = st.columns([4, 1])
        with c1:
            st.write(
                f"**{idx + 1}. {item['nama']}** ({item['qty']} pcs) — "
                f"Diskon: {format_rupiah(item['diskon'])} | "
                f"PPN: {format_rupiah(item['ppn'])} | "
                f"**Total: {format_rupiah(item['total'])}**"
            )
        with c2:
            if st.button("Hapus", key=f"hapus_{idx}"):
                st.session_state.keranjang.pop(idx)
                st.rerun()

        grand_total += item["total"]
        grand_diskon += item["diskon"]
        grand_ppn += item["ppn"]

    st.info(
        f"**Ringkasan Seluruh Belanja:** Total Hemat **{format_rupiah(grand_diskon)}** | "
        f"Total PPN **{format_rupiah(grand_ppn)}** | "
        f"**Total Bayar Keseluruhan: {format_rupiah(grand_total)}**"
    )

    if st.button("🗑️ Kosongkan Daftar Belanja"):
        st.session_state.keranjang = []
        st.rerun()
