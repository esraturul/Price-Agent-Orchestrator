from langgraph.graph import StateGraph, START, END
from src.graph.state import AgentState
from src.agents.scouter import run_scouter_agent
from src.agents.analyst import run_analyst_agent
from src.agents.optimizer import run_optimizer_agent

async def error_handler_node(state: AgentState) -> dict:
    """
    Scouter'da hata alınırsa süreci güvenli bir şekilde sonlandıran düğüm.
    """
    logs = state.logs.copy()
    logs.append("Error Handler: Scouter failed to fetch a valid price. Aborting process.")
    return {"status": "FAILED", "logs": logs}

def route_after_scouter(state: AgentState) -> str:
    """
    Scouter ajanından sonra nereye gidileceğine karar verir.
    """
    if state.competitor_price == 0.0:
        return "error_handler"
    return "analyst"

def create_workflow():
    
    workflow = StateGraph(AgentState)
    
   
    workflow.add_node("scouter", run_scouter_agent)
    workflow.add_node("analyst", run_analyst_agent)
    workflow.add_node("optimizer", run_optimizer_agent)
    workflow.add_node("error_handler", error_handler_node)
    
   
    workflow.add_edge(START, "scouter")
    
   
    workflow.add_conditional_edges(
        "scouter",
        route_after_scouter,
        {
            "error_handler": "error_handler",
            "analyst": "analyst"
        }
    )
    
    workflow.add_edge("error_handler", END)
    workflow.add_edge("analyst", "optimizer")
    workflow.add_edge("optimizer", END)
    
    
    return workflow.compile()


app = create_workflow()
