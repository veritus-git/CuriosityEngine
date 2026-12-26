"""
CuriosityEngine - FastAPI Server.
Provides the reactive REST API for the Zen Curiosity Dashboard.
"""

import os
import json
import logging
import asyncio
from datetime import date
from pathlib import Path
from contextlib import asynccontextmanager

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict

from .database import (
    init_db, get_active_concept, get_suggested_concept, get_concept, get_concept_by_title,
    find_existing_concept_smart,
    create_concept, update_concept_status, get_mastered_concepts, get_sparks,
    create_spark, update_spark_status, get_graph_data, get_profile,
    update_profile, get_latest_batch_proposals, archive_unselected_batch_proposals,
    get_session_messages, update_concept_feedback, clear_queued_proposals,
    create_bridge, bridge_exists
)
from .ai import get_ai_status, AIError, fallback_semantic_vector, sanitize_obj_dashes, sanitize_dashes
from .auth import register_user, login_user, get_current_user_token, get_user_count
from .engine import (
    generate_concept_suggestion, generate_batch_concept_suggestions,
    generate_dynamic_learning_prompt, generate_active_session_package, save_topic_as_spark,
    complete_session_with_coexplored, leave_active_session_silently, get_learning_prompt,
    generate_dynamic_starter_cards, select_starter_topic,
    create_concept_from_user_thought, create_concept_from_thought_fast, schedule_spark_embedding,
    schedule_concept_embedding,
    stream_concept_intro, activate_starter_fast,
    stream_rabbit_hole_turn, find_related_concepts_for_concept,
    pick_random_incursion_pair, trigger_incursion,
    generate_paradox_puzzle, get_or_generate_daily_paradox, adopt_paradox_as_session,
    schedule_background_batch_pregen, _parse_concept_chips
)
from .prompts import load_prompts

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("curiosity.server")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    logger.info("CuriosityEngine database initialized.")
    yield


app = FastAPI(title="CuriosityEngine", lifespan=lifespan)


# ─── Request Models ───

class AuthRequest(BaseModel):
    username: str
    password: str

class SuggestRequest(BaseModel):
    vector: str = Field(default="adjacent", pattern="^(adjacent|deep_dive|spark|cross_domain|mental_fog|user_spark)$")
    user_input: Optional[str] = None
    spark_id: Optional[int] = None
    current_action: str = "skip"

class SelectStarterTopicRequest(BaseModel):
    title: str
    domain: Optional[str] = "General"
    summary: Optional[str] = ""

class CustomThoughtColdStartRequest(BaseModel):
    thought: str
    language: Optional[str] = None

class CompleteSessionRequest(BaseModel):
    notes: Optional[str] = None
    co_explored_text: Optional[str] = None

class SparkCreateRequest(BaseModel):
    text: str
    parent_concept_id: Optional[int] = None

class OnboardingRequest(BaseModel):
    interests: List[str] = Field(default_factory=list)
    level: str = "builder"
    recent_thought: Optional[str] = None
    language: Optional[str] = None
    form_of_address: Optional[str] = "neutral"

class RegenerateColdStartRequest(BaseModel):
    rejected_topics: List[str] = Field(default_factory=list)
    language: Optional[str] = None

class ProfileUpdateRequest(BaseModel):
    learning_style: Optional[str] = None
    grounding_level: Optional[str] = None
    active_domains: Optional[List[str]] = None
    custom_instructions: Optional[str] = None
    language: Optional[str] = None
    form_of_address: Optional[str] = None

class ChatTurnRequest(BaseModel):
    message: str = ""
    mode: str = "free"

class IncursionRequest(BaseModel):
    world_a: str
    world_b: str

class ParadoxAdoptRequest(BaseModel):
    question: str
    options: List[str] = Field(default_factory=list)
    correct_index: int = 0
    reveal_title: str
    domain: str = "General"
    reveal_explanation: str
    chips: List[str] = Field(default_factory=list)

