# Price Agent Orchestrator

**Price Agent Orchestrator** is an AI-driven **Multi-Agent** system that autonomously analyzes competitor pricing, evaluates market positioning, and dynamically optimizes prices in a local database (or e-commerce system).

The project is built with **LangGraph**, **Browser-Use (Playwright)**, **LangChain (OpenAI)**, and **FastAPI**, offering a production-ready, thread-safe, and resilient architecture.

## 🚀 Key Features

- **Autonomous Scouter Agent:** Uses Playwright and `browser-use` integration to open competitor product links via Chrome, read HTML structures, and accurately extract current prices.
- **Strategic Analyst Agent:** Compares the current price in the database with the competitor's price. It makes logical decisions (`UP`, `DOWN`, `HOLD`) based on market competition and suggests a new price.
- **Database Optimizer Agent:** Based on the Analyst's decision, it securely and concurrently (thread-safe) updates the local database (`products.json`) protected by `threading.Lock()`.
- **Resilient Workflow Management:** Integrates **Tenacity** for `Exponential Backoff` (automatic retries) and LangGraph **Conditional Routing** to handle page load failures on the Scouter side.
- **FastAPI Backend:** Exposes the system to clients via a clean REST API (`/api/v1/price-check`).
- **LangSmith Observability:** Full LangSmith observability integration to monitor agents' reasoning steps and token usage second by second.

## 🛠️ Technology Stack

- **Framework:** [LangGraph](https://python.langchain.com/v0.1/docs/langgraph/), [FastAPI](https://fastapi.tiangolo.com/)
- **AI (LLM):** OpenAI via `langchain-openai`
- **Web Automation:** `browser-use` (Playwright)
- **Utilities:** `tenacity` (Retry Mechanism), `pydantic` (Data Validation and Schema)

## 📦 Installation

1. **Clone the Project:**
   ```bash
   git clone https://github.com/esraturul/Price-Agent-Orchestrator.git
   cd Price-Agent-Orchestrator
   ```

2. **Install Dependencies:**
   After activating your virtual environment (Conda, venv, etc.):
   ```bash
   pip install -r requirements.txt
   ```

3. **Set Environment Variables:**
   Create a `.env` file in the project root and enter your secret keys:
   ```env
   # Required
   OPENAI_API_KEY=sk-your-openai-api-key

   # Optional (To Enable LangSmith Tracing)
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=your-langchain-key
   LANGCHAIN_PROJECT=price-agent-orchestrator
   ```

## ⚙️ Usage

To start the application at production standard (FastAPI), run the following command from the project root in your terminal:

```bash
PYTHONPATH=. uvicorn src.app:app --reload --host 0.0.0.0 --port 8000
```

### Testing the API

Once the system is active, you can test your requests via Postman, cURL, or directly from your browser using **Swagger UI** at [http://localhost:8000/docs](http://localhost:8000/docs).

**Example cURL Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/price-check" \
     -H "Content-Type: application/json" \
     -d '{
           "product_name": "Python_Book", 
           "input_url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
         }'
```

**Example JSON Response:**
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

## 📂 Project Structure

```text
price-agent-orchestrator/
├── src/
│   ├── agents/
│   │   ├── scouter.py       # Scans the web to find competitor prices
│   │   ├── analyst.py       # Logical analysis and decision agent
│   │   └── optimizer.py     # Agent that updates the database
│   ├── graph/
│   │   ├── state.py         # LangGraph AgentState data model
│   │   └── workflow.py      # Nodes, Edges, and Conditional Routing
│   ├── tools/
│   │   └── db_tool.py       # Thread-safe JSON database tool
│   ├── app.py               # FastAPI web server
│   └── config.py            # Environment variables and LangSmith config
├── products.json            # Local database (Mock)
├── requirements.txt         # Package dependencies
├── .gitignore               # Hidden files (.env, etc.)
└── README.md                # Project documentation
```
