from typing import Literal
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate

from src.graph.state import AgentState

class AnalystDecision(BaseModel):
    price_action: Literal["UP", "DOWN", "HOLD"] = Field(
        description="Sadece 'UP', 'DOWN' veya 'HOLD' değerlerinden birini alabilir"
    )
    suggested_price: float = Field(
        description="Önerilen yeni fiyat"
    )
    reasoning: str = Field(
        description="Bu kararı neden verdiğinin kısa açıklaması"
    )

async def run_analyst_agent(state: AgentState) -> dict:
    """
    Analyst Agent: Mevcut fiyat ile rakip fiyatı karşılaştırıp stratejik bir karar verir.
    """
    # LLM tanımı
    llm = ChatOpenAI(model="gpt-4o-mini")
    
    # Structured output bağlama
    structured_llm = llm.with_structured_output(AnalystDecision)
    
    # Prompt hazırlığı
    system_prompt = (
        "Sen bir e-ticaret fiyat stratejisi uzmanısın. Bizim fiyatımız (current_price) ile rakip fiyatını (competitor_price) kıyasla. "
        "Rekabetçi kalabilmemiz için eğer rakip bizden ucuzsa fiyatımızı onların biraz altına çek (DOWN), "
        "eğer çok ucuzsak ve kar marjımız varsa hafifçe yukarı çekebilirsin (UP), "
        "eğer fiyatlarımız dengeliyse sabit tut (HOLD). "
        "suggested_price alanına yeni fiyatı hesaplayıp yaz."
    )
    
    human_prompt = (
        "Lütfen aşağıdaki verilere dayanarak fiyatlandırma kararını ver:\n"
        f"Ürün Adı: {state.product_name or 'Bilinmiyor'}\n"
        f"Mevcut Fiyatımız (current_price): {state.current_price}\n"
        f"Rakip Fiyatı (competitor_price): {state.competitor_price}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", human_prompt),
    ])
    
    chain = prompt | structured_llm
    
    # Chain'i asenkron olarak çalıştırıyoruz
    decision: AnalystDecision = await chain.ainvoke({})
    
    # Loglara reasoning'i ekle
    logs = state.logs.copy()
    logs.append(
        f"Analyst Agent: Action='{decision.price_action}', "
        f"Suggested Price={decision.suggested_price}. "
        f"Reasoning: {decision.reasoning}"
    )
    
    return {
        "price_action": decision.price_action,
        "suggested_price": decision.suggested_price,
        "logs": logs
    }
