# pyrefly: ignore [missing-import]
import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from utils.api import (
    get_reservations,
    update_reservation_status,
    update_reservation,
    delete_reservation,
    create_reservation,
    get_tables,
    check_availability
)
from utils.auth import check_admin_login
from utils.style_loader import load_css


st.set_page_config(
    page_title="Kelola Reservasi — SARA Admin",
    page_icon=":material/calendar_month:",
    layout="wide",
)

# Enforce Admin Authentication
check_admin_login()


# Load external stylesheets
load_css("main.css")
load_css("admin.css")

st.title(":material/calendar_month: Kelola Reservasi")
st.caption("Lihat, saring, perbarui, dan buat reservasi meja secara manual")

# ─── Load Data Helper ─────────────────────────────────────────────────────────
def refresh_data():
    st.cache_data.clear()

# ─── Sidebar: Reservasi Baru ──────────────────────────────────────────────────
with st.sidebar:
    st.header(":material/add_circle: Reservasi Manual")
    st.write("Buat reservasi langsung ke sistem")
    
    with st.form("manual_booking_form"):
        new_name = st.text_input("Nama Pelanggan", placeholder="Budi Santoso")
        new_phone = st.text_input("Nomor Telepon", placeholder="08123456789")
        new_email = st.text_input("Email (Opsional)", placeholder="budi@example.com")
        
        col_party, col_date = st.columns(2)
        new_party = col_party.number_input("Jumlah Tamu", min_value=1, max_value=20, value=2)
        new_date = col_date.date_input("Tanggal", min_value=date.today())
        
        col_time, col_occasion = st.columns(2)
        # 10:00 to 22:00 timeslots
        time_options = [f"{hour:02d}:{minute:02d}" for hour in range(10, 22) for minute in (0, 30)]
        new_time = col_time.selectbox("Waktu", options=time_options, index=16) # default 18:00
        new_occasion = col_occasion.selectbox("Acara (Occasion)", options=["Regular", "Birthday", "Anniversary", "Business", "Other"])
        
        new_special = st.text_area("Permintaan Khusus", placeholder="Alergi udang, dekat jendela, dll.")
        new_channel = st.selectbox("Channel Pemesanan", options=["walk-in", "telepon", "online", "chatbot"])
        
        # Check tables availability dynamically
        check_tables = st.checkbox("Cek Meja Tersedia", value=True)
        assigned_table_id = None
        
        submitted = st.form_submit_button("Simpan Reservasi", use_container_width=True)
        
        if submitted:
            if not new_name or not new_phone:
                st.error("Nama dan nomor telepon harus diisi!")
            else:
                try:
                    formatted_date = new_date.strftime("%Y-%m-%d")
                    # Find available table
                    avail_resp = check_availability(formatted_date, new_time, new_party)
                    avail_tables = avail_resp.get("available_tables", [])
                    
                    if check_tables and not avail_tables:
                        st.error("Tidak ada meja yang tersedia untuk kapasitas, tanggal, dan waktu tersebut!")
                    else:
                        # Auto assign the first available table if check_tables is true
                        table_id = avail_tables[0]["id"] if (avail_tables and check_tables) else None
                        
                        booking_data = {
                            "customer_name": new_name,
                            "customer_phone": new_phone,
                            "customer_email": new_email if new_email else None,
                            "party_size": int(new_party),
                            "reservation_date": formatted_date,
                            "reservation_time": new_time,
                            "special_requests": new_special if new_special else None,
                            "channel_booking": new_channel,
                            "occasion": new_occasion.lower(),
                            "table_id": table_id
                        }
                        
                        res = create_reservation(booking_data)
                        st.success(f"Reservasi berhasil dibuat! Meja: {res.get('table', {}).get('table_number', 'Belum ditentukan')}")
                        refresh_data()
                        st.rerun()
                except Exception as e:
                    st.error(f"Gagal membuat reservasi: {e}")

# ─── Filters & Search Layout ──────────────────────────────────────────────────
st.subheader("Filter & Pencarian")
c_search, c_date, c_status = st.columns([2, 1, 1])

