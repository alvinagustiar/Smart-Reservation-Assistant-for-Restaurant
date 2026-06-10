# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is the **Streamlit frontend** for SARA (Smart Automated Reservation Assistant) — a customer-facing AI chatbot and admin dashboard for restaurant "Rasa Nusantara". It is a pure UI layer: all business logic and data live in a separate FastAPI backend (at `../` in the monorepo or at `http://localhost:8000` by default). The two repos are independent; start the backend first.

## Commands

```powershell
# IMPORTANT: always use "python -m pip", NOT "pip.exe" — the venv pip.exe has a stale path
python -m venv venv
venv\Scripts\activate
python -m pip install -r requirements.txt

# Run (default port 8501)
python -m streamlit run app.py --server.port 8501
```

- Runs at http://localhost:8501.
- Backend must be running at `http://localhost:8000` (or override `API_BASE_URL` in `config/settings.py`).
- No test suite or linter configured.

## Architecture

**Entry point:** `app.py` renders the public chat page. Admin pages are Streamlit multipage files under `pages/` and are hidden from the sidebar nav until the user authenticates.

**Request flow:** All Streamlit pages → `utils/api.py` → FastAPI backend. `utils/api.py` builds every URL from `config.settings.API_BASE_URL` and raises on non-2xx responses.

**Module layout:**
- `config/settings.py` — `API_BASE_URL`, `RESTAURANT_NAME`, `ADMIN_PASSWORD` (default `"admin123"`, change here for all pages)
- `utils/api.py` — thin HTTP wrappers for every backend endpoint (chat, reservations, tables, stats, analytics)
- `utils/auth.py` — `check_admin_login()`: call at the very top of every admin page to block unauthenticated access; it renders a login screen and calls `st.stop()`
- `utils/style_loader.py` — `load_css(filename)`: reads from `styles/` and injects via `st.markdown`
- `components/chat.py` — `show_reservation_card(data)`: renders an HTML summary card after SARA confirms a booking
- `pages/1_Dashboard.py` — analytics KPIs + 6 Plotly charts (daily trend, status distribution, area, channel, monthly, revenue)
- `pages/2_Reservasi.py` — reservation list with date-range filter, status filter, text search, CSV export, manual booking form, full edit form, and delete with double-confirm
- `pages/3_Meja.py` — table grid grouped by area (indoor/outdoor/vip) with add/edit/delete; edit mode stores target table in `st.session_state.edit_table_data`
- `styles/main.css` — global chat UI, sidebar, and login card styles
- `styles/admin.css` — table card colors and status badge styles

**Admin auth pattern:** Session state key `admin_logged_in` is set in `app.py` (sidebar login) and validated by `utils/auth.py::check_admin_login()` in each page. Sidebar nav for admin pages is hidden via CSS until `admin_logged_in` is `True`.

**Data refresh pattern:** After any mutation (create/update/delete), call `st.cache_data.clear()` then `st.rerun()`.

## Conventions

- All user-facing copy (labels, messages, errors) is in **Bahasa Indonesia**.
- Admin password and API URL are in `config/settings.py` — not env vars, not hardcoded elsewhere.
- `utils/api.py` is the single place for HTTP calls — do not call `requests` directly in pages.
- `load_css` is called at the top of pages that need custom styling; `check_admin_login()` is always first.
