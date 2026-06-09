import os
import streamlit as st

def load_css(css_file_name: str):
    """Load a CSS file from the styles/ directory and inject it into the Streamlit app."""
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    css_path = os.path.join(current_dir, "styles", css_file_name)
    
    if os.path.exists(css_path):
        try:
            with open(css_path, "r", encoding="utf-8") as f:
                st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading CSS: {e}")
    else:
        st.warning(f"CSS stylesheet not found: {css_file_name}")
