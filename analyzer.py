
import os
import json
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field


# Load API key from local .env file
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(ENV_PATH, override=True)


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


class BriefDraft(BaseModel):
    project_name: str
    project_overview: str
    goals: str
    target_users: str
    confirmed_features: str
    deliverables: str
    constraints: str
    timeline: str
    responsibilities: str
    acceptance_criteria: str


class BriefReadyResult(BaseModel):
    project_overview: str
    requirements: list[Requirement]
    vague_terms: list[VagueTerm]
    missing_decisions: list[str]
    scope_risks: list[str]
    brief: BriefDraft
    checklist: list[str]
    questions: list[Question]


def analyze_request(text: str) -> BriefReadyResult:
    """
    Analyze a client's project request using Gemini AI.
    Returns a structured BriefReady project review.
    """

    text = text.strip()

    if not text:
        raise ValueError("Please enter a project request.")

    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError(
            f"Gemini API key is not configured. "
            f"Check the GEMINI_API_KEY environment variable. "
            f"Local .env path: {ENV_PATH}"
        )

    client = genai.Client(api_key=api_key)

    model_name = os.getenv(
        "GEMINI_MODEL",
        "gemini-2.5-flash"
    )

    prompt = f"""
You are BriefReady, a careful project requirements analyst.

Analyze the following client project request.

ORIGINAL REQUEST:
{text}

YOUR TASK:
Create a structured project brief review.

RULES:
1. Never invent client requirements.
2. Confirmed means explicitly stated by the client.
3. Unclear means mentioned but insufficiently defined.
4. Missing means an important decision is absent.
5. Use exact source phrases for confirmed and unclear items.
6. Never fabricate a source quote.
7. Missing items must not be presented as confirmed.
8. Use "To be confirmed" for unresolved brief fields.
9. Identify vague terms and explain why they need clarification.
10. Generate short, prioritized questions for the client.
11. Generate a checklist based only on stated deliverables.
12. Avoid claiming every possible requirement is missing.
13. Do not assume the client's industry, goals or audience.
14. Keep the output practical and concise.
15. Include useful scope risks but do not invent facts.
16. If a date, budget, page count, feature or responsibility
    is not stated, do not invent it.
17. The project brief must clearly separate known details
    from details that require client confirmation.
18. Preserve the original request's meaning.
19. Source quotes must be copied exactly from the request.
20. A short request may produce several missing decisions,
    but do not treat these missing decisions as requirements.

Return a complete result matching the supplied schema.
"""

    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config={
            "response_mime_type": "application/json",
            "response_schema": BriefReadyResult,
            "temperature": 0.2,
        },
    )

    # First try the SDK's parsed structured response
    if response.parsed is not None:
        return BriefReadyResult.model_validate(response.parsed)

    # Fallback: validate the generated JSON text
    if response.text:
        return BriefReadyResult.model_validate_json(response.text)

    raise RuntimeError(
        "Gemini returned an empty response. Please try again."
    )
