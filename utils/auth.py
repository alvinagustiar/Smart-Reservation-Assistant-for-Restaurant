import streamlit as st
from utils.style_loader import load_css
from config.settings import ADMIN_PASSWORD

def check_admin_login():
    """Verify admin session and display a premium login screen if not authenticated."""
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

    if not st.session_state.admin_logged_in:
        # Load external stylesheet
        load_css("main.css")
        
        # Inject page-specific override to hide sidebar navigation
        st.markdown(
            """
            <style>
                [data-testid="stSidebarNav"] {
                    display: none;
                }
            </style>
            """,
            unsafe_allow_html=True,
        )

        # Draw a beautiful centered card using Columns
        _, center_col, _ = st.columns([1, 2, 1])

        with center_col:
            st.markdown(
                """
                <div class="login-card">
                    <div class="login-logo">🍽️</div>
                    <div class="login-header">SARA Admin Portal</div>
                    <div class="login-subheader">Silakan masukkan kata sandi admin Rasa Nusantara</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Form login
            with st.form("admin_login_form", clear_on_submit=False):
                password = st.text_input(
                    "Kata Sandi Admin",
                    type="password",
                    placeholder="Masukkan sandi...",
                    label_visibility="collapsed",
                )
                submit = st.form_submit_button("Masuk Sistem 🔓", use_container_width=True)

                if submit:
                    if password == ADMIN_PASSWORD:
                        st.session_state.admin_logged_in = True
                        st.toast("Login admin berhasil! 🔑", icon="🎉")
                        st.rerun()
                    else:
                        st.error("Kata sandi salah! Coba lagi.")

            st.markdown("<br><p style='text-align:center; color:#999; font-size:12px;'>Kembali ke <a href='/' target='_self' style='color:#FF6B35; font-weight:bold; text-decoration:none;'>Halaman Chat Publik</a></p>", unsafe_allow_html=True)
            st.stop()

