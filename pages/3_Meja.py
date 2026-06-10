import streamlit as st
from utils.api import (
    get_tables,
    create_table,
    update_table,
    delete_table,
)
from utils.auth import check_admin_login
from utils.style_loader import load_css

st.set_page_config(
    page_title="Kelola Meja — SARA Admin",
    page_icon=":material/restaurant:",
    layout="wide",
)

# Enforce Admin Authentication
check_admin_login()

# Load external stylesheets
load_css("main.css")
load_css("admin.css")

st.title(":material/restaurant: Kelola Meja")
st.caption("Manajemen kapasitas, area, dan status operasional meja restoran Rasa Nusantara")

# ─── Refresh Helper ───────────────────────────────────────────────────────────
def refresh():
    st.cache_data.clear()

# ─── Load Data ────────────────────────────────────────────────────────────────
try:
    tables = get_tables()
except Exception as e:
    st.error(f"Gagal mengambil data meja: {e}")
    st.stop()

# ─── Sidebar: Tambah/Edit Meja Form ──────────────────────────────────────────
# Check if we are in Edit Mode
if "edit_table_data" not in st.session_state:
    st.session_state.edit_table_data = None

with st.sidebar:
    if st.session_state.edit_table_data:
        st.header(":material/edit: Edit Meja")
        curr_table = st.session_state.edit_table_data
        st.write(f"Mengubah informasi Meja **{curr_table['table_number']}**")
        
        with st.form("form_edit_table"):
            edit_num = st.text_input("Nomor Meja", value=curr_table["table_number"], disabled=True)
            edit_cap = st.number_input("Kapasitas (Orang)", min_value=1, max_value=20, value=int(curr_table["capacity"]))
            
            locs = ["indoor", "outdoor", "vip"]
            edit_loc = st.selectbox("Lokasi Area", options=locs, index=locs.index(curr_table["location"].lower()) if curr_table["location"].lower() in locs else 0)
            
            stats = ["available", "reserved", "occupied", "maintenance"]
            edit_stat = st.selectbox("Status", options=stats, index=stats.index(curr_table["status"].lower()) if curr_table["status"].lower() in stats else 0)
            
            edit_desc = st.text_input("Keterangan", value=curr_table.get("description") or "")
            
            col_sb1, col_sb2 = st.columns(2)
            btn_save = col_sb1.form_submit_button("Simpan", use_container_width=True)
            btn_cancel = col_sb2.form_submit_button("Batal", use_container_width=True)
            
            if btn_save:
                try:
                    update_data = {
                        "capacity": int(edit_cap),
                        "location": edit_loc,
                        "status": edit_stat,
                        "description": edit_desc if edit_desc else None
                    }
                    update_table(curr_table["id"], update_data)
                    st.success(f"Meja {curr_table['table_number']} berhasil diperbarui!")
                    st.session_state.edit_table_data = None
                    refresh()
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal memperbarui meja: {e}")
                    
            if btn_cancel:
                st.session_state.edit_table_data = None
                st.rerun()
    else:
        st.header(":material/add_box: Tambah Meja Baru")
        st.write("Daftarkan meja baru ke dalam sistem")
        
        with st.form("form_add_table"):
            add_num = st.text_input("Nomor Meja", placeholder="T13, V04, dll.")
            add_cap = st.number_input("Kapasitas (Orang)", min_value=1, max_value=20, value=4)
            add_loc = st.selectbox("Lokasi Area", options=["indoor", "outdoor", "vip"])
            add_stat = st.selectbox("Status Awal", options=["available", "reserved", "occupied", "maintenance"])
            add_desc = st.text_input("Keterangan (Opsional)", placeholder="Dekat taman, AC dingin, dll.")
            
            btn_add = st.form_submit_button("Tambah Meja", use_container_width=True)
            
            if btn_add:
                if not add_num:
                    st.error("Nomor meja harus diisi!")
                else:
                    try:
                        new_table = {
                            "table_number": add_num.strip().upper(),
                            "capacity": int(add_cap),
                            "location": add_loc,
                            "description": add_desc if add_desc else None
                        }
                        # create table
                        create_table(new_table)
                        # if status is different from available, update it
                        if add_stat != "available":
                            # tables endpoint create returns table response, let's find it or update status after.
                            # Oh wait, create_table handles status as 'available' by default. We can update status right after.
                            tables_now = get_tables()
                            new_t = next((t for t in tables_now if t["table_number"] == add_num.strip().upper()), None)
                            if new_t:
                                from utils.api import update_table_status
                                update_table_status(new_t["id"], add_stat)
                                
                        st.success(f"Meja {add_num.upper()} berhasil ditambahkan!")
                        refresh()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menambahkan meja: {e}")

