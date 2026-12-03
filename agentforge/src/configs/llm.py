
import os

from dotenv import load_dotenv
from openai import AsyncOpenAI

from agents import (
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)

# Load environment variables from .env
load_dotenv()

# Disable OpenAI tracing
set_tracing_disabled(True)

# Environment variables
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b")

# Validate API key
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing in .env")

# Create Groq client
groq_client = AsyncOpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)

# Configure AI model
model = OpenAIChatCompletionsModel(
    model=MODEL_NAME,
    openai_client=groq_client,
)
