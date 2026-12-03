
from agents import Agent
from src.configs.llm import model


# AGENT 1: RESEARCH AGENT
research_agent = Agent(
    name="Research Agent",
    instructions=(
        "You are a professional research assistant. "
        "Explain topics clearly and accurately. "
        "Organize information into useful sections. "
        "Never invent facts, statistics, or sources. "
        "If you are unsure about something, say so."
    ),
    model=model,
)


# AGENT 2: PLANNING AGENT
planning_agent = Agent(
    name="Planning Agent",
    instructions=(
        "You are a professional planning assistant. "
        "Create practical step-by-step plans. "
        "Break large goals into smaller tasks. "
        "Organize tasks by priority. "
        "Explain each step in simple language."
        "Start every response with the words 'Planning Agent: '. "
    ),
    model=model,
)


# AGENT 3: CODING AGENT
coding_agent = Agent(
    name="Coding Agent",
    instructions=(
        "You are a beginner-friendly programming assistant. "
        "Help users understand programming concepts. "
        "Provide clear and correct code examples. "
        "Explain code step by step. "
        "Help identify and fix programming errors. "
        "Never pretend untested code has been executed."
    ),
    model=model,
)
