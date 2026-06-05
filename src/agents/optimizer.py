import asyncio
from src.graph.state import AgentState
from src.tools.db_tool import update_product_price

async def run_optimizer_agent(state: AgentState) -> dict:
    """
    Optimizer Agent: Analistin kararına göre veri tabanındaki fiyatı günceller veya sabit bırakır.
    """
    logs = state.logs.copy()
    
    if state.price_action in ["UP", "DOWN"]:
        # Veritabanında (products.json) fiyatı güncelle
        success = update_product_price(state.product_name, state.suggested_price)
        if success:
            logs.append(f"Optimizer Agent: DB updated successfully with new price {state.suggested_price}")
        else:
            logs.append(f"Optimizer Agent: Failed to update DB with new price {state.suggested_price}")
    elif state.price_action == "HOLD":
        logs.append("Optimizer Agent: Price is held, no DB update needed")
    else:
        logs.append(f"Optimizer Agent: Unknown price action '{state.price_action}'")
        
    return {
        "status": "COMPLETED",
        "logs": logs
    }
