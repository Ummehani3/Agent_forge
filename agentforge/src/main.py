
import asyncio

from agents import Agent, Runner, SQLiteSession, function_tool
from src.configs.llm import model


# TOOL 1: Calculator
@function_tool
def add_numbers(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# TOOL 2: Greeting
@function_tool
def greet_user(name: str) -> str:
    """Greet the user."""
    return f"Hello {name}! Welcome to your AI assistant."


# TOOL 3: Word Counter
@function_tool
def count_words(text: str) -> int:
    """Count words in a sentence."""
    return len(text.split())


# TOOL 4: Task Planner
@function_tool
def plan_task(goal: str) -> str:
    """Create a planning framework for achieving a goal."""

    return (
        f"Create a plan for this goal: {goal}. "
        "Break it into small steps, identify priorities, "
        "list required resources, and suggest how to track progress."
    )


# CREATE AGENT
agent = Agent(
    name="Research Assistant",

    instructions=(
        "You are a helpful AI assistant. "
        "Use your tools whenever useful. "
        "When the user asks for a plan, use the plan_task tool "
        "and create a clear, practical step-by-step plan. "
        "Explain in simple language."
    ),

    model=model,

    tools=[
        add_numbers,
        greet_user,
        count_words,
        plan_task
    ]
)


# MAIN FUNCTION
async def main():

    print("Welcome to AI Research Assistant!")
    print("Type 'exit' to stop the agent.")

    # Conversation Memory
    session = SQLiteSession("agentforge_fresh")

    # Chat Loop
    while True:

        question = input("\nYou: ")

        if question.lower() == "exit":
            print("Goodbye!")
            break

        # Error Handling
        try:

            result = await Runner.run(
                agent,
                question,
                session=session
            )

            print("\nAI:", result.final_output)

        except Exception as e:

            print("\nSorry! Something went wrong.")
            print("Error:", e)


# Run Program
if __name__ == "__main__":
    asyncio.run(main())
