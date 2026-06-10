import streamlit as st

def show_reservation_card(data: dict):
    """Render a beautiful, premium visual card for reservation details in the chat."""
    customer_name = data.get("customer_name", "-")
    party_size = data.get("party_size", "-")
    res_date = data.get("reservation_date", "-")
    res_time = data.get("reservation_time", "-")
    
    table_data = data.get("table")
    table_num = table_data.get("table_number", "Belum ditentukan") if table_data else "Belum ditentukan"
    
    status = data.get("status", "pending").upper()
    
    status_icon = {
        "PENDING": "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle; color:#FFA500;'>hourglass_empty</span>",
        "CONFIRMED": "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle; color:#28A745;'>check_circle</span>",
        "CANCELLED": "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle; color:#DC3545;'>cancel</span>",
        "COMPLETED": "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle; color:#007BFF;'>done_all</span>",
        "NO_SHOW": "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle; color:#6C757D;'>block</span>"
    }.get(status, "<span class='material-symbols-outlined' style='font-size:16px; vertical-align:middle;'>help</span>")
    
    st.markdown(
        f"""
        <div style="
            border: 1px solid #FF6B35;
            background-color: #FFFDFB;
            padding: 18px;
            border-radius: 12px;
            margin-top: 10px;
            margin-bottom: 10px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        ">
            <h5 style="color: #FF6B35; margin-top:0; margin-bottom:12px; font-weight:bold; font-size:16px; display:flex; align-items:center; gap:6px;">
                <span class="material-symbols-outlined" style="font-size: 20px;">confirmation_number</span> Ringkasan Reservasi Rasa Nusantara
            </h5>
            <table style="width:100%; border-collapse:collapse; font-size:14px; line-height:1.6;">
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Nama Pelanggan</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color:#2b2b2b;">{customer_name}</td>
                </tr>
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Jumlah Tamu</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color:#2b2b2b;">{party_size} Orang</td>
                </tr>
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Tanggal</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color:#2b2b2b;">
                        <span class="material-symbols-outlined" style="font-size:14px; vertical-align:middle; margin-right:4px;">calendar_today</span>{res_date}
                    </td>
                </tr>
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Waktu</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color:#2b2b2b;">
                        <span class="material-symbols-outlined" style="font-size:14px; vertical-align:middle; margin-right:4px;">schedule</span>{res_time} WIB
                    </td>
                </tr>
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Nomor Meja</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color: #FF6B35;">
                        <span class="material-symbols-outlined" style="font-size:14px; vertical-align:middle; margin-right:4px;">table_restaurant</span>Meja {table_num}
                    </td>
                </tr>
                <tr>
                    <td style="padding: 4px 0; color: #666; font-weight:500;">Status Reservasi</td>
                    <td style="padding: 4px 0; font-weight: bold; text-align:right; color:#2b2b2b;">
                        {status_icon} {status}
                    </td>
                </tr>
            </table>
        </div>
        """,
        unsafe_allow_html=True
    )