# ─── Status Count Summary ─────────────────────────────────────────────────────
st.subheader("Ringkasan Status Operasional")
m1, m2, m3, m4 = st.columns(4)

avail_c = sum(1 for t in tables if t["status"] == "available")
res_c = sum(1 for t in tables if t["status"] == "reserved")
occ_c = sum(1 for t in tables if t["status"] == "occupied")
maint_c = sum(1 for t in tables if t["status"] == "maintenance")

m1.metric("Tersedia", avail_c)
m2.metric("Direservasi", res_c)
m3.metric("Terisi", occ_c)
m4.metric("Perawatan", maint_c)

st.markdown("---")

# ─── Table Grid Layout by Location ────────────────────────────────────────────
locations = {"indoor": ":material/home: Indoor", "outdoor": ":material/deck: Outdoor", "vip": ":material/diamond: VIP Room"}

# Filter by Location
filter_loc = st.selectbox("Cari Area Spesifik", options=["Semua Area", "Indoor", "Outdoor", "VIP"])
filter_loc_key = filter_loc.split()[0].lower() if filter_loc != "Semua Area" else None

for loc_key, loc_title in locations.items():
    if filter_loc_key and filter_loc_key != loc_key:
        continue
        
    loc_tables = [t for t in tables if t["location"].lower() == loc_key]
    
    st.markdown(f"#### {loc_title} ({len(loc_tables)} Meja)")
    
    if not loc_tables:
        st.caption("Tidak ada meja di area ini.")
        st.markdown("<br>", unsafe_allow_html=True)
        continue
        
    # Render table cards grid
    # Streamlit can render in columns. Let's make a grid of 4 cards per row.
    cols_per_row = 4
    for i in range(0, len(loc_tables), cols_per_row):
        row_tables = loc_tables[i:i+cols_per_row]
        row_cols = st.columns(cols_per_row)
        
        for idx, table in enumerate(row_tables):
            with row_cols[idx]:
                # CSS class selection
                card_class = f"table-card-{loc_key}"
                status_class = f"status-{table['status'].lower()}"
                
                # Format label status
                status_label = {
                    "available": "TERSEDIA",
                    "reserved": "DIRESERVASI",
                    "occupied": "TERISI",
                    "maintenance": "MAINTENANCE"
                }.get(table["status"].lower(), table["status"].upper())
                
                # HTML Card
                desc_html = f"<div style='font-size:12px; color:#777; margin-bottom:10px; min-height: 18px;'>{table.get('description') or '&nbsp;'}</div>"
                
                st.markdown(
                    f"""
                    <div class="{card_class}">
                        <div class="table-number">{table['table_number']}</div>
                        <div style="margin-bottom:12px;">
                            <span class="{status_class}">{status_label}</span>
                        </div>
                        <div style="font-size:13px; font-weight:500; color:#555; margin-bottom:5px;">
                            Kapasitas: {table['capacity']} Orang
                        </div>
                        {desc_html}
                    </div>
                    """, 
                    unsafe_allow_html=True
                )
                
                # Action Buttons
                c_edit, c_del = st.columns(2)
                
                # Edit button triggers Edit Mode in sidebar
                if c_edit.button(":material/edit: Edit", key=f"edit_btn_{table['id']}", use_container_width=True):
                    st.session_state.edit_table_data = table
                    st.rerun()
                
                # Delete table
                # We use a button to prompt deletion
                confirm_del_table = c_del.popover(":material/delete: Hapus", use_container_width=True)
                confirm_del_table.write("Apakah Anda yakin ingin menghapus meja ini?")
                if confirm_del_table.button("Ya, Hapus!", key=f"del_confirm_btn_{table['id']}", use_container_width=True, type="primary"):
                    try:
                        delete_table(table["id"])
                        st.toast(f"Meja {table['table_number']} berhasil dihapus!", icon="🗑️")
                        # reset editing state if deleted
                        if st.session_state.edit_table_data and st.session_state.edit_table_data["id"] == table["id"]:
                            st.session_state.edit_table_data = None
                        refresh()
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menghapus meja: {e}")
                        
    st.markdown("<br>", unsafe_allow_html=True)
