
import os
from pathlib import Path

from dotenv import load_dotenv
from tavily import TavilyClient

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agents import Agent, Runner, SQLiteSession, RunConfig, function_tool

from src.configs.llm import model
from src.agents import research_agent, planning_agent, coding_agent
from src.tools.image_tool import generate_image


# PROJECT PATHS
PROJECT_ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = PROJECT_ROOT / "frontend"
IMAGES_DIR = PROJECT_ROOT / "generated_images"

load_dotenv(PROJECT_ROOT / ".env")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing in .env")

tavily_client = TavilyClient(api_key=TAVILY_API_KEY)


# FASTAPI APP
app = FastAPI(title="AgentForge AI")


# CHAT SESSION
session = SQLiteSession("agentforge_fresh")


# REQUEST MODEL
class ChatRequest(BaseModel):
    message: str


# CALCULATOR
@function_tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# GREETING
@function_tool
def greet_user(name: str) -> str:
    """Greet the user."""
    return f"Hello {name}! Welcome to your AI assistant."


# WEB SEARCH
@function_tool
def web_search(query: str) -> str:
    """Search the internet for information."""

    response = tavily_client.search(
        query=query,
        search_depth="basic",
        max_results=5,
    )

    results = response.get("results", [])

    if not results:
        return "No search results found."

    search_results = []

    for item in results:
        search_results.append(
            f"Title: {item.get('title', 'No title')}\n"
            f"URL: {item.get('url', 'No URL')}\n"
            f"Content: {item.get('content', 'No content')}\n"
        )

    return "\n".join(search_results)


# WORD COUNTER
@function_tool
def count_words(text: str) -> int:
    """Count words in a sentence."""
    return len(text.split())


# SPECIALIST AGENTS
@function_tool
async def ask_research_agent(task: str) -> str:
    """Send a task to the Research Agent."""
    result = await Runner.run(research_agent, task)
    return result.final_output


@function_tool
async def ask_planning_agent(task: str) -> str:
    """Send a task to the Planning Agent."""
    result = await Runner.run(planning_agent, task)
    return result.final_output


@function_tool
async def ask_coding_agent(task: str) -> str:
    """Send a task to the Coding Agent."""
    result = await Runner.run(coding_agent, task)
    return result.final_output


# MAIN AGENT
agent = Agent(
    name="Main Agent",
    instructions=(
        "You are the main AI assistant for AgentForge. "
        "Use web_search for internet research. "
        "Use ask_research_agent for research tasks. "
        "Use ask_planning_agent for planning tasks. "
        "Use ask_coding_agent for coding tasks. "
        "Use add_numbers for calculations. "
        "Use greet_user for greetings. "
        "Use count_words for word counting. "
        "Use generate_image for image creation requests. "
        "Explain answers in simple language. "
        "Never invent search results or sources."
    ),
    model=model,
    tools=[
        add_numbers,
        greet_user,
        web_search,
        count_words,
        ask_research_agent,
        ask_planning_agent,
        ask_coding_agent,
        generate_image,
    ],
)
# --- GUARDRAIL FUNCTION ---
def check_guardrails(text: str, is_input: bool = True) -> bool:
    """Check karta hai ki text safe hai ya nahi."""
    banned_words = ["hack", "steal", "password", "credit card", "bomb", "kill", "illegal"]
    
    text_lower = text.lower()
    
    for word in banned_words:
        if word in text_lower:
            return False
            
    if is_input and len(text) > 1000:
        return False
        
    return True

# CHAT API
@app.post("/api/chat")
async def chat(request: ChatRequest):

    question = request.message.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message."
        )

    try:
        result = await Runner.run(
            agent,
            question,
            session=session,
            run_config=RunConfig(tracing_disabled=True),
        )

        return {"reply": str(result.final_output)}

    except Exception as error:
        print("AgentForge error:", error)

        raise HTTPException(
            status_code=500,
            detail="AgentForge could not process your message."
        )


# HEALTH CHECK
@app.get("/api/health")
async def health():
    return {"status": "AgentForge is running"}


# GENERATED IMAGES
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

app.mount(
    "/generated_images",
    StaticFiles(directory=str(IMAGES_DIR)),
    name="generated_images",
)


# FRONTEND
if not FRONTEND_DIR.exists():
    raise RuntimeError("Frontend folder not found.")
app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static",
)

app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend",
)