class ConceptFeedbackRequest(BaseModel):
    feedback: Optional[int] = None
    bookmarked: Optional[bool] = None

class BranchTopicRequest(BaseModel):
    title: str
    parent_concept_id: Optional[int] = None
    context_snippet: Optional[str] = ""


# ─── Auth Routes ───

@app.get("/api/auth/status")
async def auth_status():
    count = get_user_count()
    return {"has_users": count > 0, "user_count": count}


@app.post("/api/auth/register")
async def register(req: AuthRequest):
    try:
        register_user(req.username, req.password)
        token = login_user(req.username, req.password)
        return {"token": token, "username": req.username}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/auth/login")
async def login(req: AuthRequest):
    token = login_user(req.username, req.password)
    if not token:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return {"token": token, "username": req.username}


# ─── Application State Route ───

@app.get("/api/state")
async def get_app_state(username: str = Depends(get_current_user_token)):
    """Return unified state for the Zen Dashboard."""
    active = get_active_concept()
    profile = get_profile()
    today_str = date.today().isoformat()
    raw_batch = get_latest_batch_proposals()
    # Auto-refresh daily feed on a brand new day (keep same day's picks rock-solid)
    is_today = (profile.get("daily_generated_date") == today_str)
    batch_proposals = raw_batch if (raw_batch and is_today) else {}
    suggested = get_suggested_concept() if is_today else None
    ai_status = get_ai_status()
    mastered = get_mastered_concepts(limit=100)
    sparks = get_sparks(status="inbox", limit=50)

    messages = []
    chips = []
    related_concepts = []
    needs_intro = False

    if active:
        state = "CONCEPT_ACTIVE"
        concept = active
        intro_text = (concept.get("intuitive_model") or "").strip()
        needs_intro = len(intro_text) < 360
        prompt = get_learning_prompt(active["id"])
        chips = _parse_concept_chips(concept)
        messages = get_session_messages(active["id"], limit=60)
        if messages and messages[-1].get("chips"):
            chips = messages[-1]["chips"]
        related_concepts = find_related_concepts_for_concept(concept, top_k=3)
    elif batch_proposals:
        state = "CONCEPT_SUGGESTED"
        concept = batch_proposals.get("adjacent") or list(batch_proposals.values())[0]
        prompt = get_learning_prompt(concept["id"]) if concept else None
    elif suggested:
        state = "CONCEPT_SUGGESTED"
        concept = suggested
        prompt = get_learning_prompt(suggested["id"])
    else:
        state = "NO_CONCEPT"
        concept = None
        prompt = None

    return sanitize_obj_dashes({
        "state": state,
        "username": username,
        "concept": concept,
        "prompt": prompt,
        "needs_intro": needs_intro,
        "messages": messages,
        "chips": chips,
        "related_concepts": related_concepts,
        "batch_proposals": batch_proposals,
        "sparks_count": len(sparks),
        "mastered_count": len(mastered),
        "ai": ai_status,
        "profile": profile,
        "cold_start_active": (len(mastered) == 0 and not active and not suggested and not batch_proposals)
    })


# ─── Topic / Concept Exploration Routes ───

