import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn


import src.config

from src.tools.db_tool import get_product_price
from src.graph.workflow import app as workflow_app

app = FastAPI(
    title="Price Agent Orchestrator API",
    description="Production-ready API for AI-driven price optimization.",
    version="1.0.0"
)

class PriceCheckRequest(BaseModel):
    product_name: str
    input_url: str

class PriceCheckResponse(BaseModel):
    product_name: str
    input_url: str
    current_price: float
    competitor_price: float
    price_action: str
    suggested_price: float
    status: str
    logs: list[str]

@app.post("/api/v1/price-check", response_model=PriceCheckResponse)
async def price_check(request: PriceCheckRequest):
    try:
        # 1. Mevcut ürün fiyatını DB'den çek
        mevcut_fiyat = get_product_price(request.product_name)
        
        # 2. State'i başlat
        initial_state = {
            "input_url": request.input_url,
            "product_name": request.product_name,
            "current_price": mevcut_fiyat,
            "competitor_price": 0.0,
            "price_action": "",
            "suggested_price": 0.0,
            "status": "STARTING",
            "logs": []
        }
        
        # 3. LangGraph workflow'u asenkron olarak tetikle
        final_state = await workflow_app.ainvoke(initial_state)
        
        # 4. Sonuçları Response objesi olarak dön
        return PriceCheckResponse(
            product_name=final_state.get("product_name", request.product_name),
            input_url=final_state.get("input_url", request.input_url),
            current_price=final_state.get("current_price", mevcut_fiyat),
            competitor_price=final_state.get("competitor_price", 0.0),
            price_action=final_state.get("price_action", ""),
            suggested_price=final_state.get("suggested_price", 0.0),
            status=final_state.get("status", "FAILED"),
            logs=final_state.get("logs", [])
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("src.app:app", host="0.0.0.0", port=8000, reload=True)
