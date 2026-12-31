
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel


# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"

load_dotenv(ENV_PATH, override=True)


# --------------------------------------------------
# STRUCTURED OUTPUT MODELS
# --------------------------------------------------

Status = Literal["Confirmed", "Unclear", "Missing"]


class Requirement(BaseModel):
    title: str
    description: str
    status: Status
    source_quote: str = ""
    reason: str = ""


class VagueTerm(BaseModel):
    term: str
    source_quote: str
    explanation: str
    clarification: str


class Question(BaseModel):
    question: str
    priority: Literal["High", "Medium", "Low"]
    reason: str



class EditableBrief(BaseModel):
    project_title: str
    project_goal: str
    target_audience: str
    scope: str
    features: str
    pages_or_sections: str
    content_responsibility: str
    timeline: str
    budget: str
    acceptance_criteria: str
    responsibilities: str


class BriefReadyResult(BaseModel):
    project_overview: str
    requirements: list[Requirement]
    vague_terms: list[VagueTerm]
    missing_decisions: list[str]
    scope_risks: list[str]
    brief: EditableBrief
    checklist: list[str]
    questions: list[Question]



# --------------------------------------------------
# AI ANALYSIS FUNCTION
# --------------------------------------------------

def analyze_request(text: str) -> BriefReadyResult:

    # Reload environment variables from this project's .env
    load_dotenv(ENV_PATH, override=True)

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini").strip()

    # Safe diagnostic: never print the actual API key
    print(
        f"Analyzer file: {Path(__file__).resolve()} | "
        f".env exists: {ENV_PATH.exists()} | "
        f"API key loaded: {bool(api_key)} | "
        f"Model: {model}"
    )

    if not api_key:
        raise RuntimeError(
            f"OpenAI API key is not configured. "
            f"Please check your .env file at: {ENV_PATH}"
        )

    if not text or not text.strip():
        raise ValueError("Please enter a project request to analyze.")

    # Create the OpenAI client
    client = OpenAI(
        api_key=api_key,
        timeout=120.0,
        max_retries=2
    )

    # --------------------------------------------------
    # ANALYSIS PROMPT
    # --------------------------------------------------

    prompt = f"""
You are BriefReady, a professional project requirements
analyst who helps clients and developers understand
project requests before development begins.

Analyze the client's original project request carefully.

ORIGINAL CLIENT REQUEST:
{text}

YOUR TASK:
Create a clear and practical requirements analysis.

RULES:

1. Never invent client requirements.
2. Confirmed means explicitly stated by the client.
3. Unclear means mentioned but insufficiently defined.
4. Missing means an important decision is absent.
5. Use exact source phrases for confirmed and unclear items.
6. Never fabricate source quotes.
7. Missing items must not be presented as confirmed.
8. Use "To be confirmed" for unresolved brief fields.
9. Identify vague terms and explain why clarification is needed.
10. Generate short, prioritized questions for the client.
11. Generate a checklist based only on stated deliverables.
12. Avoid claiming every possible requirement is missing.
13. Do not make assumptions about the client's industry or goals.
14. Keep the output practical, concise, and understandable.
15. Include useful scope risks without inventing facts.
16. Separate confirmed information from assumptions.
17. If a detail is not present in the request, do not guess it.
18. Use source quotes only when the exact wording exists.
19. Identify decisions that should be confirmed before development.
20. Make the project overview understandable to a developer
    and a non-technical client.

OUTPUT SECTIONS:

- Project overview
- Requirements classified as Confirmed, Unclear, or Missing
- Vague terms and their explanations
- Missing decisions
- Scope risks
- Editable project brief fields
- Deliverables checklist
- Prioritized questions for the client

Return a structured analysis matching the required schema.
"""

    # --------------------------------------------------
    # CALL OPENAI AND PARSE STRUCTURED RESPONSE
    # --------------------------------------------------

    response = client.responses.parse(
        model=model,
        input=prompt,
        text_format=BriefReadyResult
    )

    result = response.output_parsed

    if result is None:
        raise RuntimeError(
            "OpenAI returned an empty analysis result. "
            "Please try again."
        )

    return result