search_query = c_search.text_input(":material/search: Cari Nama / No Telepon", placeholder="Masukkan nama atau nomor telepon...")
filter_date_option = c_date.selectbox(":material/date_range: Filter Tanggal", ["Semua Tanggal", "Hari Ini", "Pilih Tanggal", "Rentang Tanggal"])

filter_date_str = None
start_date, end_date = None, None

if filter_date_option == "Hari Ini":
    filter_date_str = date.today().strftime("%Y-%m-%d")
elif filter_date_option == "Pilih Tanggal":
    selected_date = c_date.date_input("Pilih Tanggal Reservasi", value=date.today())
    filter_date_str = selected_date.strftime("%Y-%m-%d")
elif filter_date_option == "Rentang Tanggal":
    date_range = c_date.date_input(
        "Pilih Rentang Tanggal",
        value=(date.today(), date.today() + timedelta(days=7))
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    elif isinstance(date_range, tuple) and len(date_range) == 1:
        start_date = date_range[0]
        end_date = date_range[0]
    elif isinstance(date_range, date):
        start_date = date_range
        end_date = date_range

status_options = ["Semua Status", "pending", "confirmed", "cancelled", "completed", "no_show"]
status_filter = c_status.selectbox(":material/filter_alt: Status", options=status_options)
filter_status_str = status_filter if status_filter != "Semua Status" else None

# Fetch data based on filters
try:
    # Use API search/filters (if range selected, fetch all without single date parameter and filter in Python)
    api_date = None if filter_date_option == "Rentang Tanggal" else filter_date_str
    
    reservations = get_reservations(
        date=api_date,
        status=filter_status_str,
        search=search_query if search_query else None
    )
    
    # Filter by date range in Python if Rentang Tanggal is selected
    if filter_date_option == "Rentang Tanggal" and start_date and end_date:
        start_str = start_date.strftime("%Y-%m-%d")
        end_str = end_date.strftime("%Y-%m-%d")
        reservations = [
            r for r in reservations
            if start_str <= r["reservation_date"] <= end_str
        ]
except Exception as e:
    st.error(f"Gagal mengambil data reservasi: {e}")
    st.stop()

# ─── Statistics Header for Filtered Data ──────────────────────────────────────
total_filtered = len(reservations)
pending_count = sum(1 for r in reservations if r["status"] == "pending")
confirmed_count = sum(1 for r in reservations if r["status"] == "confirmed")
completed_count = sum(1 for r in reservations if r["status"] == "completed")
cancelled_count = sum(1 for r in reservations if r["status"] == "cancelled")
no_show_count = sum(1 for r in reservations if r["status"] == "no_show")

s1, s2, s3, s4, s5, s6 = st.columns(6)
s1.metric("Hasil Filter", total_filtered)
s2.metric("Pending", pending_count)
s3.metric("Terkonfirmasi", confirmed_count)
s4.metric("Selesai", completed_count)
s5.metric("Dibatalkan", cancelled_count)
s6.metric("No-Show", no_show_count)

st.markdown("---")

# ─── Action Options: CSV Export ───────────────────────────────────────────────
if total_filtered > 0:
    flat_data = []
    for r in reservations:
        table_num = r.get("table", {}).get("table_number", "Belum Ditentukan") if r.get("table") else "Belum Ditentukan"
        table_loc = r.get("table", {}).get("location", "-") if r.get("table") else "-"
        flat_data.append({
            "ID": r["id"],
            "Nama Pelanggan": r["customer_name"],
            "Telepon": r["customer_phone"],
            "Email": r.get("customer_email") or "",
            "Tamu": r["party_size"],
            "Tanggal": r["reservation_date"],
            "Waktu": r["reservation_time"],
            "Meja": table_num,
            "Lokasi Meja": table_loc,
            "Status": r["status"],
            "Channel": r.get("channel_booking") or "chatbot",
            "Acara": r.get("occasion") or "regular",
            "Catatan Khusus": r.get("special_requests") or "",
            "Admin Notes": r.get("notes") or "",
            "Total Tagihan": r.get("total_amount") or 0.0,
            "Metode Bayar": r.get("payment_method") or "-",
            "Rating": r.get("rating") or "-"
        })
    df_export = pd.DataFrame(flat_data)
    
    csv = df_export.to_csv(index=False).encode('utf-8')
    st.download_button(
        label=":material/download: Ekspor Filtered ke CSV",
        data=csv,
        file_name=f"reservasi_filtered_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime='text/csv',
    )

# ─── Reservations List ────────────────────────────────────────────────────────
st.subheader("Daftar Reservasi")

if not reservations:
    st.info("Tidak ada reservasi yang cocok dengan kriteria filter.")
else:
    # Render reservations inside expanders
    for r in reservations:
        status_raw = r["status"]
        status_emoji = {
            "pending": ":material/pending:",
            "confirmed": ":material/check_circle:",
            "completed": ":material/restaurant:",
            "cancelled": ":material/cancel:",
            "no_show": ":material/person_off:"
        }.get(status_raw, ":material/help:")
        
        table_num = r.get("table", {}).get("table_number", "Belum Ditentukan") if r.get("table") else "Belum Ditentukan"
        
        header_text = f"#{r['id']} | :material/person: {r['customer_name']} ({r['party_size']} Orang) — :material/event: {r['reservation_date']} {r['reservation_time']} | Meja: {table_num} | Status: {status_emoji} {status_raw.upper()}"
        
        with st.expander(header_text):
            # Left & Right details columns
            col_det1, col_det2, col_act = st.columns([2, 2, 2])
            
            with col_det1:
                st.markdown("##### :material/contact_page: Kontak & Detail")
                st.write(f"**Telepon:** {r['customer_phone']}")
                st.write(f"**Email:** {r.get('customer_email') or '-'}")
                st.write(f"**Acara:** {r.get('occasion', 'regular').capitalize()}")
                st.write(f"**Channel Booking:** {r.get('channel_booking', 'chatbot')}")
                st.write(f"**Permintaan Khusus:**")
                st.caption(r.get('special_requests') or "*Tidak ada*")
                
            with col_det2:
                st.markdown("##### :material/payments: Pembayaran & Rating")
                st.write(f"**Total Tagihan:** Rp {(r.get('total_amount') or 0.0):,.0f}")
                st.write(f"**Metode Pembayaran:** {r.get('payment_method', '-')}")
                rating_val = r.get('rating')
                st.write(f"**Rating Restoran:** {'⭐' * rating_val if rating_val else '-'}")
                st.write(f"**Catatan Admin (Notes):**")
                st.caption(r.get('notes') or "*Tidak ada*")
            
            with col_act:
                st.markdown("##### :material/bolt: Aksi Cepat")
                
                # Update status selectbox
                statuses = ["pending", "confirmed", "completed", "cancelled", "no_show"]
                status_index = statuses.index(status_raw) if status_raw in statuses else 0
                new_status = st.selectbox(
                    "Ubah Status",
                    options=statuses,
                    index=status_index,
                    key=f"status_{r['id']}"
                )
                
                if new_status != status_raw:
                    try:
                        update_reservation_status(r['id'], new_status)
                        st.toast(f"Status reservasi #{r['id']} diupdate ke {new_status}!", icon="🎉")
                        refresh_data()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal memperbarui status: {e}")
                
                # Expandable Form for full edit
                edit_key = f"edit_form_toggle_{r['id']}"
                if st.button(":material/edit: Edit Detail Lengkap", key=f"btn_edit_{r['id']}", use_container_width=True):
                    st.session_state[edit_key] = not st.session_state.get(edit_key, False)
                    
                if st.session_state.get(edit_key, False):
                    with st.form(f"edit_form_{r['id']}"):
                        st.write("Edit Informasi Reservasi")
                        edit_name = st.text_input("Nama", value=r["customer_name"])
                        edit_phone = st.text_input("Telepon", value=r["customer_phone"])
                        edit_email = st.text_input("Email", value=r.get("customer_email") or "")
                        
                        col_e1, col_e2 = st.columns(2)
                        edit_party = col_e1.number_input("Jumlah Tamu", min_value=1, value=int(r["party_size"]))
                        edit_date_val = datetime.strptime(r["reservation_date"], "%Y-%m-%d").date()
                        edit_date = col_e2.date_input("Tanggal", value=edit_date_val)
                        
                        col_e3, col_e4 = st.columns(2)
                        edit_time = col_e3.selectbox("Waktu", options=time_options, index=time_options.index(r["reservation_time"]) if r["reservation_time"] in time_options else 16)
                        edit_occasion = col_e4.selectbox("Acara", options=["regular", "birthday", "anniversary", "business", "other"], index=["regular", "birthday", "anniversary", "business", "other"].index(r.get("occasion", "regular").lower()) if r.get("occasion", "regular").lower() in ["regular", "birthday", "anniversary", "business", "other"] else 0)
                        
                        edit_special = st.text_area("Permintaan Khusus", value=r.get("special_requests") or "")
                        edit_notes = st.text_area("Catatan Admin", value=r.get("notes") or "")
                        
                        col_e5, col_e6 = st.columns(2)
                        edit_amount = col_e5.number_input("Total Pembayaran (Rp)", min_value=0.0, value=float(r.get("total_amount") or 0.0))
                        edit_payment = col_e6.selectbox("Metode Pembayaran", options=["-", "cash", "credit_card", "transfer", "gopay"], index=["-", "cash", "credit_card", "transfer", "gopay"].index(r.get("payment_method") or "-"))
                        
                        # Fetch tables to re-assign if needed
                        all_tables = get_tables()
                        table_options = [("Belum Ditentukan", None)] + [(f"{t['table_number']} ({t['location']} - Cap {t['capacity']})", t['id']) for t in all_tables]
                        
                        current_table_id = r.get("table_id")
                        default_table_idx = 0
                        for idx, (label, val) in enumerate(table_options):
                            if val == current_table_id:
                                default_table_idx = idx
                                break
                                
                        edit_table_sel = st.selectbox(
                            "Pilih Meja", 
                            options=table_options, 
                            index=default_table_idx,
                            format_func=lambda x: x[0]
                        )
                        
                        save_btn = st.form_submit_button("Simpan Perubahan", use_container_width=True)
                        if save_btn:
                            try:
                                update_data = {
                                    "customer_name": edit_name,
                                    "customer_phone": edit_phone,
                                    "customer_email": edit_email if edit_email else None,
                                    "party_size": int(edit_party),
                                    "reservation_date": edit_date.strftime("%Y-%m-%d"),
                                    "reservation_time": edit_time,
                                    "occasion": edit_occasion,
                                    "special_requests": edit_special if edit_special else None,
                                    "notes": edit_notes if edit_notes else None,
                                    "total_amount": float(edit_amount) if edit_amount > 0 else None,
                                    "payment_method": edit_payment if edit_payment != "-" else None,
                                    "table_id": edit_table_sel[1]
                                }
                                update_reservation(r['id'], update_data)
                                st.success("Detail reservasi berhasil diupdate!")
                                st.session_state[edit_key] = False
                                refresh_data()
                                st.rerun()
                            except Exception as e:
                                st.error(f"Gagal mengupdate reservasi: {e}")
                
                # Delete button with double-confirmation checkbox
                st.markdown("<br>", unsafe_allow_html=True)
                confirm_del = st.checkbox("Konfirmasi Hapus", key=f"del_confirm_{r['id']}")
                if st.button(":material/delete: Hapus Reservasi", key=f"btn_del_{r['id']}", use_container_width=True, type="secondary"):
                    if confirm_del:
                        try:
                            delete_reservation(r['id'])
                            st.toast(f"Reservasi #{r['id']} berhasil dihapus!", icon="🗑️")
                            refresh_data()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Gagal menghapus reservasi: {e}")
                    else:
                        st.warning("Centang 'Konfirmasi Hapus' terlebih dahulu!")
