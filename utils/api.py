import requests
from typing import Optional
from config.settings import API_BASE_URL

BASE_URL = API_BASE_URL


def _url(path: str) -> str:
    return f"{BASE_URL}{path}"


# ─── Chat ────────────────────────────────────────────────────────────────────

def send_chat(session_id: str, message: str, history: list) -> dict:
    resp = requests.post(_url("/api/chat/"), json={
        "session_id": session_id,
        "message": message,
        "history": history,
    }, timeout=30)
    resp.raise_for_status()
    return resp.json()


def get_chat_history(session_id: str) -> list:
    resp = requests.get(_url(f"/api/chat/history/{session_id}"), timeout=10)
    if resp.status_code == 404:
        return []
    resp.raise_for_status()
    return resp.json()


# ─── Reservations ─────────────────────────────────────────────────────────────

def get_reservations(date: Optional[str] = None, status: Optional[str] = None, search: Optional[str] = None) -> list:
    params = {}
    if date:
        params["date"] = date
    if status:
        params["status"] = status
    if search:
        params["search"] = search
    resp = requests.get(_url("/api/reservations/"), params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def create_reservation(data: dict) -> dict:
    resp = requests.post(_url("/api/reservations/"), json=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def update_reservation(reservation_id: int, data: dict) -> dict:
    resp = requests.put(_url(f"/api/reservations/{reservation_id}"), json=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def update_reservation_status(reservation_id: int, status: str) -> dict:
    resp = requests.patch(
        _url(f"/api/reservations/{reservation_id}/status"),
        params={"status": status},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def delete_reservation(reservation_id: int) -> None:
    resp = requests.delete(_url(f"/api/reservations/{reservation_id}"), timeout=10)
    resp.raise_for_status()


def get_stats() -> dict:
    resp = requests.get(_url("/api/reservations/stats"), timeout=10)
    resp.raise_for_status()
    return resp.json()


def get_analytics() -> dict:
    resp = requests.get(_url("/api/reservations/analytics"), timeout=10)
    resp.raise_for_status()
    return resp.json()


# ─── Tables ──────────────────────────────────────────────────────────────────

def get_tables(status: Optional[str] = None, location: Optional[str] = None) -> list:
    params = {}
    if status:
        params["status"] = status
    if location:
        params["location"] = location
    resp = requests.get(_url("/api/tables/"), params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def create_table(data: dict) -> dict:
    resp = requests.post(_url("/api/tables/"), json=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def update_table(table_id: int, data: dict) -> dict:
    resp = requests.put(_url(f"/api/tables/{table_id}"), json=data, timeout=10)
    resp.raise_for_status()
    return resp.json()


def update_table_status(table_id: int, status: str) -> dict:
    resp = requests.patch(
        _url(f"/api/tables/{table_id}/status"),
        params={"status": status},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()


def delete_table(table_id: int) -> None:
    resp = requests.delete(_url(f"/api/tables/{table_id}"), timeout=10)
    resp.raise_for_status()


def check_availability(date: str, time: str, party_size: int) -> list:
    resp = requests.get(_url("/api/tables/available/check"), params={
        "date": date,
        "time": time,
        "party_size": party_size,
    }, timeout=10)
    resp.raise_for_status()
    return resp.json()