@app.post("/api/topics/suggest")
async def suggest_topic(req: SuggestRequest, username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(
            status_code=400,
            detail="AI is not configured. Please set AI_API_KEY in .env and restart."
        )

    try:
        concept = await generate_concept_suggestion(
            vector=req.vector,
            user_input=req.user_input,
            spark_id=req.spark_id,
            current_action=req.current_action
        )
        prompt = get_learning_prompt(concept["id"])
        return {
            "concept": concept,
            "prompt": prompt,
            "state": "CONCEPT_SUGGESTED"
        }
    except AIError as e:
        raise HTTPException(status_code=502, detail=str(e))


class SaveTopicToSparksRequest(BaseModel):
    title: str
    domain: str = "General"
    summary: str = ""
    concept_id: Optional[int] = None


class BatchSuggestRequest(BaseModel):
    force: bool = False


@app.post("/api/topics/batch-suggest")
async def batch_suggest_topics(
    req: Optional[BatchSuggestRequest] = None,
    username: str = Depends(get_current_user_token),
):
    """Generate (or reuse when force=False) 4 distinct concept proposals for the 4 primary vectors."""
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(
            status_code=400,
            detail="AI is not configured. Please set AI_API_KEY in .env and restart."
        )
    try:
        force = bool(req.force) if req is not None else False
        batch = await generate_batch_concept_suggestions(force=force)
        return sanitize_obj_dashes({
            "proposals": batch,
            "state": "CONCEPT_SUGGESTED"
        })
    except Exception as e:
        logger.exception("Error generating batch concept proposals")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/topics/save-to-sparks")
async def save_topic_to_sparks_route(req: SaveTopicToSparksRequest, username: str = Depends(get_current_user_token)):
    """Save a proposed topic directly into user's sparks drawer."""
    try:
        spark = save_topic_as_spark(
            title=req.title,
            domain=req.domain,
            summary=req.summary,
            concept_id=req.concept_id
        )
        return {"status": "saved", "spark": spark}
    except Exception as e:
        logger.exception("Error saving topic to sparks")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/topics/select-starter")
async def select_starter_concept(req: SelectStarterTopicRequest, username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(
            status_code=400,
            detail="AI is not configured. Please set AI_API_KEY in .env and restart."
        )
    try:
        concept = await select_starter_topic(
            title=req.title,
            domain=req.domain,
            summary=req.summary
        )
        # Generate rich intro and prompt, updating the DB
        pkg = await generate_active_session_package(concept["id"])
        
        return {
            "concept": pkg.get("concept") or get_concept(concept["id"]),
            "prompt": pkg.get("prompt", ""),
            "chips": pkg.get("chips", []),
            "related_concepts": pkg.get("related_concepts", []),
            "messages": [],
            "state": "CONCEPT_ACTIVE"
        }
    except Exception as e:
        logger.exception("Error selecting starter topic")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/topics/select-starter-fast")
async def select_starter_fast_route(req: SelectStarterTopicRequest, username: str = Depends(get_current_user_token)):
    """Instantly activate a starter card so the frontend can open Focus immediately and stream the intro live."""
    concept = activate_starter_fast(title=req.title, domain=req.domain, summary=req.summary)
    return {
        "concept": concept,
        "prompt": get_learning_prompt(concept["id"]),
        "needs_intro": True,
        "chips": [],
        "related_concepts": find_related_concepts_for_concept(concept, top_k=3),
        "messages": [],
        "state": "CONCEPT_ACTIVE",
    }


@app.post("/api/topics/{concept_id}/activate")
async def activate_concept_fast(concept_id: int, username: str = Depends(get_current_user_token)):
    """Instantly open a topic in Focus Reader without erasing the rest of today's Daily Feed!"""
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    # Silently save any previously open active concept so there is zero lock-in
    prev_active = get_active_concept()
    if prev_active and prev_active["id"] != concept_id:
        await leave_active_session_silently(prev_active["id"])
    update_concept_status(concept_id, "active")
    updated = get_concept(concept_id)
    msgs = get_session_messages(concept_id, limit=60)
    needs_intro = len((updated.get("intuitive_model") or "").strip()) < 360
    return sanitize_obj_dashes({
        "concept": updated,
        "prompt": get_learning_prompt(concept_id),
        "needs_intro": needs_intro,
        "chips": _parse_concept_chips(updated),
        "related_concepts": find_related_concepts_for_concept(updated, top_k=3),
        "messages": msgs,
        "state": "CONCEPT_ACTIVE",
    })


@app.post("/api/topics/{concept_id}/leave")
async def leave_topic_route(concept_id: int, username: str = Depends(get_current_user_token)):
    """Effortlessly leave Focus Reader back to the Daily Feed, silently saving to History & Graph."""
    res = await leave_active_session_silently(concept_id)
    return sanitize_obj_dashes({
        "result": res,
        "proposals": get_latest_batch_proposals(),
    })


@app.post("/api/topics/{concept_id}/feedback")
async def concept_feedback_route(
    concept_id: int,
    req: ConceptFeedbackRequest,
    username: str = Depends(get_current_user_token),
):
    """Record 1-tap taste feedback (more like this / not my vibe) or pin toggle, refreshing background vector queue."""
    updated = update_concept_feedback(concept_id, feedback=req.feedback, bookmarked=req.bookmarked)
    if not updated:
        raise HTTPException(status_code=404, detail="Concept not found")
    # Invalidate stale pre-computed queue so next refresh reflects this brand-new taste vector!
    clear_queued_proposals()
    schedule_background_batch_pregen()
    return sanitize_obj_dashes({"concept": updated})


@app.post("/api/topics/{concept_id}/intro/stream")
async def stream_topic_intro_route(concept_id: int, username: str = Depends(get_current_user_token)):
    """Stream the short, punchy opening hook for an active concept live over SSE."""
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    return StreamingResponse(
        stream_concept_intro(concept_id),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post("/api/topics/{concept_id}/accept")
async def accept_concept(concept_id: int, username: str = Depends(get_current_user_token)):
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")

    update_concept_status(concept_id, "active")
    archive_unselected_batch_proposals(exclude_id=concept_id)
    pkg = await generate_active_session_package(concept_id)
    return {
        "concept": pkg.get("concept") or get_concept(concept_id),
        "prompt": pkg.get("prompt", ""),
        "chips": pkg.get("chips", []),
        "related_concepts": pkg.get("related_concepts", []),
        "messages": get_session_messages(concept_id, limit=60),
        "state": "CONCEPT_ACTIVE"
    }


@app.post("/api/topics/{concept_id}/chat/stream")
async def stream_topic_chat(
    concept_id: int,
    req: ChatTurnRequest,
    username: str = Depends(get_current_user_token),
):
    """Stream a built-in Rabbit-Hole exploration response over SSE."""
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    if not req.message.strip() and req.mode == "free":
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    return StreamingResponse(
        stream_rabbit_hole_turn(concept_id, req.message, mode=req.mode),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/api/topics/{concept_id}/thread")
async def get_topic_thread(concept_id: int, username: str = Depends(get_current_user_token)):
    """Fetch a concept along with its saved Rabbit-Hole conversation, essence, chips, and related graph nodes."""
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    msgs = get_session_messages(concept_id, limit=80)
    chips = (msgs[-1].get("chips") if msgs and msgs[-1].get("chips") else _parse_concept_chips(concept))
    return sanitize_obj_dashes({
        "concept": concept,
        "messages": msgs,
        "chips": chips,
        "related_concepts": find_related_concepts_for_concept(concept, top_k=3),
        "prompt": get_learning_prompt(concept_id),
    })


@app.post("/api/topics/{concept_id}/reopen")
async def reopen_topic_session(concept_id: int, username: str = Depends(get_current_user_token)):
    """Re-activate a past concept to continue exploring its Rabbit-Hole thread."""
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    # Put any currently active concept back into mastered/proposed cleanly without losing data
    current_active = get_active_concept()
    if current_active and current_active["id"] != concept_id:
        update_concept_status(current_active["id"], "mastered" if current_active.get("mastered_at") else "proposed_unselected")
    update_concept_status(concept_id, "active")
    updated = get_concept(concept_id)
    msgs = get_session_messages(concept_id, limit=80)
    chips = (msgs[-1].get("chips") if msgs and msgs[-1].get("chips") else _parse_concept_chips(updated))
    needs_intro = len((updated.get("intuitive_model") or "").strip()) < 360
    return sanitize_obj_dashes({
        "concept": updated,
        "messages": msgs,
        "chips": chips,
        "needs_intro": needs_intro,
        "related_concepts": find_related_concepts_for_concept(updated, top_k=3),
        "prompt": get_learning_prompt(concept_id),
        "state": "CONCEPT_ACTIVE",
    })


# ─── Inkursja (World Collision Mode) ───

@app.get("/api/incursion/random-pair")
async def get_random_incursion_pair(username: str = Depends(get_current_user_token)):
    return pick_random_incursion_pair()


@app.post("/api/incursion")
async def run_incursion(req: IncursionRequest, username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    if not req.world_a.strip() or not req.world_b.strip():
        raise HTTPException(status_code=400, detail="Both worlds are required for an Incursion.")
    try:
        return await trigger_incursion(req.world_a, req.world_b)
    except Exception as e:
        logger.exception("Error triggering Incursion")
        raise HTTPException(status_code=500, detail=str(e))


# ─── Paradoks (Break Intuition Mode) ───

@app.get("/api/paradox/daily")
async def get_daily_paradox_route(refresh: bool = False, username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    try:
        return sanitize_obj_dashes(await get_or_generate_daily_paradox(force_refresh=refresh))
    except Exception as e:
        logger.exception("Error loading daily Paradox puzzle")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/paradox")
async def create_paradox_puzzle(username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    try:
        return sanitize_obj_dashes(await get_or_generate_daily_paradox(force_refresh=True))
    except Exception as e:
        logger.exception("Error generating Paradox puzzle")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/paradox/adopt")
async def adopt_paradox_route(req: ParadoxAdoptRequest, username: str = Depends(get_current_user_token)):
    try:
        return await adopt_paradox_as_session(req.model_dump())
    except Exception as e:
        logger.exception("Error adopting Paradox as session")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/topics/{concept_id}/dynamic-prompt")
async def get_concept_dynamic_prompt(concept_id: int, username: str = Depends(get_current_user_token)):
    prompt = await generate_dynamic_learning_prompt(concept_id)
    return {"prompt": prompt}


@app.post("/api/topics/{concept_id}/abandon")
async def abandon_concept(concept_id: int, username: str = Depends(get_current_user_token)):
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    update_concept_status(concept_id, "abandoned")
    schedule_background_batch_pregen()
    return {"state": "NO_CONCEPT", "status": "abandoned"}


@app.post("/api/topics/{concept_id}/skip")
async def skip_concept(concept_id: int, username: str = Depends(get_current_user_token)):
    concept = get_concept(concept_id)
    if not concept:
        raise HTTPException(status_code=404, detail="Concept not found")
    update_concept_status(concept_id, "skipped")
    return {"state": "NO_CONCEPT"}


@app.post("/api/topics/{concept_id}/complete")
async def complete_session(
    concept_id: int,
    req: CompleteSessionRequest,
    username: str = Depends(get_current_user_token)
):
    try:
        res = await complete_session_with_coexplored(
            concept_id=concept_id,
            co_explored_text=req.co_explored_text,
            notes=req.notes
        )
        return {
            "result": res,
            "proposals": get_latest_batch_proposals(),
            "state": "SAVED"
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.exception("Error completing session")
        raise HTTPException(status_code=500, detail=str(e))


# ─── Sparks (Dygresje) Routes ───

@app.get("/api/sparks")
async def list_sparks(status: str = "inbox", username: str = Depends(get_current_user_token)):
    sparks = get_sparks(status=status)
    return {"sparks": sparks}


@app.post("/api/sparks")
async def add_spark(req: SparkCreateRequest, username: str = Depends(get_current_user_token)):
    text = req.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Spark text cannot be empty")
    spark = create_spark(
        raw_text=text,
        parent_concept_id=req.parent_concept_id,
        embedding=fallback_semantic_vector(text)
    )
    if spark.get("id"):
        schedule_spark_embedding(spark["id"], text)
    return {"spark": spark}


@app.post("/api/sparks/{spark_id}/dismiss")
async def dismiss_spark(spark_id: int, username: str = Depends(get_current_user_token)):
    update_spark_status(spark_id, "dismissed")
    return {"status": "ok"}


# ─── Knowledge Constellation & History ───

@app.get("/api/graph")
async def get_constellation_graph(username: str = Depends(get_current_user_token)):
    return get_graph_data()


@app.get("/api/history")
async def get_history_archive(limit: int = 50, username: str = Depends(get_current_user_token)):
    mastered = get_mastered_concepts(limit=limit)
    return sanitize_obj_dashes({"items": mastered, "total": len(mastered)})


# ─── Cognitive Profile ───

@app.get("/api/profile")
async def get_user_profile(username: str = Depends(get_current_user_token)):
    return get_profile()


@app.post("/api/profile")
async def update_user_profile(req: ProfileUpdateRequest, username: str = Depends(get_current_user_token)):
    res = update_profile(
        learning_style=req.learning_style,
        grounding_level=req.grounding_level,
        active_domains=req.active_domains,
        custom_instructions=req.custom_instructions,
        language=req.language,
        form_of_address=req.form_of_address
    )
    return res


# ─── Cold Start Spark Cards ───

@app.get("/api/cold-start-cards")
async def get_starter_cards(lang: Optional[str] = None, username: str = Depends(get_current_user_token)):
    profile = get_profile()
    saved_cards = profile.get("starter_cards", [])
    if saved_cards and len(saved_cards) >= 4:
        return {"cards": saved_cards}

    target_lang = lang or profile.get("language", "pl")
    prompts = load_prompts(target_lang)
    cards = prompts.get("cold_start_cards", [])
    return {"cards": cards}


@app.post("/api/onboarding")
async def complete_onboarding_route(req: OnboardingRequest, username: str = Depends(get_current_user_token)):
    profile = get_profile()
    target_lang = req.language or profile.get("language", "pl")
    cards = await generate_dynamic_starter_cards(
        interests=req.interests,
        level=req.level,
        recent_thought=req.recent_thought,
        language=target_lang
    )
    update_profile(
        active_domains=req.interests,
        grounding_level=req.level,
        custom_instructions=req.recent_thought,
        language=target_lang,
        form_of_address=req.form_of_address,
        onboarded=True,
        starter_cards=cards
    )
    return {"cards": cards, "profile": get_profile()}


@app.post("/api/cold-start/regenerate")
async def regenerate_cold_start_route(req: RegenerateColdStartRequest, username: str = Depends(get_current_user_token)):
    profile = get_profile()
    target_lang = req.language or profile.get("language", "pl")

    # Record skipped topics in database to learn user negative preferences
    for title in req.rejected_topics:
        if title:
            create_concept(
                title=title,
                domain="cold_start",
                summary="Rejected starter spark during cold-start reroll",
                status="skipped",
                source_mode="cold_start_reroll"
            )

    cards = await generate_dynamic_starter_cards(
        interests=profile.get("active_domains", []),
        level=profile.get("grounding_level", "builder"),
        recent_thought=profile.get("custom_instructions", ""),
        rejected_topics=req.rejected_topics,
        language=target_lang
    )
    update_profile(starter_cards=cards)
    return {"cards": cards}


def _normalize_branch_title(raw: str) -> str:
    """Ensure branched concept titles start with an uppercase letter (preserving camelCase like iOS)."""
    t = sanitize_dashes((raw or "").strip())
    if not t:
        return t
    if t[0].islower() and (len(t) < 2 or not t[1].isupper()):
        t = t[0].upper() + t[1:]
    return t


@app.post("/api/topics/branch")
async def branch_into_inline_concept(
    req: BranchTopicRequest,
    username: str = Depends(get_current_user_token),
):
    """
    Open a clickable inline [[Concept]] into its own Focus Rabbit-Hole thread.
    Reuses an existing concept (including Polish inflection matches) if already explored so we never
    create duplicates; otherwise creates a fresh capitalized concept bridged to the parent topic.
    """
    title = _normalize_branch_title(req.title)
    if not title:
        raise HTTPException(status_code=400, detail="Concept title is required.")

    existing = find_existing_concept_smart(title)
    profile = get_profile()
    lang = profile.get("language", "pl")

    prev_active = get_active_concept()
    if prev_active and (not existing or prev_active["id"] != existing["id"]):
        await leave_active_session_silently(prev_active["id"])

    if existing:
        concept_id = existing["id"]
        update_concept_status(concept_id, "active")
        updated = get_concept(concept_id)
    else:
        parent = get_concept(req.parent_concept_id) if req.parent_concept_id else None
        domain = (parent.get("domain") if parent else None) or ("Odkrycie" if lang == "pl" else "Discovery")
        summary = sanitize_dashes((req.context_snippet or "").strip())
        if not summary:
            summary = (
                f"Wątek wyłoniony podczas rozmowy o: {parent['title']}."
                if (parent and lang == "pl") else
                (f"Thread branched from: {parent['title']}." if parent else "")
            )
        emb_text = f"{title} {domain} {summary}"
        created = create_concept(
            title=title,
            domain=domain,
            summary=summary,
            intuitive_model="",
            difficulty=profile.get("grounding_level", "builder"),
            status="active",
            embedding=fallback_semantic_vector(emb_text),
            source_mode="branch",
        )
        concept_id = created["id"]
        schedule_concept_embedding(concept_id, emb_text)
        updated = created

    if req.parent_concept_id and req.parent_concept_id != concept_id:
        if not bridge_exists(req.parent_concept_id, concept_id):
            create_bridge(
                source_id=req.parent_concept_id,
                target_id=concept_id,
                bridge_type="branch",
                logical_reason=f"Branched directly from inline concept link: {title}",
            )

    msgs = get_session_messages(concept_id, limit=80)
    chips = (msgs[-1].get("chips") if msgs and msgs[-1].get("chips") else _parse_concept_chips(updated))
    intro_len = len((updated.get("intuitive_model") or "").strip())
    needs_intro = (intro_len < 180) and (len(msgs) == 0)
    return sanitize_obj_dashes({
        "concept": updated,
        "messages": msgs,
        "chips": chips,
        "needs_intro": needs_intro,
        "reused_existing": bool(existing),
        "related_concepts": find_related_concepts_for_concept(updated, top_k=3),
        "prompt": get_learning_prompt(concept_id),
        "state": "CONCEPT_ACTIVE",
    })


@app.post("/api/topics/from-thought-fast")
async def create_topic_from_thought_fast_route(req: CustomThoughtColdStartRequest, username: str = Depends(get_current_user_token)):
    """Fast Spotlight route: creates concept and immediately lets Focus stream its micro-essay live."""
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(status_code=400, detail="AI is not configured.")
    try:
        prev_active = get_active_concept()
        if prev_active:
            await leave_active_session_silently(prev_active["id"])
        profile = get_profile()
        target_lang = req.language or profile.get("language", "pl")
        concept = await create_concept_from_thought_fast(req.thought, language=target_lang)
        return sanitize_obj_dashes({
            "concept": concept,
            "prompt": get_learning_prompt(concept["id"]),
            "needs_intro": True,
            "chips": [],
            "related_concepts": find_related_concepts_for_concept(concept, top_k=3),
            "messages": [],
            "state": "CONCEPT_ACTIVE",
        })
    except Exception as e:
        logger.exception("Error creating fast concept from thought")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/topics/from-thought")
@app.post("/api/cold-start/from-thought")
async def create_topic_from_thought_route(req: CustomThoughtColdStartRequest, username: str = Depends(get_current_user_token)):
    ai_status = get_ai_status()
    if not ai_status["configured"]:
        raise HTTPException(
            status_code=400,
            detail="AI is not configured. Please set AI_API_KEY in .env and restart."
        )
    try:
        profile = get_profile()
        target_lang = req.language or profile.get("language", "pl")
        concept = await create_concept_from_user_thought(req.thought, language=target_lang)
        pkg = await generate_active_session_package(concept["id"])
        return {
            "concept": pkg.get("concept") or concept,
            "prompt": pkg.get("prompt", ""),
            "chips": pkg.get("chips", []),
            "related_concepts": pkg.get("related_concepts", []),
            "messages": [],
            "state": "CONCEPT_ACTIVE"
        }
    except Exception as e:
        logger.exception("Error creating concept from thought")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/languages")
async def get_languages():
    i18n_dir = FRONTEND_DIR / "i18n"
    languages = []
    if i18n_dir.exists():
        for lang_dir in sorted(i18n_dir.iterdir()):
            if not lang_dir.is_dir():
                continue
            ui_file = lang_dir / "ui.json"
            if not ui_file.exists():
                continue
            try:
                data = json.loads(ui_file.read_text(encoding="utf-8"))
                meta = data.get("meta", {})
                languages.append({
                    "code": meta.get("code", lang_dir.name),
                    "name": meta.get("name", lang_dir.name),
                    "native_name": meta.get("native_name", lang_dir.name),
                })
            except Exception as e:
                logger.warning(f"Skipping i18n {lang_dir.name}: {e}")
    return {"languages": languages}


# ─── Error Handlers ───

@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail})


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server error")
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong. Check server logs."}
    )


# ─── Static Frontend Serving ───

FRONTEND_DIR = Path(__file__).parent.parent / "frontend"


def get_frontend_mtimes() -> Dict[str, float]:
    """Scan all files in frontend directory and record modification timestamps."""
    mtimes = {}
    if not FRONTEND_DIR.exists():
        return mtimes
    for p in FRONTEND_DIR.rglob("*"):
        if p.is_file() and not p.name.startswith("."):
            try:
                mtimes[str(p.relative_to(FRONTEND_DIR))] = p.stat().st_mtime
            except OSError:
                pass
    return mtimes


@app.get("/api/dev/live-reload")
async def live_reload_sse(request: Request):
    """Server-Sent Events endpoint for instant CSS hot-swapping & auto-reload during development."""
    async def event_generator():
        last_mtimes = get_frontend_mtimes()
        yield "event: connected\ndata: {}\n\n"
        while True:
            if await request.is_disconnected():
                break
            await asyncio.sleep(0.35)
            current_mtimes = get_frontend_mtimes()
            changes = []
            for file_path, mtime in current_mtimes.items():
                if file_path not in last_mtimes or mtime > last_mtimes[file_path]:
                    changes.append(file_path)

            if changes:
                last_mtimes = current_mtimes
                only_css = all(f.endswith(".css") for f in changes)
                event_type = "css" if only_css else "reload"
                payload = json.dumps({"type": event_type, "files": changes})
                yield f"event: change\ndata: {payload}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )


@app.middleware("http")
async def add_no_cache_header(request: Request, call_next):
    response = await call_next(request)
    # Ensure fresh assets during development & interactive usage
    if not request.url.path.startswith("/api"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    # If the path looks like a static asset (has an extension), try to serve it or return 404
    if "." in full_path and not full_path.startswith("api/"):
        file_path = FRONTEND_DIR / full_path
        if file_path.exists():
            return FileResponse(file_path)
        else:
            raise HTTPException(status_code=404, detail="File not found")
            
    # For all other routes (SPA routing), return index.html
    return FileResponse(
        FRONTEND_DIR / "index.html",
        headers={
            "Cache-Control": "no-cache, no-store, must-revalidate",
            "Pragma": "no-cache",
            "Expires": "0",
        }
    )

app.mount("/assets", StaticFiles(directory=str(FRONTEND_DIR / "assets")), name="assets")


if __name__ == "__main__":
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8080"))
    logger.info(f"Starting CuriosityEngine on {host}:{port}")
    uvicorn.run("backend.server:app", host=host, port=port, reload=True)
