"""Quick end-to-end chat test."""
import httpx

BASE = "http://127.0.0.1:8000"


def main() -> None:
    with httpx.Client(timeout=90.0) as client:
        start = client.post(f"{BASE}/api/chat/start", json={}).json()
        sid = start["session_id"]
        print("START OK, session:", sid[:8])

        messages = [
            "Нужен прожектор на двор около 50 кв. метров",
            "Широкий свет на всю площадь",
            "Бюджет до 5000 рублей",
        ]
        for msg in messages:
            resp = client.post(
                f"{BASE}/api/chat",
                json={"session_id": sid, "message": msg},
            ).json()
            print(f"\nUSER: {msg}")
            print(f"BOT ({len(resp['reply'])} chars): {resp['reply'][:300]}...")
            if resp.get("products"):
                print("PRODUCTS:", [p["sku"] for p in resp["products"]])


if __name__ == "__main__":
    main()
