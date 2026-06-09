import streamlit as st
import uuid
from utils.api import send_chat, get_chat_history
from components.chat import show_reservation_card
from utils.style_loader import load_css
from config.settings import ADMIN_PASSWORD


st.set_page_config(
    page_title="SARA — Smart Reservation Assistant",
    page_icon="🍽️",
    layout="centered",
    initial_sidebar_state="expanded",
)

# ─── Session state ────────────────────────────────────────────────────────────
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_reservation" not in st.session_state:
    st.session_state.last_reservation = None

if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False


# ─── Custom Premium & Warm Styling ───────────────────────────────────────────
load_css("main.css")

# Conditionally hide standard multipage sidebar navigation
if not st.session_state.admin_logged_in:
    st.markdown(
        """
        <style>
        [data-testid="stSidebarNav"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True
    )



# ─── Chat-Style Header Card ──────────────────────────────────────────────────
st.markdown(
    """
    <div style="
        display: flex; 
        align-items: center; 
        padding: 16px 20px; 
        background-color: #FFF3EB; 
        border-radius: 16px; 
        border: 1px solid #FFE3D1;
        margin-bottom: 25px;
        box-shadow: 0 4px 10px rgba(255, 107, 53, 0.03);
    ">
        <div style="font-size: 38px; margin-right: 15px; filter: drop-shadow(0 2px 4px rgba(0,0,0,0.1));">🍽️</div>
        <div style="flex-grow: 1;">
            <h3 style="margin: 0; color: #FF6B35; font-family: 'Outfit', 'Inter', sans-serif; font-weight: 800; font-size: 20px;">SARA</h3>
            <p style="margin: 0; font-size: 13px; color: #666; font-weight: 500;">
                <span style="color: #28A745; font-size: 14px; margin-right: 2px;">●</span> Online • Asisten Reservasi Rasa Nusantara
            </p>
        </div>
        <div style="background-color: #FFECE2; color: #FF6B35; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: bold;">
            Bahasa Indonesia
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://placehold.co/200x80/FF6B35/white?text=Rasa+Nusantara", width=200)
    st.markdown("---")
    st.markdown("### Tentang SARA")
    st.markdown(
        "SARA adalah asisten pemesanan meja berbahasa Indonesia. "
        "Ceritakan kebutuhan Anda dan SARA akan membantu!"
    )
    st.markdown("---")
    st.markdown("**Anda bisa meminta SARA untuk:**")
    st.markdown("- 📅 Membuat reservasi baru")
    st.markdown("- 🔍 Mengecek status reservasi")
    st.markdown("- ❌ Membatalkan reservasi")
    st.markdown("- ℹ️ Info restoran & ketersediaan meja")
    st.markdown("---")

    if st.button("🗑️ Mulai Percakapan Baru", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.last_reservation = None
        st.rerun()

    # Admin Authentication Panel
    st.markdown("---")
    st.markdown("### 🔑 Area Admin")
    
    if not st.session_state.admin_logged_in:
        if "show_login_input" not in st.session_state:
            st.session_state.show_login_input = False
            
        if not st.session_state.show_login_input:
            if st.button("🔓 Masuk Admin", use_container_width=True):
                st.session_state.show_login_input = True
                st.rerun()
        else:
            with st.form("sidebar_login_form"):
                pass_input = st.text_input("Sandi Admin", type="password", placeholder="Password...")
                c_submit, c_cancel = st.columns(2)
                submit_login = c_submit.form_submit_button("Verify", use_container_width=True)
                cancel_login = c_cancel.form_submit_button("Batal", use_container_width=True)
                
                if submit_login:
                    if pass_input == ADMIN_PASSWORD:
                        st.session_state.admin_logged_in = True
                        st.session_state.show_login_input = False
                        st.toast("Akses Admin Terbuka! 🔑", icon="🎉")
                        st.rerun()
                    else:
                        st.error("Sandi salah!")
                if cancel_login:
                    st.session_state.show_login_input = False
                    st.rerun()
    else:
        st.success("Mode Admin Aktif")
        st.info("Menu admin (Dashboard, Reservasi, Meja) sekarang tersedia di sidebar di atas.")
        if st.button("🔒 Keluar Admin", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.toast("Admin keluar.", icon="🔒")
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption(f"Session: `{st.session_state.session_id[:8]}...`")


# ─── Chat history display ─────────────────────────────────────────────────────
if not st.session_state.messages:
    with st.chat_message("assistant", avatar="🍽️"):
        st.markdown(
            "Selamat datang di **Rasa Nusantara**! 🌟\n\n"
            "Saya SARA, asisten reservasi Anda. Saya siap membantu Anda "
            "memesan meja, mengecek reservasi, atau menjawab pertanyaan "
            "tentang restoran kami.\n\n"
            "Ada yang bisa saya bantu?"
        )

for msg in st.session_state.messages:
    avatar = "🍽️" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

        if msg["role"] == "assistant" and msg.get("reservation_data"):
            show_reservation_card(msg["reservation_data"])


# ─── Chat input ───────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ketik pesan Anda di sini..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]

    with st.chat_message("assistant", avatar="🍽️"):
        with st.spinner("SARA sedang memproses..."):
            try:
                result = send_chat(
                    session_id=st.session_state.session_id,
                    message=prompt,
                    history=history,
                )
                reply = result.get("message", "Maaf, terjadi kesalahan.")
                reservation_data = result.get("reservation_data")

                st.markdown(reply)
                if reservation_data:
                    show_reservation_card(reservation_data)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": reply,
                    "reservation_data": reservation_data,
                })

            except Exception as e:
                err_msg = f"Maaf, saya tidak bisa memproses permintaan Anda saat ini. ({e})"
                st.error(err_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": err_msg,
                })
