from typing import Optional
from pydantic import BaseModel

class AgentState(BaseModel):
    input_url: str
    product_name: Optional[str] = None
    current_price: Optional[float] = None
    competitor_price: Optional[float] = None
    price_action: Optional[str] = None
    suggested_price: Optional[float] = None
    status: Optional[str] = None
    logs: list[str] = []
