"""
LangGraph Tools for the HCP Interaction Agent.

Five tools are defined here, as required by the assignment:

1. log_interaction   (mandatory) - parses free text into structured fields
                                    and saves a new Interaction row.
2. edit_interaction  (mandatory) - modifies fields on an existing Interaction.
3. summarize_interaction         - LLM summary of a logged interaction, useful
                                    for quick review before a follow-up call.
4. suggest_followups             - LLM-generated next-best-actions based on
                                    the topics/outcomes of an interaction.
5. search_interactions            - looks up past interactions by HCP name,
                                    so a rep can recall history mid-conversation.

Each tool is a plain Python function decorated with @tool so LangGraph's
ToolNode can call it. They take a db Session so they can read/write MySQL.
"""
import json
from typing import Optional, List
from langchain_core.tools import tool
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Interaction
from agent.llm import get_llm


# ---------------------------------------------------------------------------
# Tool 1 (mandatory): Log Interaction
# ---------------------------------------------------------------------------
@tool
def log_interaction(raw_text: str, hcp_name: Optional[str] = None) -> str:
    """
    Log a new HCP interaction from free-form text (typed or transcribed voice).
    Uses the LLM to extract structured fields: HCP name, topics discussed,
    sentiment, outcomes, and follow-up actions. Saves the result to the database.

    Args:
        raw_text: The free-form description of what happened in the meeting/call.
        hcp_name: Optional HCP name if already known from the UI context.
    """
    llm = get_llm()

    extraction_prompt = f"""Extract structured CRM data from this field rep's note
about a healthcare professional (HCP) interaction. Respond ONLY with valid JSON,
no markdown, no explanation. Use this exact schema:

{{
  "hcp_name": "string or null",
  "interaction_type": "Meeting | Call | Email",
  "topics_discussed": "string summary",
  "materials_shared": ["list", "of", "materials"],
  "samples_distributed": ["list", "of", "samples"],
  "sentiment": "positive | neutral | negative",
  "outcomes": "string summary of what was agreed/decided",
  "follow_up_actions": "string summary of next steps"
}}

Rep's note: "{raw_text}"
"""
    response = llm.invoke(extraction_prompt)
    content = response.content.strip()
    # Strip accidental markdown fences
    content = content.replace("```json", "").replace("```", "").strip()

    try:
        parsed = json.loads(content)
    except json.JSONDecodeError:
        # Fallback: still save the raw note so nothing is lost
        parsed = {
            "hcp_name": hcp_name or "Unknown HCP",
            "interaction_type": "Meeting",
            "topics_discussed": raw_text,
            "materials_shared": [],
            "samples_distributed": [],
            "sentiment": "neutral",
            "outcomes": "",
            "follow_up_actions": "",
        }

    if hcp_name:
        parsed["hcp_name"] = hcp_name

    db: Session = SessionLocal()
    try:
        new_interaction = Interaction(
            hcp_name=parsed.get("hcp_name") or "Unknown HCP",
            interaction_type=parsed.get("interaction_type", "Meeting"),
            topics_discussed=parsed.get("topics_discussed", ""),
            materials_shared=parsed.get("materials_shared", []),
            samples_distributed=parsed.get("samples_distributed", []),
            sentiment=parsed.get("sentiment", "neutral"),
            outcomes=parsed.get("outcomes", ""),
            follow_up_actions=parsed.get("follow_up_actions", ""),
            raw_input=raw_text,
        )
        db.add(new_interaction)
        db.commit()
        db.refresh(new_interaction)
        return (
            f"Logged interaction #{new_interaction.id} with "
            f"{new_interaction.hcp_name}. Sentiment: {new_interaction.sentiment}. "
            f"Outcomes: {new_interaction.outcomes or 'none recorded'}."
        )
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 2 (mandatory): Edit Interaction
# ---------------------------------------------------------------------------
@tool
def edit_interaction(interaction_id: int, field: str, new_value: str) -> str:
    """
    Edit a single field on an already-logged interaction.

    Args:
        interaction_id: The ID of the interaction to modify.
        field: Which field to change. One of: hcp_name, interaction_type,
               topics_discussed, sentiment, outcomes, follow_up_actions.
        new_value: The new value for that field.
    """
    allowed_fields = {
        "hcp_name", "interaction_type", "topics_discussed",
        "sentiment", "outcomes", "follow_up_actions",
    }
    if field not in allowed_fields:
        return f"Cannot edit '{field}'. Allowed fields: {', '.join(allowed_fields)}"

    db: Session = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with id {interaction_id}."

        setattr(interaction, field, new_value)
        db.commit()
        db.refresh(interaction)
        return f"Updated interaction #{interaction_id}: {field} -> '{new_value}'."
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 3: Summarize Interaction
# ---------------------------------------------------------------------------
@tool
def summarize_interaction(interaction_id: int) -> str:
    """
    Generate a concise 2-3 sentence summary of a logged interaction,
    useful for a rep to quickly recall context before their next visit.

    Args:
        interaction_id: The ID of the interaction to summarize.
    """
    db: Session = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with id {interaction_id}."

        llm = get_llm()
        prompt = f"""Summarize this HCP interaction in 2-3 sentences for a sales rep's quick review:

HCP: {interaction.hcp_name}
Type: {interaction.interaction_type}
Topics: {interaction.topics_discussed}
Sentiment: {interaction.sentiment}
Outcomes: {interaction.outcomes}
Follow-ups: {interaction.follow_up_actions}
"""
        response = llm.invoke(prompt)
        return response.content.strip()
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 4: Suggest Follow-up Actions
# ---------------------------------------------------------------------------
@tool
def suggest_followups(interaction_id: int) -> str:
    """
    Suggest 2-4 concrete next-best-actions for a rep based on a logged
    interaction's topics, sentiment, and outcomes.

    Args:
        interaction_id: The ID of the interaction to generate suggestions for.
    """
    db: Session = SessionLocal()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return f"No interaction found with id {interaction_id}."

        llm = get_llm()
        prompt = f"""Based on this HCP interaction, suggest 2-4 concrete, actionable
next steps for the sales rep. Return as a short bulleted list, no preamble.

HCP: {interaction.hcp_name}
Topics: {interaction.topics_discussed}
Sentiment: {interaction.sentiment}
Outcomes: {interaction.outcomes}
"""
        response = llm.invoke(prompt)
        suggestions = response.content.strip()

        interaction.follow_up_actions = (
            (interaction.follow_up_actions or "") + "\n" + suggestions
        ).strip()
        db.commit()
        return suggestions
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Tool 5: Search Interactions
# ---------------------------------------------------------------------------
@tool
def search_interactions(hcp_name: str, limit: int = 5) -> str:
    """
    Search past logged interactions by HCP name (partial match supported).
    Useful when a rep asks "what did we last discuss with Dr. Smith?".

    Args:
        hcp_name: Full or partial name of the HCP to search for.
        limit: Max number of results to return (default 5).
    """
    db: Session = SessionLocal()
    try:
        results = (
            db.query(Interaction)
            .filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
            .order_by(Interaction.interaction_date.desc())
            .limit(limit)
            .all()
        )
        if not results:
            return f"No past interactions found for '{hcp_name}'."

        lines = []
        for r in results:
            lines.append(
                f"#{r.id} [{r.interaction_date.strftime('%Y-%m-%d')}] "
                f"{r.hcp_name} - {r.topics_discussed or 'no topic recorded'} "
                f"(sentiment: {r.sentiment})"
            )
        return "\n".join(lines)
    finally:
        db.close()


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    summarize_interaction,
    suggest_followups,
    search_interactions,
]
