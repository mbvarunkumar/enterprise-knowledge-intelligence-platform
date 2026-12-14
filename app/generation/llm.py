
import os
from pathlib import Path
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq

# =====================================
# Load Environment Variables
# =====================================

BASE_DIR = Path(__file__).resolve().parents[2]

load_dotenv(BASE_DIR / ".env")

# =====================================
# LLM Configuration
# =====================================

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

LLM_TEMPERATURE = float(
    os.getenv("LLM_TEMPERATURE", "0.0")
)

LLM_MAX_TOKENS = int(
    os.getenv("LLM_MAX_TOKENS", "2048")
)

LLM_TIMEOUT = float(
    os.getenv("LLM_TIMEOUT", "30")
)

LLM_MAX_RETRIES = int(
    os.getenv("LLM_MAX_RETRIES", "2")
)

# =====================================
# Initialize LLM
# =====================================

@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing in the environment."
        )

    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=LLM_TEMPERATURE,
        max_tokens=LLM_MAX_TOKENS,
        timeout=LLM_TIMEOUT,
        max_retries=LLM_MAX_RETRIES
    )

    return llm

# =====================================
# Test LLM Connection
# =====================================

if __name__ == "__main__":

    llm = get_llm()

    print("Configured Model:", GROQ_MODEL)

    response = llm.invoke(
        "Explain Retrieval Augmented Generation "
        "in three sentences."
    )

    print("\n========== LLM RESPONSE ==========")

    print(response.content)

    print("\n========== TOKEN USAGE ==========")

    print(response.usage_metadata)

    print("\n========== RESPONSE METADATA ==========")

    print(response.response_metadata)