"""
CuriosityEngine - Associative & Knowledge Graph Engine.
Coordinates vector-based matching, prompt generation, multi-concept parsing, and session closure.
"""

import asyncio
import json
import logging
import random
import re
from datetime import date
from typing import Dict, Any, Optional, List, AsyncIterator, Tuple
from .context import current_user
from .database import (
    create_concept, get_concept, get_concept_by_title, get_active_concept, get_suggested_concept,
    update_concept_status, update_concept_intuitive_model, update_concept_embedding,
    update_concept_essence, update_concept_chips, update_concept_paradox,
    reject_all_suggested_concepts, get_mastered_concepts, get_mastered_concepts_with_embeddings,
    get_recent_concepts, get_all_concept_titles, get_sparks, update_spark_status,
    update_spark_embedding, create_spark, create_bridge, complete_multiconcept_session,
    get_profile, get_all_concepts_with_embeddings, get_sparks_with_embeddings,
    get_previously_proposed_concepts, add_session_message, get_session_messages,
    update_daily_generated_date, get_latest_batch_proposals,
    get_recent_user_questions, get_skipped_or_abandoned_concepts,
    get_liked_concepts, get_daily_paradox_cache, save_daily_paradox_cache,
    update_concept_feedback, get_queued_batch_proposals,
    promote_queued_batch_to_suggested, clear_queued_proposals,
    _concept_tokens, _tokens_match_polish
)
from .ai import (
    generate_ai_json, generate_embedding, generate_embeddings_batch, fallback_semantic_vector,
    cosine_similarity, stream_ai_chat, sanitize_dashes, AIError
)
from .recommender import (
    FEED_ROLES, build_vector_cognitive_profile, select_best_batch_mmr,
    sync_semantic_bridges_for_concept, is_real_embedding
)
from .prompts import (
    build_generation_prompts, build_batch_generation_prompts, build_candidate_reasoning_prompts,
    build_dynamic_prompt_synthesis_prompts, build_active_session_synthesis_prompts,
    build_multiconcept_parse_prompts, build_external_learning_prompt,
    build_cold_start_generation_prompts, build_direct_topic_prompts,
    build_thought_to_concept_prompts, build_intro_stream_messages, build_rabbit_hole_chat_messages,
    build_session_essence_prompts, build_incursion_prompts, build_paradox_prompts,
    load_prompts
)

logger = logging.getLogger("curiosity.engine")

# Serialize background embedding jobs so local Ollama (e.g. bge-m3 on RPi 5) processes one at a time cleanly.
_embedding_sem = asyncio.Semaphore(1)
_background_tasks: set = set()
_batch_locks: Dict[str, asyncio.Lock] = {}


def _get_batch_lock(username: str) -> asyncio.Lock:
    lock = _batch_locks.get(username)
    if lock is None:
        lock = asyncio.Lock()
        _batch_locks[username] = lock
    return lock


def _track_bg_task(coro) -> None:
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        coro.close()
        return
    task = loop.create_task(coro)
    _background_tasks.add(task)
    task.add_done_callback(_background_tasks.discard)


async def _embed_single_serialized(text: str) -> List[float]:
    async with _embedding_sem:
        return await generate_embedding(text)


async def _embed_batch_serialized(texts: List[str]) -> List[List[float]]:
    async with _embedding_sem:
        return await generate_embeddings_batch(texts)


def schedule_concept_embedding(concept_id: int, text: str) -> None:
    """Compute real bge-m3 semantic embedding in the background and auto-wire semantic graph bridges."""
    username = current_user.get()

    async def _job():
        token = current_user.set(username)
        try:
            async with _embedding_sem:
                emb = await generate_embedding(text)
            if emb:
                update_concept_embedding(concept_id, emb, username=username)
                if is_real_embedding(emb):
                    c = get_concept(concept_id)
                    if c and c.get("status") in ("mastered", "active"):
                        sync_semantic_bridges_for_concept(concept_id, emb)
        except Exception as e:
            logger.debug(f"Background concept embedding notice (id={concept_id}): {e}")
        finally:
            current_user.reset(token)

    _track_bg_task(_job())


def schedule_spark_embedding(spark_id: int, text: str) -> None:
    """Compute real semantic embedding for a spark in the background without blocking UI."""
    username = current_user.get()

    async def _job():
        async with _embedding_sem:
            try:
                emb = await generate_embedding(text)
                if emb:
                    update_spark_embedding(spark_id, emb, username=username)
            except Exception as e:
                logger.debug(f"Background spark embedding notice (id={spark_id}): {e}")

    _track_bg_task(_job())


