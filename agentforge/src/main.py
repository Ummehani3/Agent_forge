
import asyncio
import os

from dotenv import load_dotenv
from tavily import TavilyClient

from agents import Agent, Runner, SQLiteSession, RunConfig, function_tool

from src.configs.llm import model
from src.agents import research_agent, planning_agent, coding_agent


# LOAD ENVIRONMENT VARIABLES
load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

if not TAVILY_API_KEY:
    raise ValueError("TAVILY_API_KEY is missing in .env")

tavily_client = TavilyClient(api_key=TAVILY_API_KEY)


# TOOL 1: CALCULATOR
@function_tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# TOOL 2: GREETING
@function_tool
def greet_user(name: str) -> str:
    """Greet the user."""
    return f"Hello {name}! Welcome to your AI assistant."


# TOOL 3: WEB SEARCH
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


# TOOL 4: WORD COUNTER
@function_tool
def count_words(text: str) -> int:
    """Count words in a sentence."""
    return len(text.split())


# SPECIALIST AGENT WRAPPERS

@function_tool
async def ask_research_agent(task: str) -> str:
    """Send a research task to the Research Agent."""

    result = await Runner.run(
        research_agent,
        task,
    )

    return result.final_output


@function_tool
async def ask_planning_agent(task: str) -> str:
    """Send a planning task to the Planning Agent."""

    result = await Runner.run(
        planning_agent,
        task,
    )

    return result.final_output


@function_tool
async def ask_coding_agent(task: str) -> str:
    """Send a coding task to the Coding Agent."""

    result = await Runner.run(
        coding_agent,
        task,
    )

    return result.final_output


# MAIN AGENT
agent = Agent(
    name="Main Agent",

    instructions=(
        "You are the main AI assistant for AgentForge. "

        "For current information and internet research, "
        "use the web_search tool. Include source URLs. "

        "For general research questions, use ask_research_agent. "

        "For step-by-step plans, use ask_planning_agent. "

        "For programming and coding questions, use ask_coding_agent. "

        "For calculations, use add_numbers. "

        "For greetings, use greet_user. "

        "For word counting, use count_words. "

        "Choose the appropriate specialist when needed. "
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
    ],
)


# MAIN FUNCTION
async def main():

    print("=" * 40)
    print("Welcome to AgentForge!")
    print("Multiple Agents are enabled.")
    print("Type 'exit' to stop the agent.")
    print("=" * 40)

    session = SQLiteSession("agentforge_fresh")

    while True:

        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            print("Goodbye!")
            break

        if not question:
            continue

        try:
            result = await Runner.run(
                agent,
                question,
                session=session,
                run_config=RunConfig(
                    tracing_disabled=True
                ),
            )

            print("\nAI:", result.final_output)

        except Exception as e:
            print("\nSorry! Something went wrong.")
            print("Error:", e)


# RUN PROGRAM
if __name__ == "__main__":
    asyncio.run(main())
