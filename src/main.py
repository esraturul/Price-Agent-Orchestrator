import asyncio
import json
import os
from dotenv import load_dotenv

from src.tools.db_tool import get_product_price
from src.graph.workflow import app

def init_mock_db():
    """Test için products.json yoksa oluşturur."""
    if not os.path.exists("products.json"):
        with open("products.json", "w", encoding="utf-8") as f:
            json.dump({"Python_Book": 120.0}, f, indent=4)
        print("Mock products.json dosyası oluşturuldu.")

async def main():
   
    load_dotenv()
    
 
    init_mock_db()
    
   
    test_product_name = "Python_Book"
    test_input_url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    
  
    mevcut_fiyat = get_product_price(test_product_name)
    
    print(f"\n=== FİYAT OPTİMİZASYON ORKESTRASYONU BAŞLIYOR ===")
    print(f"Ürün: {test_product_name}")
    print(f"Sistemimizdeki Fiyat: £{mevcut_fiyat}")
    print(f"Rakip URL: {test_input_url}")
    print("================================================\n")
    print("Ajanlar çalıştırılıyor... (Tarayıcı penceresi açılacaktır, lütfen bekleyin)\n")
    
    
    initial_state = {
        "input_url": test_input_url,
        "product_name": test_product_name,
        "current_price": mevcut_fiyat,
        "competitor_price": 0.0,
        "price_action": "",
        "suggested_price": 0.0,
        "status": "STARTING",
        "logs": []
    }
    
    # 5. Akışı (Workflow) başlatıyoruz
    final_state = await app.ainvoke(initial_state)
    
    # 6. Sonuçları ekrana basıyoruz
    print("\n=== SÜREÇ TAMAMLANDI ===")
    print(f"Son Durum (Status)    : {final_state.get('status')}")
    print(f"Rakip Fiyatı          : £{final_state.get('competitor_price')}")
    print(f"Ajan Kararı           : {final_state.get('price_action')}")
    print(f"Önerilen Yeni Fiyat   : £{final_state.get('suggested_price')}")
    
    print("\n--- İŞLEM LOGLARI ---")
    for idx, log in enumerate(final_state.get('logs', []), 1):
        print(f"{idx}. {log}")

if __name__ == "__main__":
    asyncio.run(main())