async def _run_vector_reasoning_pipeline(
    target_status: str = "suggested",
    retire_action: str = "skipped",
) -> Dict[str, Any]:
    """
    Core CuriosityEngine v3 Pipeline:
    1. Build live 1024-dim bge-m3 Vector Cognitive Profile (positive/negative centroids, resonance anchors, frontier).
    2. Run Reasoning Strategist LLM to analyze taste & propose 8 diverse candidates (2 per feed role).
    3. Batch-embed all 8 candidates in ONE bge-m3 call.
    4. Mathematically score & select optimal 4 via Goldilocks role targets + dedup + dislike repulsion + MMR diversity.
    5. Persist the 4 winners WITH their true 1024-dim bge-m3 embeddings already stored.
    """
    profile = get_profile()
    lang = profile.get("language", "pl")
    recent = get_recent_concepts(limit=8)
    mastered = get_mastered_concepts(limit=50)
    all_titles = get_all_concept_titles()
    previously_proposed = get_previously_proposed_concepts(limit=20)
    recent_questions = get_recent_user_questions(limit=10)
    skipped = get_skipped_or_abandoned_concepts(limit=12)
    liked = get_liked_concepts(limit=10)
    inbox_sparks = get_sparks(status="inbox", limit=5)

    # Stage 1: Real 1024-dim Vector Cognitive Profile
    vec_profile = await build_vector_cognitive_profile(
        profile=profile,
        recent_questions=recent_questions,
        embed_single_fn=_embed_single_serialized,
        lang=lang,
    )

    # Stage 2: Reasoning Strategist LLM -> 8 diverse candidates
    sys_prompt, user_prompt = build_candidate_reasoning_prompts(
        recent_concepts=recent,
        all_titles=all_titles,
        profile=profile,
        language=lang,
        inbox_sparks=inbox_sparks,
        mastered_count=len(mastered),
        previously_proposed=previously_proposed,
        recent_user_questions=recent_questions,
        skipped_concepts=skipped,
        liked_concepts=liked,
        vector_digest_text=vec_profile.get("vector_digest_text", ""),
    )

    parsed = await generate_ai_json(sys_prompt, user_prompt)
    reasoning_text = (parsed.get("reasoning") or "").strip()
    if reasoning_text:
        logger.info(f"[Strategist] {reasoning_text[:280]}")

    raw_candidates = parsed.get("candidates")
    candidates: List[Dict[str, Any]] = []
    if isinstance(raw_candidates, list) and raw_candidates:
        candidates = [c for c in raw_candidates if isinstance(c, dict) and c.get("topic")]
    else:
        # Graceful fallback if LLM returned legacy 4-key object
        for role in FEED_ROLES:
            item = parsed.get(role)
            if isinstance(item, dict) and item.get("topic"):
                item_copy = dict(item)
                item_copy["role"] = role
                candidates.append(item_copy)

    if not candidates:
        raise AIError("Strategist returned no valid candidate concepts.")

    # Stage 3: ONE batched Ollama bge-m3 embedding call for all candidates (capped at 8 for RPi 5 speed)
    candidates = candidates[:8]
    cand_texts = [
        f"{c.get('topic', '')} ({c.get('domain', '')}): {c.get('intuitive_model', '')} {c.get('short_reason', '')}".strip()
        for c in candidates
    ]
    cand_vectors = await _embed_batch_serialized(cand_texts)

    # Stage 4: Mathematical Vector Scoring + Dedup + Dislike Repulsion + MMR Intra-Batch Diversity
    selected = select_best_batch_mmr(candidates, cand_vectors, vec_profile)

    # Stage 5: Atomically retire old slots & store the 4 winning cards with real 1024-dim embeddings
    if target_status == "suggested":
        reject_all_suggested_concepts(new_status=retire_action)
    elif target_status == "queued":
        clear_queued_proposals()

    results = {}
    for role in FEED_ROLES:
        picked = selected.get(role)
        if not picked:
            title = f"Pojęcie ({role})" if lang == "pl" else f"Concept ({role})"
            domain = "General"
            summary = "Most asocjacyjny do Twojej wiedzy." if lang == "pl" else "Associative bridge."
            intuitive_model = "Intuicyjny model pojęcia." if lang == "pl" else "Intuitive concept model."
            emb_vec = fallback_semantic_vector(f"{title} {domain} {summary}")
        else:
            winner, emb_vec, _metrics = picked
            title = sanitize_dashes(winner["topic"])
            domain = sanitize_dashes(winner["domain"] or "General")
            # Store the crisp 1-2 sentence topic hook in summary so Focus header shows a meaningful lead
            # instead of internal recommendation meta-text ("idealny na oddech od...").
            summary = sanitize_dashes(winner["intuitive_model"] or winner["short_reason"])
            intuitive_model = sanitize_dashes(winner["intuitive_model"] or winner["short_reason"])

        concept = create_concept(
            title=title,
            domain=domain,
            summary=summary,
            intuitive_model=intuitive_model,
            difficulty=profile.get("grounding_level", "intermediate"),
            status=target_status,
            embedding=emb_vec,
            source_mode=role,
        )
        # Only schedule background embedding if Ollama failed and we had to use 64-dim fallback
        if not is_real_embedding(emb_vec):
            schedule_concept_embedding(concept["id"], f"{title} {domain} {summary}")
        results[role] = concept

    if target_status == "suggested":
        update_daily_generated_date(date.today().isoformat())

    logger.info(f"Stored {target_status} vector-ranked 4-card batch: {[c['title'] for c in results.values()]}")
    return results


async def generate_batch_concept_suggestions(
    current_action: str = "skipped",
    force: bool = True,
) -> Dict[str, Any]:
    """
    Return today's 4-card feed.
    - Reuses today's suggested cards when force=False.
    - Promotes pre-computed background 'queued' vector-ranked cards INSTANTLY if available!
    - Otherwise runs the full Vector + Reasoning + bge-m3 MMR pipeline synchronously,
      then silently pre-computes the next queued batch in the background.
    """
    username = current_user.get()
    lock = _get_batch_lock(username)

    async with lock:
        profile = get_profile()
        today_str = date.today().isoformat()
        if not force:
            existing = get_latest_batch_proposals()
            is_today = (profile.get("daily_generated_date") == today_str)
            if existing and len(existing) >= 4 and is_today:
                return existing

        # Instant promotion from pre-computed background vector queue!
        queued = get_queued_batch_proposals()
        if queued and len(queued) >= 4:
            promoted = promote_queued_batch_to_suggested(retire_action=current_action)
            if promoted and len(promoted) >= 4:
                update_daily_generated_date(today_str)
                logger.info(f"Instantly promoted queued vector-ranked batch for user={username}")
                schedule_background_batch_pregen()
                return promoted

        results = await _run_vector_reasoning_pipeline(
            target_status="suggested",
            retire_action=current_action,
        )

    schedule_background_batch_pregen()
    return results


async def generate_active_session_package(concept_id: int) -> Dict[str, Any]:
    """
    Synthesize both a captivating rich introduction (story/analogy/problem genesis)
    and a clean, natural external LLM prompt for the active learning session.
    Updates the concept in database with the rich introduction.
    """
    concept = get_concept(concept_id)
    if not concept:
        return {"concept": None, "prompt": ""}

    mastered = get_mastered_concepts(limit=6)
    known = [m["title"] for m in mastered if m["id"] != concept_id]
    profile = get_profile()

    rich_intro = concept.get("intuitive_model") or ""
    prompt_text = ""

    try:
        sys_prompt, user_prompt = build_active_session_synthesis_prompts(
            concept_title=concept["title"],
            domain=concept.get("domain", "General"),
            summary=concept.get("summary", ""),
            known_concepts=known,
            profile=profile
        )
        parsed = await generate_ai_json(sys_prompt, user_prompt)
        ai_rich_intro = parsed.get("rich_intro") or parsed.get("intro") or ""
        ai_prompt = parsed.get("prompt") or parsed.get("text") or ""

        if ai_rich_intro and len(ai_rich_intro.strip()) > 30:
            rich_intro = sanitize_dashes(ai_rich_intro.strip())
            update_concept_intuitive_model(concept_id, rich_intro)

        if ai_prompt and len(ai_prompt.strip()) > 15:
            prompt_text = sanitize_dashes(ai_prompt.strip())
    except Exception as e:
        logger.warning(f"Active session package synthesis notice ({e}), using fallback builder.")

    if not prompt_text:
        prompt_text = build_external_learning_prompt(
            concept_title=concept["title"],
            domain=concept.get("domain", "General"),
            intuitive_model=rich_intro,
            known_concepts=known,
            profile=profile
        )

    updated_concept = get_concept(concept_id)
    # Default starter chips for immediate 1-tap Rabbit-Hole exploration
    chips = _parse_concept_chips(updated_concept)
    if not chips:
        lang = profile.get("language", "pl") if profile else "pl"
        chips = (
            [
                "Wyjaśnij to przez codzienną analogię",
                "Co by się stało, gdyby złamać tę zasadę?",
                "Pokaż zaskakujący przykład ze świata",
            ]
            if lang == "pl" else
            [
                "Explain with an everyday analogy",
                "What if we broke this core rule?",
                "Show a surprising real-world example",
            ]
        )
        update_concept_chips(concept_id, chips)
        updated_concept = get_concept(concept_id)

    return {
        "concept": updated_concept,
        "prompt": prompt_text,
        "chips": chips,
        "related_concepts": find_related_concepts_for_concept(updated_concept),
    }


