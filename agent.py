import os
import base64
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from langchain_experimental.agents import create_pandas_dataframe_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()

def build_agent(df):
    # Fetch your key from the .env file
    raw_key = os.getenv("OPENAI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    
    if not raw_key:
        raise ValueError("API Key not found! Please check your .env file layout.")
        
    # Force inject it into the exact environment variable name LangChain expects
    os.environ["GOOGLE_API_KEY"] = raw_key
    
    # Initialize the LLM without passing a manual parameter, relying on the environment fallback
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", 
        temperature=0
    )
    
    agent = create_pandas_dataframe_agent(
        llm, df, verbose=True, agent_type="tool-calling", allow_dangerous_code=True,
        prefix="You are a data expert. If asked for a chart, save it as 'chart_output.png'. Always give a short insight."
    )
    return agent

def run_analysis(agent, question):
    try:
        result = agent.invoke({"input": question})
        answer = result.get("output", "")

        chart_b64 = None
        if os.path.exists("chart_output.png"):
            with open("chart_output.png", "rb") as f:
                chart_b64 = base64.b64encode(f.read()).decode()
            os.remove("chart_output.png")

        return {"answer": answer, "chart": chart_b64, "error": None}
    except Exception as e:
        return {"answer": None, "chart": None, "error": str(e)}