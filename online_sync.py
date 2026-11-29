import json
import random
from kivy.network.urlrequest import UrlRequest

SUPABASE_URL = "https://jnivhjujbykvgxgwvafe.supabase.co"
SUPABASE_KEY = "sb_publishable_p-c66h5puQG37-r7wNNpqA_V4aZHoPx"


class SupabaseDuel:
    def __init__(self):

        self.my_id = "p1" if random.random() > 0.5 else "p2"
        self.rival_id = "p2" if self.my_id == "p1" else "p1"
        self.rival_x = 0.65
        self.rival_dist = 0.0
        self.rival_crashed = False
        self.connected = "https://" in SUPABASE_URL and "ТВОЯ" not in SUPABASE_URL

    def headers(self):
        return {
            "apikey": SUPABASE_KEY,
            "Content-Type": "application/json",
            "Prefer": "return=minimal"
        }

    def sync(self, my_x, my_dist, crashed):
        if not self.connected:
            return
        url_me = f"{SUPABASE_URL}/rest/v1/race_rooms?id=eq.{self.my_id}"
        payload = json.dumps({"x": round(my_x, 3), "dist": round(my_dist, 1), "crashed": crashed})
        UrlRequest(url_me, req_body=payload, req_headers=self.headers(), method="PATCH")

        url_rival = f"{SUPABASE_URL}/rest/v1/race_rooms?id=eq.{self.rival_id}&select=x,dist,crashed"
        UrlRequest(url_rival, req_headers=self.headers(), on_success=self.on_rival_data)

    def on_rival_data(self, req, result):
        if result and isinstance(result, list) and len(result) > 0:
            row = result.pop(0)
            self.rival_x = float(row.get("x", 0.65))
            self.rival_dist = float(row.get("dist", 0.0))
            self.rival_crashed = bool(row.get("crashed", False))