async def generate_dynamic_learning_prompt(concept_id: int) -> str:
    """
    Synthesize a tailored prompt for external LLMs using AI.
    """
    pkg = await generate_active_session_package(concept_id)
    return pkg.get("prompt") or ""


def save_topic_as_spark(title: str, domain: str, summary: str, concept_id: Optional[int] = None) -> Dict[str, Any]:
    """Save a proposed topic directly into the user's sparks inbox."""
    raw_text = f"{title} ({domain}): {summary}".strip()
    spark = create_spark(
        raw_text=raw_text,
        parent_concept_id=concept_id,
        embedding=fallback_semantic_vector(raw_text)
    )
    if spark.get("id"):
        schedule_spark_embedding(spark["id"], raw_text)
    logger.info(f"Saved topic '{title}' to sparks inbox.")
    return spark


def get_learning_prompt(concept_id: int) -> str:
    """Build the external LLM prompt for a specific concept."""
    concept = get_concept(concept_id)
    if not concept:
        return ""

    mastered = get_mastered_concepts(limit=6)
    known = [m["title"] for m in mastered if m["id"] != concept_id]
    profile = get_profile()

    return build_external_learning_prompt(
        concept_title=concept["title"],
        domain=concept.get("domain", "general"),
        intuitive_model=concept.get("intuitive_model"),
        known_concepts=known,
        profile=profile
    )


