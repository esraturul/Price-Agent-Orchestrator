import json
import os
import threading

DB_FILE = "products.json"
_db_lock = threading.Lock()

def _load_db() -> dict:
    """Veri tabanı dosyasını yükler, yoksa veya hatalıysa boş bir sözlük döner."""
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}

def _save_db(data: dict) -> None:
    """Verileri JSON dosyasına kaydeder."""
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_product_price(product_name: str) -> float:
    """JSON'dan ürün fiyatını okur, ürün yoksa default 100.0 döner."""
    with _db_lock:
        data = _load_db()
        return float(data.get(product_name, 100.0))

def update_product_price(product_name: str, new_price: float) -> bool:
    """JSON'daki ürün fiyatını günceller."""
    try:
        with _db_lock:
            data = _load_db()
            data[product_name] = new_price
            _save_db(data)
        return True
    except Exception as e:
        print(f"Hata oluştu: {e}")
        return False
