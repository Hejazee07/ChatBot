from langchain_mistralai import ChatMistralAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from app.config.settings import settings


mistral = ChatMistralAI(model_name="mistral-small-latest", api_key=settings.MISTRAL_API_KEY)

llama = ChatGroq(model="llama-3.3-70b-versatile", api_key=settings.LLAMA_API_KEY)

gemini = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", api_key=settings.GEMINI_API_KEY)

async def process_waterfall_llm(model_choice: str, context: list):
    """
    Waterfall router: Attempts primary choice, falls back to Mistral on failure.
    """
    # 1. Normalize the input to lowercase
    normalized_choice = model_choice.lower()
    
    model_map = {
        "mistral": mistral, 
        "llama3": llama, 
        "gemini": gemini
    }
    
    primary_model = model_map.get(normalized_choice, mistral)
    
    try:
        response = await primary_model.ainvoke(context)
        return {
            "ai_reply": response.content,
            "actual_model_name": primary_model.model,
            "notice": None
        }
    except Exception as e:
        print(f"Primary model failed: {e}")
        fallback_response = await mistral.ainvoke(context)
        return {
            "ai_reply": fallback_response.content,
            "actual_model_name": mistral.model,
            "notice": f"Primary model '{model_choice}' failed. Routed to Mistral."
        }