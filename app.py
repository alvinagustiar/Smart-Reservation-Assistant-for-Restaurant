import streamlit as st
import uuid
import base64
import os
from utils.api import send_chat, get_chat_history
from components.chat import show_reservation_card
from utils.style_loader import load_css
from config.settings import ADMIN_PASSWORD

def get_base64_image(image_path):
    try:
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode("utf-8")
    except:
        return ""


st.set_page_config(
    page_title="SARA — Smart Reservation Assistant",
    page_icon=":material/restaurant:",
    layout="centered",
    initial_sidebar_state="collapsed",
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



# ─── Pro AI Top Navigation Bar ─────────────────────────────────────────────────
logo_path = os.path.join(os.path.dirname(__file__), "assets", "sara_logo.png")
logo_b64 = get_base64_image(logo_path)
img_tag = f'<img src="data:image/png;base64,{logo_b64}" style="width: 44px; height: 44px; border-radius: 10px; box-shadow: 0 2px 5px rgba(0,0,0,0.06); object-fit: cover;">' if logo_b64 else '<div style="width:44px;height:44px;background:#EAEAEA;border-radius:10px;"></div>'

st.markdown(
    f"""
    <div class="pro-top-nav" style="
        display: flex; 
        align-items: center; 
        justify-content: space-between;
        padding: 16px 0 12px 0; 
        border-bottom: 1px solid #EAEAEA;
    ">
        <div style="display: flex; align-items: center; gap: 14px;">
            {img_tag}
            <div>
                <div style="font-weight: 800; font-size: 20px; color: #0D0D0D; font-family: 'Outfit', sans-serif; letter-spacing: -0.5px; line-height: 1;">
                    SARA
                </div>
                <div style="font-size: 12px; color: #8E8E8E; font-weight: 500; margin-top: 4px; display: flex; align-items: center; gap: 4px;">
                    <span style="color: #28A745; font-size: 10px;">●</span> Online • AI Assistant
                </div>
            </div>
        </div>
        <div style="font-size: 12px; color: #666; font-weight: 600; background-color: #F9F9F8; padding: 6px 14px; border-radius: 20px; border: 1px solid #EAEAEA;">
            Rasa Nusantara
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


# ─── Sidebar Clean & Efficient ────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<h3 style='margin-top:0; padding-top:0;'>Tentang SARA</h3>", unsafe_allow_html=True)
    st.markdown(
        "SARA adalah asisten reservasi cerdas yang siap membantu Anda "
        "memesan meja di Rasa Nusantara."
    )
    
    st.markdown("**SARA dapat membantu:**")
    st.markdown("- :material/event: Reservasi meja")
    st.markdown("- :material/search: Cek status")
    st.markdown("- :material/cancel: Pembatalan")
    
    st.markdown("<br>", unsafe_allow_html=True)
    if st.button(":material/delete: Percakapan Baru", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.last_reservation = None
        st.rerun()
        
    if st.session_state.admin_logged_in:
        st.markdown("<br>", unsafe_allow_html=True)
        st.success("Mode Admin Aktif")
        st.info("Menu admin (Dashboard, Reservasi, Meja) tersedia di atas.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption(f"Session: `{st.session_state.session_id[:8]}...`")

# ─── Floating Admin Login (Top Right) ──────────────────────────────────────────
if not st.session_state.admin_logged_in:
    with st.popover(":material/login: Masuk Admin"):
        st.markdown("**Verifikasi Admin**")
        pass_input = st.text_input("Kata Sandi", type="password", label_visibility="collapsed", placeholder="Sandi...")
        if st.button("Verifikasi", use_container_width=True):
            if pass_input == ADMIN_PASSWORD:
                st.session_state.admin_logged_in = True
                st.toast("Akses Admin Terbuka!")
                st.rerun()
            else:
                st.error("Sandi salah!")
else:
    with st.popover(":material/logout: Keluar Admin"):
        if st.button("Konfirmasi Keluar", use_container_width=True):
            st.session_state.admin_logged_in = False
            st.toast("Admin keluar.")
            st.rerun()


# ─── Chat input & Suggestion Trigger ───────────────────────────────────────────
if "pending_prompt" not in st.session_state:
    st.session_state.pending_prompt = None

prompt = st.chat_input("Tanya SARA sesuatu...")

if st.session_state.pending_prompt:
    prompt = st.session_state.pending_prompt
    st.session_state.pending_prompt = None

if prompt:
    # Process user prompt immediately so state reflects it
    st.session_state.messages.append({"role": "user", "content": prompt})

# ─── Chat history display & ChatGPT Start Layout ───────────────────────────────
if not st.session_state.messages:
    # Large centered greeting
    st.markdown(
        """
        <div style="text-align: center; margin-top: 14vh; margin-bottom: 6vh;">
            <h1 style="font-size: 36px; font-weight: 700; color: #0D0D0D; font-family: 'Outfit', sans-serif; letter-spacing: -1px; margin-bottom: 10px;">
                Ada yang bisa SARA bantu?
            </h1>
            <p style="color: #666; font-size: 16px; font-family: 'Inter', sans-serif;">
                Silakan pilih opsi cepat di bawah atau kirim pesan baru untuk memesan meja restoran.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Recommendation cards side-by-side
    col1, col2 = st.columns(2)
    with col1:
        if st.button(":material/calendar_add_on: Buat Reservasi Baru", use_container_width=True):
            st.session_state.pending_prompt = "Saya ingin membuat reservasi meja baru di Rasa Nusantara."
            st.rerun()
    with col2:
        if st.button(":material/search: Cek Status Reservasi", use_container_width=True):
            st.session_state.pending_prompt = "Saya ingin mengecek status reservasi saya."
            st.rerun()

else:
    # Display message history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("reservation_data"):
                show_reservation_card(msg["reservation_data"])

if prompt:
    history = [
        {"role": m["role"], "content": m["content"]}
        for m in st.session_state.messages[:-1]
    ]

    with st.chat_message("assistant"):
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

# Centered footer disclaimer pushed below the chat input
st.markdown(
    "<div class='footer-disclaimer'>"
    "SARA dapat membuat kesalahan. Harap periksa kembali informasi penting."
    "</div>",
    unsafe_allow_html=True
)

