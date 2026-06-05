import re
import asyncio
from tenacity import retry, wait_fixed, stop_after_attempt, RetryError
from langchain_openai import ChatOpenAI
from browser_use import Agent, Browser

from src.graph.state import AgentState

class CustomChatOpenAI(ChatOpenAI):
    model_config = {'extra': 'allow'}
    
    @property
    def provider(self):
        return "openai"

@retry(wait=wait_fixed(2), stop=stop_after_attempt(3))
async def _fetch_price_with_retry(task: str, llm) -> float:
    browser = Browser(headless=False)
    agent = Agent(
        task=task,
        llm=llm,
        browser=browser
    )
    
    try:
        history = await agent.run()
        
        try:
            result_text = history.final_result()
        except Exception:
            result_text = str(history)
            
        if not result_text:
            raise ValueError("Ajan boş sonuç döndürdü.")

        competitor_price = 0.0
        match = re.search(r'\d+[.,]\d+', result_text)
        if not match:
            match = re.search(r'\d+', result_text)
            
        if match:
            clean_price_str = match.group(0).replace(',', '.')
            try:
                competitor_price = float(clean_price_str)
                if competitor_price > 0:
                    return competitor_price
            except ValueError:
                pass
                
        raise ValueError("Sonuç içinde geçerli bir fiyat bulunamadı.")
    finally:
        try:
            await browser.close()
        except AttributeError:
            pass

async def run_scouter_agent(state: AgentState) -> dict:
    """
    Scouter Agent: Verilen URL'ye giderek ürünün fiyatını bulur.
    """
    llm = CustomChatOpenAI(model="gpt-4o", temperature=0.0)
    task = f"Go to {state.input_url}, find the price of the product, and extract it as a clean float number. Do not include currency symbols."
    
    logs = state.logs.copy()
    competitor_price = 0.0
    
    try:
        competitor_price = await _fetch_price_with_retry(task, llm)
        logs.append(f"Scouter Agent: Found competitor price {competitor_price}")
    except RetryError:
        logs.append("Scouter Agent CRITICAL: Failed after 3 retries.")
        competitor_price = 0.0
    except Exception as e:
        logs.append(f"Scouter Agent CRITICAL: Failed after 3 retries. Exception: {e}")
        competitor_price = 0.0
        
    return {
        "competitor_price": competitor_price,
        "logs": logs
    }
