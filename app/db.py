from __future__ import annotations

from typing import Any, Dict, Optional
from supabase import create_client, Client

class SupabaseRepo:
    def __init__(self, url: str, key: str, table: str):
        self.client: Client = create_client(url, key)
        self.table = table

    def save_request(self, telegram_username: str, request_number: str, payload: Optional[Dict[str, Any]] = None) -> None:
        row = {
            "telegram_username": telegram_username,
            "request_number": request_number,
            "payload": payload or {},
        }
        # Supabase insert (официальный подход: .table(...).insert(...)) :contentReference[oaicite:2]{index=2}
        self.client.table(self.table).insert(row).execute()