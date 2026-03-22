from crewai import Agent
import os
from dotenv import load_dotenv

load_dotenv()

# Configure LLM: prefer Groq (if GROQ_API_KEY), otherwise fallback to OpenAI (if OPENAI_API_KEY)
llm = None
groq_key = os.getenv("GROQ_API_KEY")
groq_model = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
openai_key = os.getenv("OPENAI_API_KEY")
openai_model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if groq_key:
    try:
        from tools.groq_llm import GroqLLM

        llm = GroqLLM(api_key=groq_key, model=groq_model)
    except Exception as e:
        print(f"Groq initialization failed (http wrapper): {e}")

if llm is None and openai_key:
    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(api_key=openai_key, model_name=openai_model)
    except Exception as e:
        print(f"OpenAI initialization_failed: {e}")

if llm is None:
    raise RuntimeError("No LLM available. Set GROQ_API_KEY or OPENAI_API_KEY in .env and ensure the required packages are installed.")

writer_agent = Agent(
    role="Technical Report Writer",
    goal="Convert research into structured report",
    backstory="Expert technical writer",
    verbose=True,
    llm=llm,
)