# Price Agent Orchestrator

**Price Agent Orchestrator**, rakip fiyatlarını otonom olarak analiz eden, pazar konumlandırmasını değerlendiren ve yerel veri tabanındaki (veya e-ticaret sistemindeki) fiyatları dinamik olarak optimize eden yapay zeka tabanlı bir **Multi-Agent (Çoklu-Ajan)** sistemidir.


## 🚀 Temel Özellikler

- **Otonom Tarayıcı Ajanı (Scouter):** Playwright ve `browser-use` entegrasyonu  ürün bağlantılarını Chrome üzerinden açar, HTML yapılarını okur ve ürünün güncel fiyatını  çıkarır.
- **Stratejik Analist Ajanı (Analyst):** veri tabanındaki mevcut fiyat ile rakibin fiyatını kıyaslar. Pazar rekabetine uygun olarak mantıksal bir karar verir (`UP`, `DOWN`, `HOLD`) ve yeni bir fiyat önerir.
- **Veri Tabanı Optimize Edici (Optimizer):** Analistin verdiği karara göre, `threading.Lock()` ile korunan yerel veri tabanını (`products.json`) güvenli ve eşzamanlı (thread-safe) olarak günceller.
- **Dayanıklı Akış Yönetimi:** Scouter tarafında oluşabilecek sayfa yüklenmeme sorunlarına karşı **Tenacity** kütüphanesiyle `Exponential Backoff` (otomatik yeniden deneme) ve LangGraph **Conditional Routing** yetenekleri entegredir.
- **FastAPI Backend:**  bir REST API (`/api/v1/price-check`) üzerinden istemcilere açılmıştır.
- **LangSmith İzlenebilirliği:** Ajanların saniye saniye ne düşündüğünü, kaç token harcadığını görmek için tam kapsamlı LangSmith observability entegrasyonu mevcuttur.

## 🛠️ Kullanılan Teknolojiler

- **Framework:** [LangGraph](https://python.langchain.com/v0.1/docs/langgraph/), [FastAPI](https://fastapi.tiangolo.com/)
- **Yapay Zeka (LLM):** OpenAI  via `langchain-openai`
- **Web Otomasyonu:** `browser-use` (Playwright)
- **Yardımcı Araçlar:** `tenacity` (Retry Mekanizması), `pydantic` (Veri Doğrulama ve Şema)

## 📦 Kurulum

1. **Projeyi Klonlayın:**
   ```bash
   git clone <repo-url>
   cd price-agent-orchestrator
   ```

2. **Gerekli Kütüphaneleri Yükleyin:**
   Kendi sanal ortamınızı (Conda, venv vb.) aktif ettikten sonra:
   ```bash
   pip install -r requirements.txt
   ```

3. **Çevre Değişkenlerini Ayarlayın:**
   Proje kök dizininde bir `.env` dosyası oluşturun ve gizli anahtarlarınızı girin:
   ```env
   # Gerekli
   OPENAI_API_KEY=sk-sizin-openai-api-anahtariniz

   # İsteğe Bağlı (LangSmith Tracing Açmak İçin)
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=sizin-langchain-anahtariniz
   LANGCHAIN_PROJECT=price-agent-orchestrator
   ```

## ⚙️ Kullanım

Uygulamanın üretim standardında (FastAPI) ayağa kalkması için Uvicorn kullanıyoruz. Terminalde proje kök dizinindeyken şu komutu çalıştırın:

```bash
PYTHONPATH=. uvicorn src.app:app --reload --host 0.0.0.0 --port 8000
```

### API'yi Test Etme

Sistem aktif olduktan sonra isteklerinizi Postman, cURL veya doğrudan tarayıcınızdan **Swagger UI** [http://localhost:8000/docs](http://localhost:8000/docs) üzerinden test edebilirsiniz.

**Örnek cURL İsteği:**
```bash
curl -X POST "http://localhost:8000/api/v1/price-check" \
     -H "Content-Type: application/json" \
     -d '{
           "product_name": "Python_Book", 
           "input_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
         }'
```

**Örnek JSON Yanıtı:**
```json
{
  "product_name": "Python_Book",
  "input_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
  "current_price": 120.0,
  "competitor_price": 51.77,
  "price_action": "DOWN",
  "suggested_price": 51.50,
  "status": "COMPLETED",
  "logs": [
    "Scouter Agent: Found competitor price 51.77",
    "Analyst Agent: Decided DOWN. Suggested Price: 51.50",
    "Optimizer Agent: DB updated successfully with new price 51.5"
  ]
}
```

## 📂 Proje Yapısı

```text
price-agent-orchestrator/
├── src/
│   ├── agents/
│   │   ├── scouter.py       # Web'i tarayıp rakip fiyatı bulan ajan
│   │   ├── analyst.py       # Mantıksal analiz ve karar ajanı
│   │   └── optimizer.py     # Veritabanını güncelleyen ajan
│   ├── graph/
│   │   ├── state.py         # LangGraph AgentState veri modeli
│   │   └── workflow.py      # Node, Edge ve Conditional Routing (Akış Yönetimi)
│   ├── tools/
│   │   └── db_tool.py       # Thread-safe JSON veri tabanı aracı
│   ├── app.py               # FastAPI web sunucusu
│   └── config.py            # Çevre değişkenleri ve LangSmith yapılandırması
├── products.json            # Yerel veri tabanı (Mock)
├── requirements.txt         # Paket bağımlılıkları
├── .gitignore               # Gizli dosyalar (.env vb.)
└── README.md                # Proje dokümantasyonu
```