async def select_starter_topic(
    title: str,
    domain: Optional[str] = None,
    summary: Optional[str] = None
) -> Dict[str, Any]:
    """
    Directly adopt the user's chosen starter topic card.
    Generates an intuitive model and prompt tailored specifically for that exact topic.
    """
    reject_all_suggested_concepts(new_status="skipped")
    profile = get_profile()
    topic_domain = domain or "General"
    topic_summary = summary or ""

    # Generate intuitive model using AI tailored to the user's grounding level
    intuitive_model = ""
    try:
        sys_prompt, user_prompt = build_direct_topic_prompts(
            title=title,
            domain=topic_domain,
            summary=topic_summary,
            profile=profile
        )
        parsed = await generate_ai_json(sys_prompt, user_prompt)
        intuitive_model = parsed.get("intuitive_model") or ""
        if not topic_summary:
            topic_summary = intuitive_model or parsed.get("short_reason") or ""
    except Exception as e:
        logger.warning(f"Intuitive model generation notice for '{title}': {e}")
        intuitive_model = topic_summary

    emb_text = f"{title} {topic_domain} {topic_summary}"
    concept = create_concept(
        title=title,
        domain=topic_domain,
        summary=topic_summary,
        intuitive_model=intuitive_model,
        difficulty=profile.get("grounding_level", "intermediate"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="starter_select"
    )
    schedule_concept_embedding(concept["id"], emb_text)

    logger.info(f"Directly activated starter topic: {title}")
    return concept


async def create_concept_from_user_thought(
    thought: str,
    language: Optional[str] = None
) -> Dict[str, Any]:
    """
    Directly transform a user's custom thought/query into an active concept on the dashboard.
    """
    reject_all_suggested_concepts(new_status="skipped")
    profile = get_profile()
    lang = language or profile.get("language", "pl")

    title = thought.strip()
    domain = "General"
    summary = thought.strip()
    intuitive_model = ""

    try:
        sys_prompt, user_prompt = build_thought_to_concept_prompts(
            thought=thought,
            profile=profile
        )
        parsed = await generate_ai_json(sys_prompt, user_prompt)
        if parsed.get("topic"):
            title = parsed["topic"].strip()
        if parsed.get("domain"):
            domain = parsed["domain"].strip()
        intuitive_model = (parsed.get("intuitive_model") or "").strip()
        if intuitive_model:
            summary = intuitive_model
        elif parsed.get("short_reason"):
            summary = parsed["short_reason"].strip()
    except Exception as e:
        logger.warning(f"AI parsing notice for thought '{thought}': {e}")
        if len(title) > 60:
            title = title[:60].strip()

    emb_text = f"{title} {domain} {summary}"
    concept = create_concept(
        title=title,
        domain=domain,
        summary=summary,
        intuitive_model=intuitive_model,
        difficulty=profile.get("grounding_level", "builder"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="user_thought"
    )
    schedule_concept_embedding(concept["id"], emb_text)

    logger.info(f"Directly activated concept from user thought: {title}")
    return concept


async def generate_concept_suggestion(
    vector: str = "adjacent",
    user_input: Optional[str] = None,
    spark_id: Optional[int] = None,
    current_action: str = "skip"
) -> Dict[str, Any]:
    """
    Generate an associative concept suggestion according to the chosen compass vector.
    """
    # 1. Update any existing suggested concept
    reject_all_suggested_concepts(new_status=current_action)

    # 2. Gather context
    recent = get_recent_concepts(limit=8)
    mastered = get_mastered_concepts(limit=50)
    all_titles = get_all_concept_titles()
    previously_proposed = get_previously_proposed_concepts(limit=20)
    recent_questions = get_recent_user_questions(limit=10)
    skipped = get_skipped_or_abandoned_concepts(limit=12)
    liked = get_liked_concepts(limit=10)
    profile = get_profile()

    extra_context = user_input
    selected_spark = None

    # Special handling for 'spark' vector
    if vector == "spark":
        sparks = get_sparks(status="inbox", limit=10)
        if spark_id:
            selected_spark = next((s for s in sparks if s["id"] == spark_id), None)
        elif sparks:
            selected_spark = sparks[0]

        if selected_spark:
            extra_context = selected_spark["raw_text"]
        else:
            # Fallback if no sparks exist: treat as adjacent
            vector = "adjacent"

    # 3. Build generation prompts from i18n templates
    system_prompt, user_prompt = build_generation_prompts(
        vector=vector,
        recent_concepts=recent,
        all_titles=all_titles,
        profile=profile,
        extra_context=extra_context,
        mastered_count=len(mastered),
        previously_proposed=previously_proposed,
        recent_user_questions=recent_questions,
        skipped_concepts=skipped,
        liked_concepts=liked,
    )

    # 4. Generate with AI
    result = await generate_ai_json(system_prompt, user_prompt)

    title = result.get("topic") or result.get("title")
    if not title:
        raise AIError("AI did not return a valid topic title.")

    domain = result.get("domain", "general")
    intuitive_model = result.get("intuitive_model") or result.get("connection", "")
    summary = intuitive_model or result.get("summary", "") or result.get("short_reason", "")
    difficulty = result.get("difficulty", "intermediate")
    logical_reason = result.get("short_reason") or result.get("logical_reason") or result.get("connection") or summary

    # 5. Save concept with instant fallback vector, compute real embedding in background
    emb_text = f"{title} {domain} {summary}"
    concept = create_concept(
        title=title,
        domain=domain,
        summary=summary,
        intuitive_model=intuitive_model,
        difficulty=difficulty,
        status="suggested",
        embedding=fallback_semantic_vector(emb_text),
        source_mode=vector
    )
    schedule_concept_embedding(concept["id"], emb_text)

    # 7. If there's a recent concept or parent, create an associative bridge
    if recent and vector in ("adjacent", "deep_dive", "cross_domain"):
        parent_id = recent[0]["id"]
        create_bridge(
            source_id=parent_id,
            target_id=concept["id"],
            bridge_type=vector,
            logical_reason=logical_reason
        )

    # If converted from spark, mark spark converted
    if selected_spark:
        update_spark_status(selected_spark["id"], "converted")

    logger.info(f"Generated concept: {title} via vector: {vector}")
    return concept


async def complete_session_with_coexplored(
    concept_id: int,
    co_explored_text: Optional[str] = None,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Complete active session instantly (~5ms DB write).
    Distills the 'Aha!' essence, parses optional co-explored concepts, computes bge-m3 embeddings,
    and pre-generates the next daily batch asynchronously in the background so saving feels instantaneous.
    """
    concept = get_concept(concept_id)
    if not concept:
        raise ValueError(f"Concept {concept_id} not found")

    username = current_user.get()
    profile = get_profile()
    messages = get_session_messages(concept_id, limit=40)
    transcript = "\n".join(
        f"{m['role'].upper()}: {m['content'][:500]}"
        for m in messages
    ).strip()

    # 1. Mark main concept mastered immediately (instant response!)
    result = complete_multiconcept_session(
        active_concept_id=concept_id,
        extra_concepts=[],
        notes=notes,
    )
    result["essence"] = concept.get("essence") or ""

    # Ensure main concept has a real bge-m3 embedding in background if missing
    if not concept.get("embedding"):
        emb_text = f"{concept['title']} {concept.get('domain', '')} {concept.get('summary', '')}"
        schedule_concept_embedding(concept_id, emb_text)

    # 2. Run AI Essence distillation, co-explored parsing, embeddings & next-batch pregen in background
    async def _post_complete_enrichment():
        token = current_user.set(username)
        try:
            extra_concepts: List[Dict[str, Any]] = []
            essence_text = ""

            try:
                sys_p, user_p = build_session_essence_prompts(
                    concept=concept,
                    transcript=transcript or (concept.get("intuitive_model") or concept.get("summary") or ""),
                    notes=notes or co_explored_text,
                    profile=profile,
                )
                parsed = await generate_ai_json(sys_p, user_p)
                essence_text = (parsed.get("essence") or "").strip()
                for it in parsed.get("concepts") or []:
                    if it.get("title") and it["title"].strip().lower() != concept["title"].strip().lower():
                        extra_concepts.append({
                            "title": it["title"].strip(),
                            "domain": it.get("domain", concept.get("domain", "general")),
                            "summary": it.get("summary", ""),
                            "reason": it.get("reason", "Discovered in Rabbit-Hole thread"),
                        })
            except Exception as e:
                logger.warning(f"Background session essence synthesis notice: {e}")

            if co_explored_text and co_explored_text.strip():
                try:
                    sys_prompt, user_prompt = build_multiconcept_parse_prompts(
                        raw_text=co_explored_text.strip(),
                        main_topic=concept["title"],
                        language=profile.get("language", "pl"),
                    )
                    parsed = await generate_ai_json(sys_prompt, user_prompt)
                    seen = {c["title"].lower() for c in extra_concepts}
                    for it in parsed.get("concepts", []):
                        t = (it.get("title") or "").strip()
                        if t and t.lower() != concept["title"].lower() and t.lower() not in seen:
                            seen.add(t.lower())
                            extra_concepts.append({
                                "title": t,
                                "domain": it.get("domain", concept.get("domain", "general")),
                                "summary": it.get("summary", ""),
                                "reason": it.get("reason", "Co-explored in session"),
                            })
                except Exception as e:
                    logger.warning(f"Background co-explored concept parsing notice: {e}")

            if essence_text:
                update_concept_essence(concept_id, essence_text)

            if extra_concepts:
                extra_res = complete_multiconcept_session(
                    active_concept_id=concept_id,
                    extra_concepts=extra_concepts[:4],
                    notes=notes,
                )
                for cid in extra_res.get("co_explored_ids", []):
                    c = get_concept(cid)
                    if c and not c.get("embedding"):
                        emb_text = f"{c['title']} {c.get('domain', '')} {c.get('summary', '')}"
                        schedule_concept_embedding(cid, emb_text)

            schedule_background_batch_pregen()
        except Exception as e:
            logger.warning(f"Background post-complete enrichment notice for concept {concept_id}: {e}")
        finally:
            current_user.reset(token)

    _track_bg_task(_post_complete_enrichment())
    return result


async def leave_active_session_silently(concept_id: int) -> Dict[str, Any]:
    """
    Effortless zero-guilt exit from Focus Reader back to the Daily Feed.
    If the concept has real content or chat history, silently marks it explored (mastered)
    and distills its essence in the background if not yet distilled - ZERO modal friction.
    """
    concept = get_concept(concept_id)
    if not concept:
        return {"status": "not_found"}

    intro_len = len((concept.get("intuitive_model") or "").strip())
    messages = get_session_messages(concept_id, limit=40)
    has_substance = intro_len >= 180 or len(messages) > 0

    if not has_substance and not concept.get("mastered_at"):
        # User left before intro finished - return to suggested only if it wasn't a one-off thought/incursion
        if concept.get("source_mode") in ("adjacent", "deep_dive", "cross_domain", "mental_fog"):
            update_concept_status(concept_id, "suggested")
        else:
            update_concept_status(concept_id, "abandoned")
        return {"status": "returned_to_feed"}

    # Silently mark explored (mastered) so it appears in History and never locks the user in
    update_concept_status(concept_id, "mastered")

    # Auto-wire bge-m3 semantic bridges into Constellation immediately if embedding is ready
    raw_emb = concept.get("embedding")
    if isinstance(raw_emb, str) and raw_emb:
        try:
            vec = json.loads(raw_emb)
            if is_real_embedding(vec):
                sync_semantic_bridges_for_concept(concept_id, vec)
        except Exception:
            pass

    # Refresh background queued batch so next 'Nowe tematy' incorporates this reading
    clear_queued_proposals()
    schedule_background_batch_pregen()

    # Only run background Auto-Essence if not already synthesized (or if new chat turns happened)
    needs_essence = not (concept.get("essence") or "").strip() or len(messages) >= 2
    if needs_essence:
        username = current_user.get()
        profile = get_profile()
        transcript = "\n".join(
            f"{m['role'].upper()}: {m['content'][:500]}"
            for m in messages
        ).strip()

        async def _silent_essence_job():
            token = current_user.set(username)
            try:
                sys_p, user_p = build_session_essence_prompts(
                    concept=concept,
                    transcript=transcript or (concept.get("intuitive_model") or concept.get("summary") or ""),
                    notes=None,
                    profile=profile,
                )
                parsed = await generate_ai_json(sys_p, user_p)
                essence_text = sanitize_dashes((parsed.get("essence") or "").strip())
                if essence_text:
                    update_concept_essence(concept_id, essence_text)
                extra_concepts = []
                for it in parsed.get("concepts") or []:
                    if it.get("title") and it["title"].strip().lower() != concept["title"].strip().lower():
                        extra_concepts.append({
                            "title": sanitize_dashes(it["title"].strip()),
                            "domain": sanitize_dashes(it.get("domain", concept.get("domain", "general"))),
                            "summary": sanitize_dashes(it.get("summary", "")),
                            "reason": sanitize_dashes(it.get("reason", "Discovered while exploring")),
                        })
                if extra_concepts:
                    extra_res = complete_multiconcept_session(
                        active_concept_id=concept_id,
                        extra_concepts=extra_concepts[:3],
                        notes=None,
                    )
                    for cid in extra_res.get("co_explored_ids", []):
                        c = get_concept(cid)
                        if c and not c.get("embedding"):
                            schedule_concept_embedding(cid, f"{c['title']} {c.get('domain', '')} {c.get('summary', '')}")
            except Exception as e:
                logger.debug(f"Silent background essence notice for concept {concept_id}: {e}")
            finally:
                current_user.reset(token)

        _track_bg_task(_silent_essence_job())

    return {"status": "saved_silently"}


async def create_concept_from_thought_fast(thought: str, language: Optional[str] = None) -> Dict[str, Any]:
    """
    Fast path for the Daily Feed Spotlight bar: turns a user thought into an active concept
    quickly so Focus opens immediately and streams the micro-essay live!
    """
    profile = get_profile()
    raw = sanitize_dashes(thought.strip())
    title = raw[:72].strip()
    domain = "Odkrycie" if (language or profile.get("language", "pl")) == "pl" else "Discovery"
    summary = raw

    try:
        sys_prompt, user_prompt = build_thought_to_concept_prompts(thought=raw, profile=profile)
        parsed = await generate_ai_json(sys_prompt, user_prompt)
        if parsed.get("topic"):
            title = sanitize_dashes(parsed["topic"].strip())
        if parsed.get("domain"):
            domain = sanitize_dashes(parsed["domain"].strip())
        if parsed.get("intuitive_model"):
            summary = sanitize_dashes(parsed["intuitive_model"].strip())
        elif parsed.get("short_reason"):
            summary = sanitize_dashes(parsed["short_reason"].strip())
    except Exception as e:
        logger.debug(f"Fast thought title synthesis notice: {e}")

    emb_text = f"{title} {domain} {summary}"
    concept = create_concept(
        title=title,
        domain=domain,
        summary=summary,
        intuitive_model="",
        difficulty=profile.get("grounding_level", "builder"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="user_thought",
    )
    schedule_concept_embedding(concept["id"], emb_text)
    return concept


async def generate_dynamic_starter_cards(
    interests: List[str],
    level: str,
    recent_thought: Optional[str] = None,
    rejected_topics: Optional[List[str]] = None,
    language: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Generate 4 custom, captivating starter cards using AI based on the user's onboarding choices.
    Falls back gracefully to localized default cards if AI fails.
    """
    profile = get_profile()
    lang = language or profile.get("language", "pl")

    try:
        sys_prompt, user_prompt = build_cold_start_generation_prompts(
            interests=interests,
            level=level,
            recent_thought=recent_thought,
            rejected_topics=rejected_topics,
            language=lang
        )
        parsed = await generate_ai_json(sys_prompt, user_prompt)
        cards = parsed.get("cards", [])
        if len(cards) >= 4:
            return cards[:4]
    except Exception as e:
        logger.warning(f"Dynamic starter cards generation notice ({e}), using default cards.")

    prompts = load_prompts(lang)
    return prompts.get("cold_start_cards", [])


# ─── Semantic RAG (bge-m3) ───

def _parse_concept_chips(concept: Optional[Dict[str, Any]]) -> List[str]:
    if not concept:
        return []
    raw = concept.get("follow_up_chips")
    if isinstance(raw, list):
        return [str(x) for x in raw if x]
    if isinstance(raw, str) and raw.strip():
        try:
            arr = json.loads(raw)
            if isinstance(arr, list):
                return [str(x) for x in arr if x]
        except Exception:
            pass
    return []


def find_related_concepts_for_concept(
    concept: Optional[Dict[str, Any]],
    top_k: int = 3,
    min_sim: float = 0.40,
) -> List[Dict[str, Any]]:
    """Use stored bge-m3 embeddings to find semantically overlapping mastered concepts."""
    if not concept:
        return []
    raw_emb = concept.get("embedding")
    if isinstance(raw_emb, str):
        try:
            vec = json.loads(raw_emb)
        except Exception:
            vec = None
    elif isinstance(raw_emb, list):
        vec = raw_emb
    else:
        vec = None

    if not vec or len(vec) < 16:
        return []

    mastered = get_mastered_concepts_with_embeddings(limit=200)
    scored: List[Tuple[float, Dict[str, Any]]] = []
    for m in mastered:
        if m["id"] == concept.get("id"):
            continue
        # Ignore unvisited auto-extracted co_explored stubs so we only link real explored threads
        if m.get("source_mode") == "co_explored" and (m.get("intro_len") or 0) < 40:
            continue
        m_vec = m.get("embedding")
        if not m_vec or len(m_vec) != len(vec):
            continue
        sim = cosine_similarity(vec, m_vec)
        if sim >= min_sim:
            scored.append((sim, {
                "id": m["id"],
                "title": m["title"],
                "domain": m.get("domain", ""),
                "summary": m.get("summary", ""),
                "essence": m.get("essence", ""),
                "similarity": round(sim, 3),
            }))

    scored.sort(key=lambda x: x[0], reverse=True)
    # Deduplicate near-identical Polish/stem titles
    unique_items: List[Dict[str, Any]] = []
    seen_token_sets: List[List[str]] = []
    for _, item in scored:
        toks = _concept_tokens(item["title"])
        if any(_tokens_match_polish(toks, prev) for prev in seen_token_sets):
            continue
        seen_token_sets.append(toks)
        unique_items.append(item)
        if len(unique_items) >= top_k:
            break
    return unique_items


# ─── Built-in Rabbit-Hole Streaming Chat ───

_CHIPS_START = "<<<CHIPS>>>"
_CHIPS_END = "<<<END_CHIPS>>>"


def _extract_chips_from_reply(full_text: str) -> Tuple[str, List[str]]:
    idx = full_text.find(_CHIPS_START)
    if idx == -1:
        return full_text.strip(), []
    clean_body = full_text[:idx].strip()
    rest = full_text[idx + len(_CHIPS_START):]
    end_idx = rest.find(_CHIPS_END)
    raw_json = rest[:end_idx].strip() if end_idx != -1 else rest.strip()
    chips: List[str] = []
    try:
        parsed = json.loads(raw_json)
        if isinstance(parsed, list):
            chips = [str(c).strip() for c in parsed if str(c).strip()][:4]
    except Exception:
        # Fallback: extract quoted strings (supports richer 8-15 word follow-up questions)
        found = re.findall(r'"([^"]{4,160})"', raw_json)
        chips = found[:4]
    return clean_body, chips


async def _iter_stream_with_keepalive(
    source_iter: AsyncIterator[str],
    interval: float = 3.0,
) -> AsyncIterator[Optional[str]]:
    """
    Yield text deltas from an async iterator while emitting None keepalive ticks every `interval` seconds.
    Keeps iOS Safari / 5G / reverse-proxy SSE connections alive during LLM thinking pauses.
    """
    queue: asyncio.Queue = asyncio.Queue()
    sentinel = object()

    async def _pump():
        try:
            async for chunk in source_iter:
                await queue.put(("data", chunk))
        except Exception as exc:
            await queue.put(("error", exc))
        finally:
            await queue.put(("done", sentinel))

    pump_task = asyncio.create_task(_pump())
    try:
        while True:
            try:
                kind, payload = await asyncio.wait_for(queue.get(), timeout=interval)
            except asyncio.TimeoutError:
                yield None
                continue
            if kind == "data":
                yield payload
            elif kind == "error":
                raise payload
            else:
                break
    finally:
        if not pump_task.done():
            pump_task.cancel()


async def stream_concept_intro(concept_id: int) -> AsyncIterator[str]:
    """
    Stream a crisp, short 2-3 paragraph opening hook directly to the Focus screen over SSE,
    extracting 3 dynamic 1-tap follow-up chips and saving both to SQLite.
    """
    concept = get_concept(concept_id)
    if not concept:
        yield f"event: error\ndata: {json.dumps({'error': 'Concept not found'})}\n\n"
        return

    profile = get_profile()
    lang = profile.get("language", "pl")
    related = find_related_concepts_for_concept(concept, top_k=3)
    llm_messages = build_intro_stream_messages(concept, related_concepts=related, profile=profile)

    full_buffer = ""
    emitted_len = 0
    marker_seen = False
    hold_tail = len(_CHIPS_START) + 2

    try:
        async for delta in _iter_stream_with_keepalive(stream_ai_chat(llm_messages), interval=3.0):
            if delta is None:
                yield ": keepalive\n\n"
                continue
            full_buffer += delta
            if marker_seen:
                continue
            m_idx = full_buffer.find(_CHIPS_START)
            if m_idx != -1:
                marker_seen = True
                to_send = full_buffer[emitted_len:m_idx]
                if to_send:
                    emitted_len = m_idx
                    yield f"event: delta\ndata: {json.dumps({'delta': to_send}, ensure_ascii=False)}\n\n"
            else:
                safe_end = max(emitted_len, len(full_buffer) - hold_tail)
                if safe_end > emitted_len:
                    to_send = full_buffer[emitted_len:safe_end]
                    emitted_len = safe_end
                    yield f"event: delta\ndata: {json.dumps({'delta': to_send}, ensure_ascii=False)}\n\n"

        clean_body, chips = _extract_chips_from_reply(full_buffer)
        clean_body = sanitize_dashes(clean_body)
        chips = [sanitize_dashes(c) for c in chips]
        if not marker_seen and len(clean_body) > emitted_len:
            rem = clean_body[emitted_len:]
            if rem:
                yield f"event: delta\ndata: {json.dumps({'delta': rem}, ensure_ascii=False)}\n\n"

        if not chips:
            chips = (
                [
                    "Jak dokładnie mogę zastosować ten mechanizm w codziennym myśleniu lub decyzjach?",
                    "Jaki jest najciekawszy wyjątek, w którym ta zasada przestaje działać?",
                    "Pokaż krok po kroku prosty przykład z życia, który najlepiej to utrwala",
                ]
                if lang == "pl" else
                [
                    "How can I actually apply this mental model in everyday thinking or decisions?",
                    "What is the most surprising edge case where this principle breaks down?",
                    "Walk me through one vivid real-world example that makes this unforgettable",
                ]
            )

        update_concept_intuitive_model(concept_id, clean_body)
        update_concept_chips(concept_id, chips)
        updated = get_concept(concept_id)
        schedule_background_batch_pregen()
        yield f"event: done\ndata: {json.dumps({'concept': updated, 'chips': chips, 'related_concepts': related}, ensure_ascii=False)}\n\n"
    except Exception as e:
        logger.warning(f"Intro stream error on concept {concept_id}: {e}")
        yield f"event: error\ndata: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"


def activate_starter_fast(
    title: str,
    domain: Optional[str] = None,
    summary: Optional[str] = None,
) -> Dict[str, Any]:
    """Instantly create and activate a starter concept so the UI can stream its intro live."""
    reject_all_suggested_concepts(new_status="skipped")
    profile = get_profile()
    topic_domain = (domain or "General").strip()
    topic_summary = (summary or "").strip()
    emb_text = f"{title} {topic_domain} {topic_summary}"
    concept = create_concept(
        title=title.strip(),
        domain=topic_domain,
        summary=topic_summary,
        intuitive_model="",
        difficulty=profile.get("grounding_level", "builder"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="starter_select",
    )
    schedule_concept_embedding(concept["id"], emb_text)
    return concept


async def stream_rabbit_hole_turn(
    concept_id: int,
    user_message: str,
    mode: str = "free",
) -> AsyncIterator[str]:
    """
    Stream a live SSE Rabbit-Hole turn (`event: delta`, `event: done`, `event: error`),
    holding back the trailing <<<CHIPS>>> block so users see clean live prose.
    """
    concept = get_concept(concept_id)
    if not concept:
        yield f"event: error\ndata: {json.dumps({'error': 'Concept not found'})}\n\n"
        return

    username = current_user.get()
    profile = get_profile()
    lang = profile.get("language", "pl")
    history = get_session_messages(concept_id, limit=30)
    related = find_related_concepts_for_concept(concept, top_k=3)

    # Display text for mode-only taps
    display_user_msg = (user_message or "").strip()
    if not display_user_msg and mode != "free":
        prompts_data = load_prompts(lang)
        display_user_msg = prompts_data.get("rabbit_hole_chat", {}).get("mode_hints", {}).get(mode, mode)

    # Save user turn immediately
    user_row = add_session_message(concept_id, "user", display_user_msg, username=username)
    yield f"event: user_saved\ndata: {json.dumps({'message': user_row}, ensure_ascii=False)}\n\n"

    llm_messages = build_rabbit_hole_chat_messages(
        concept=concept,
        history_messages=history,
        user_message=user_message,
        mode=mode,
        related_concepts=related,
        profile=profile,
    )

    full_buffer = ""
    emitted_len = 0
    marker_seen = False
    hold_tail = len(_CHIPS_START) + 2

    try:
        async for delta in _iter_stream_with_keepalive(stream_ai_chat(llm_messages), interval=3.0):
            if delta is None:
                yield ": keepalive\n\n"
                continue
            full_buffer += delta
            if marker_seen:
                continue
            m_idx = full_buffer.find(_CHIPS_START)
            if m_idx != -1:
                marker_seen = True
                to_send = full_buffer[emitted_len:m_idx]
                if to_send:
                    emitted_len = m_idx
                    yield f"event: delta\ndata: {json.dumps({'delta': to_send}, ensure_ascii=False)}\n\n"
            else:
                safe_end = max(emitted_len, len(full_buffer) - hold_tail)
                if safe_end > emitted_len:
                    to_send = full_buffer[emitted_len:safe_end]
                    emitted_len = safe_end
                    yield f"event: delta\ndata: {json.dumps({'delta': to_send}, ensure_ascii=False)}\n\n"

        # Flush any remaining clean text if marker never appeared
        clean_body, chips = _extract_chips_from_reply(full_buffer)
        clean_body = sanitize_dashes(clean_body)
        chips = [sanitize_dashes(c) for c in chips]
        if not marker_seen and len(clean_body) > emitted_len:
            rem = clean_body[emitted_len:]
            if rem:
                yield f"event: delta\ndata: {json.dumps({'delta': rem}, ensure_ascii=False)}\n\n"

        if not chips:
            chips = (
                [
                    "Pokaż konkretny przykład z życia",
                    "Jak to działa pod maską?",
                    "Co by było, gdyby odwrócić tę zasadę?",
                ]
                if lang == "pl" else
                [
                    "Show a vivid real-world example",
                    "How does this work under the hood?",
                    "What if we flipped this rule?",
                ]
            )

        assistant_row = add_session_message(
            concept_id, "assistant", clean_body, chips=chips, username=username
        )
        update_concept_chips(concept_id, chips)

        yield f"event: done\ndata: {json.dumps({'message': assistant_row, 'chips': chips, 'related_concepts': related}, ensure_ascii=False)}\n\n"
    except Exception as e:
        logger.warning(f"Rabbit-Hole stream error on concept {concept_id}: {e}")
        yield f"event: error\ndata: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"


# ─── Inkursja (World Collision Mode) ───

_DEFAULT_INCURSION_WORLDS_PL = [
    "Teoria gier", "Kolonia mrówek", "Czarne dziury", "Muzyka i harmonia",
    "Kryptografia", "Kompresja wideo", "Ewolucja biologiczna", "Ekonomia behawioralna",
    "Architektura gotycka", "Sieci neuronowe", "Układ odpornościowy", "Termodynamika",
    "Językoznawstwo", "Algorytmy routingu", "Pamięć ludzka", "Teoria chaosu",
]
_DEFAULT_INCURSION_WORLDS_EN = [
    "Game Theory", "Ant Colonies", "Black Holes", "Musical Harmony",
    "Cryptography", "Video Compression", "Biological Evolution", "Behavioral Economics",
    "Gothic Architecture", "Neural Networks", "Immune System", "Thermodynamics",
    "Linguistics", "Internet Routing", "Human Memory", "Chaos Theory",
]


def pick_random_incursion_pair() -> Dict[str, str]:
    """
    Pick two maximally distant concepts from the user's Constellation using bge-m3 embeddings,
    or a curated surprising pair if the user has fewer than 2 mastered concepts.
    """
    profile = get_profile()
    lang = profile.get("language", "pl")
    mastered = get_mastered_concepts_with_embeddings(limit=80)

    if len(mastered) >= 2:
        # Try to find a pair with lowest cosine similarity (most distant worlds!)
        candidates = [m for m in mastered if m.get("embedding")]
        if len(candidates) >= 2:
            pairs = []
            sample = candidates[:25]
            for i in range(len(sample)):
                for j in range(i + 1, len(sample)):
                    va, vb = sample[i]["embedding"], sample[j]["embedding"]
                    if len(va) == len(vb):
                        pairs.append((cosine_similarity(va, vb), sample[i]["title"], sample[j]["title"]))
            if pairs:
                pairs.sort(key=lambda x: x[0])
                top_distant = pairs[: min(5, len(pairs))]
                _, wa, wb = random.choice(top_distant)
                return {"world_a": wa, "world_b": wb}
        a, b = random.sample(mastered, 2)
        return {"world_a": a["title"], "world_b": b["title"]}

    pool = _DEFAULT_INCURSION_WORLDS_PL if lang == "pl" else _DEFAULT_INCURSION_WORLDS_EN
    wa, wb = random.sample(pool, 2)
    return {"world_a": wa, "world_b": wb}


async def trigger_incursion(world_a: str, world_b: str) -> Dict[str, Any]:
    """Collide two worlds into an active Incursion exploration session without wiping today's feed."""
    profile = get_profile()
    lang = profile.get("language", "pl")
    prev_active = get_active_concept()
    if prev_active:
        await leave_active_session_silently(prev_active["id"])

    sys_p, user_p = build_incursion_prompts(world_a, world_b, profile=profile)
    parsed = await generate_ai_json(sys_p, user_p)

    title = (parsed.get("topic") or f"{world_a} × {world_b}").strip()
    domain = (parsed.get("domain") or ("Inkursja" if lang == "pl" else "Incursion")).strip()
    summary = (parsed.get("short_reason") or f"{world_a} × {world_b}").strip()
    rich_intro = (parsed.get("rich_intro") or summary).strip()
    chips = [str(c).strip() for c in (parsed.get("chips") or []) if str(c).strip()][:4]

    emb_text = f"{title} {domain} {world_a} {world_b} {summary}"
    concept = create_concept(
        title=title,
        domain=domain,
        summary=summary,
        intuitive_model=rich_intro,
        difficulty=profile.get("grounding_level", "builder"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="incursion",
    )
    if chips:
        update_concept_chips(concept["id"], chips)
    schedule_concept_embedding(concept["id"], emb_text)

    # Link to source concepts in graph if they exist
    for w in (world_a, world_b):
        existing = get_concept_by_title(w)
        if existing and existing["id"] != concept["id"]:
            create_bridge(existing["id"], concept["id"], bridge_type="incursion", logical_reason=summary)

    updated = get_concept(concept["id"])
    return {
        "concept": updated,
        "chips": chips,
        "messages": [],
        "related_concepts": find_related_concepts_for_concept(updated),
        "prompt": get_learning_prompt(concept["id"]),
        "state": "CONCEPT_ACTIVE",
    }


# ─── Paradoks (Break Intuition Mode) ───

_paradox_locks: Dict[str, asyncio.Lock] = {}


def _get_paradox_lock(username: str) -> asyncio.Lock:
    lock = _paradox_locks.get(username)
    if lock is None:
        lock = asyncio.Lock()
        _paradox_locks[username] = lock
    return lock


async def get_or_generate_daily_paradox(force_refresh: bool = False) -> Dict[str, Any]:
    """Return today's cached Paradox puzzle for the Daily Feed, or generate & cache a fresh one."""
    username = current_user.get()
    today_str = date.today().isoformat()
    lock = _get_paradox_lock(username)
    async with lock:
        if not force_refresh:
            cached = get_daily_paradox_cache(today_str)
            if cached:
                return cached
        paradox = await generate_paradox_puzzle()
        save_daily_paradox_cache(today_str, paradox)
        return paradox


async def generate_paradox_puzzle() -> Dict[str, Any]:
    profile = get_profile()
    avoid = get_all_concept_titles()[:40]
    sys_p, user_p = build_paradox_prompts(avoid_titles=avoid, profile=profile)
    parsed = await generate_ai_json(sys_p, user_p)
    options = parsed.get("options") or []
    if len(options) < 2:
        raise AIError("AI returned incomplete paradox options.")
    return {
        "question": (parsed.get("question") or "").strip(),
        "options": [str(o).strip() for o in options[:4]],
        "correct_index": int(parsed.get("correct_index", 0)) % len(options[:4]),
        "reveal_title": (parsed.get("reveal_title") or "Paradoks").strip(),
        "domain": (parsed.get("domain") or "General").strip(),
        "reveal_explanation": (parsed.get("reveal_explanation") or "").strip(),
        "chips": [str(c).strip() for c in (parsed.get("chips") or []) if str(c).strip()][:4],
    }


async def adopt_paradox_as_session(paradox: Dict[str, Any]) -> Dict[str, Any]:
    profile = get_profile()
    prev_active = get_active_concept()
    if prev_active:
        await leave_active_session_silently(prev_active["id"])

    title = (paradox.get("reveal_title") or "Paradoks").strip()
    domain = (paradox.get("domain") or "General").strip()
    summary = (paradox.get("question") or "").strip()
    rich_intro = (paradox.get("reveal_explanation") or summary).strip()
    chips = [str(c).strip() for c in (paradox.get("chips") or []) if str(c).strip()][:4]

    emb_text = f"{title} {domain} {summary}"
    concept = create_concept(
        title=title,
        domain=domain,
        summary=summary,
        intuitive_model=rich_intro,
        difficulty=profile.get("grounding_level", "builder"),
        status="active",
        embedding=fallback_semantic_vector(emb_text),
        source_mode="paradox",
    )
    update_concept_paradox(concept["id"], paradox)
    if chips:
        update_concept_chips(concept["id"], chips)
    schedule_concept_embedding(concept["id"], emb_text)

    updated = get_concept(concept["id"])
    return {
        "concept": updated,
        "chips": chips,
        "messages": [],
        "related_concepts": find_related_concepts_for_concept(updated),
        "prompt": get_learning_prompt(concept["id"]),
        "state": "CONCEPT_ACTIVE",
    }


# ─── Background Daily Batch Pre-Generation ───

_pregen_inflight: set = set()


def schedule_background_batch_pregen() -> None:
    """
    Quietly pre-compute the NEXT 4 vector-ranked cards in the background (status='queued',
    or 'suggested' if none exist yet) so clicking 'Nowe tematy' or opening tomorrow is instant.
    """
    username = current_user.get()
    if username in _pregen_inflight:
        return

    async def _job():
        _pregen_inflight.add(username)
        token = current_user.set(username)
        try:
            lock = _get_batch_lock(username)
            async with lock:
                existing_suggested = get_latest_batch_proposals()
                existing_queued = get_queued_batch_proposals()
                if not existing_suggested or len(existing_suggested) < 4:
                    await _run_vector_reasoning_pipeline(target_status="suggested", retire_action="proposed_unselected")
                    logger.info(f"Pre-generated background suggested vector batch for user={username}")
                elif not existing_queued or len(existing_queued) < 4:
                    await _run_vector_reasoning_pipeline(target_status="queued", retire_action="proposed_unselected")
                    logger.info(f"Pre-generated background queued vector batch for user={username}")
        except Exception as e:
            logger.debug(f"Background batch pregen notice for {username}: {e}")
        finally:
            current_user.reset(token)
            _pregen_inflight.discard(username)

    _track_bg_task(_job())

