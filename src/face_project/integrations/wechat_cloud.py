from __future__ import annotations

import json
import os


class WechatCloudClient:
    """Minimal wrapper around the WeChat cloud database HTTP API."""

    base_url = "https://api.weixin.qq.com/"

    def __init__(self, app_id: str | None = None, app_secret: str | None = None, env_id: str | None = None) -> None:
        self.app_id = app_id or os.getenv("WECHAT_APP_ID")
        self.app_secret = app_secret or os.getenv("WECHAT_APP_SECRET")
        self.env_id = env_id or os.getenv("WECHAT_ENV")
        self._access_token: str | None = None

        missing = [
            name
            for name, value in (
                ("WECHAT_APP_ID", self.app_id),
                ("WECHAT_APP_SECRET", self.app_secret),
                ("WECHAT_ENV", self.env_id),
            )
            if not value
        ]
        if missing:
            missing_text = ", ".join(missing)
            raise ValueError(f"WeChat cloud integration requires environment variables: {missing_text}")

    def get_access_token(self) -> str:
        import requests

        if self._access_token:
            return self._access_token

        url = (
            f"{self.base_url}cgi-bin/token?grant_type=client_credential"
            f"&appid={self.app_id}&secret={self.app_secret}"
        )
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        payload = response.json()

        access_token = payload.get("access_token")
        if not access_token:
            raise RuntimeError(f"Failed to obtain WeChat access token: {payload}")

        self._access_token = access_token
        return access_token

    def access_database(self, action: str, query: str) -> dict:
        import requests

        url = f"{self.base_url}tcb/{action}?access_token={self.get_access_token()}"
        payload = {"env": self.env_id, "query": query}
        response = requests.post(url, data=json.dumps(payload), timeout=15)
        response.raise_for_status()
        return response.json()

    def add_record(self, collection_name: str, record: dict) -> dict:
        serialized_data = json.dumps([record], ensure_ascii=False)
        query = f"db.collection('{collection_name}').add({{data:{serialized_data}}})"
        return self.access_database("databaseadd", query)

