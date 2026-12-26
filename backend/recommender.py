"""
CuriosityEngine - Vector Cognitive Profiler, MMR Reranker & Auto-Bridge Engine.
Uses real 1024-dim bge-m3 embeddings from local Ollama to mathematically steer
multi-candidate LLM reasoning, eliminate semantic duplicates, repel disliked zones,
maximize intra-batch diversity, and organically wire the Constellation knowledge graph.
"""

import logging
import math
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple

from .ai import cosine_similarity, sanitize_dashes
from .database import (
    bridge_exists,
    create_bridge,
    get_all_concepts_full_with_embeddings,
    get_mastered_concepts_with_embeddings,
    get_sparks_with_embeddings,
)

logger = logging.getLogger("curiosity.recommender")

FEED_ROLES = ("adjacent", "deep_dive", "cross_domain", "mental_fog")


def is_real_embedding(vec: Optional[List[float]]) -> bool:
    """Distinguish true neural embeddings (e.g. 1024-dim bge-m3) from 64-dim hash fallbacks."""
    return isinstance(vec, list) and len(vec) >= 256


def normalize_vec(vec: List[float]) -> List[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    if norm <= 1e-12:
        return vec
    return [x / norm for x in vec]


def weighted_centroid(weighted_vecs: List[Tuple[float, List[float]]]) -> Optional[List[float]]:
    """Compute an L2-normalized weighted centroid across real embeddings of matching dimension."""
    real_items = [(w, v) for w, v in weighted_vecs if w > 0 and is_real_embedding(v)]
    if not real_items:
        return None
    dim = len(real_items[0][1])
    aligned = [(w, v) for w, v in real_items if len(v) == dim]
    if not aligned:
        return None
    acc = [0.0] * dim
    for w, v in aligned:
        for i in range(dim):
            acc[i] += w * v[i]
    return normalize_vec(acc)


def _max_sim(vec: List[float], pool: List[List[float]]) -> float:
    if not is_real_embedding(vec) or not pool:
        return 0.0
    dim = len(vec)
    best = 0.0
    for pv in pool:
        if len(pv) == dim:
            s = cosine_similarity(vec, pv)
            if s > best:
                best = s
    return best


async def build_vector_cognitive_profile(
    profile: Dict[str, Any],
    recent_questions: List[Dict[str, Any]],
    embed_single_fn: Callable[[str], Awaitable[List[float]]],
    lang: str = "pl",
) -> Dict[str, Any]:
    """
    Build the user's live 1024-dim semantic taste profile from SQLite embeddings:
    - positive_centroid (pinned + liked + inbox sparks + recency-decayed explored)
    - negative_centroid (disliked + skipped/abandoned)
    - latest_anchor_vec (most recent explored concept / user questions)
    - known_vectors & disliked_vectors (for strict semantic dedup & repulsion)
    - vector_digest_text (long-term resonance anchors & isolated frontier nodes for LLM reasoning)
    """
    all_concepts = get_all_concepts_full_with_embeddings(limit=250)
    sparks_emb = get_sparks_with_embeddings()

    pos_weighted: List[Tuple[float, List[float]]] = []
    neg_weighted: List[Tuple[float, List[float]]] = []
    known_vectors: List[List[float]] = []
    disliked_vectors: List[List[float]] = []
    spark_vectors: List[List[float]] = []
    mastered_real: List[Dict[str, Any]] = []

    explored_rank = 0
    for c in all_concepts:
        vec = c.get("embedding")
        if not is_real_embedding(vec):
            continue

        status = c.get("status", "")
        fb = int(c.get("feedback") or 0)
        bm = int(c.get("bookmarked") or 0)

        # Track all mastered, active, suggested, and recently proposed concepts for semantic dedup
        if status in ("mastered", "active", "suggested", "proposed_unselected", "queued"):
            known_vectors.append(vec)

        if fb == -1:
            disliked_vectors.append(vec)
            neg_weighted.append((2.4, vec))
        elif status in ("skipped", "abandoned"):
            disliked_vectors.append(vec)
            neg_weighted.append((0.9, vec))

        if bm == 1:
            pos_weighted.append((2.8, vec))
        if fb == 1:
            pos_weighted.append((2.4, vec))

        if status == "mastered" and fb != -1:
            mastered_real.append(c)
            decay = 0.88 ** explored_rank
            pos_weighted.append((1.1 * decay, vec))
            explored_rank += 1

    for sp in sparks_emb:
        sv = sp.get("embedding")
        if is_real_embedding(sv):
            spark_vectors.append(sv)
            pos_weighted.append((1.4, sv))

    # Day-1 Cold-Start Bootstrap: embed onboarding interests + recent thought if no history vectors exist yet
    if not pos_weighted:
        domains = profile.get("active_domains") or []
        custom = (profile.get("custom_instructions") or "").strip()
        seed_text = f"Interests: {', '.join(domains)}. {custom}".strip()
        if seed_text:
            seed_vec = await embed_single_fn(seed_text)
            if is_real_embedding(seed_vec):
                pos_weighted.append((2.0, seed_vec))

    # Embed most recent user questions as a live curiosity-pull anchor
    question_vec: Optional[List[float]] = None
    if recent_questions:
        q_blob = " | ".join(q.get("content", "")[:140] for q in recent_questions[:4] if q.get("content"))
        if q_blob.strip():
            qv = await embed_single_fn(q_blob)
            if is_real_embedding(qv):
                question_vec = qv
                pos_weighted.append((1.8, qv))

    positive_centroid = weighted_centroid(pos_weighted)
    negative_centroid = weighted_centroid(neg_weighted)

    # Latest anchor blends the most recently explored concept with the user's latest questions
    latest_parts: List[Tuple[float, List[float]]] = []
    if mastered_real:
        latest_parts.append((1.5, mastered_real[0]["embedding"]))
    if question_vec:
        latest_parts.append((1.8, question_vec))
    latest_anchor_vec = weighted_centroid(latest_parts) or positive_centroid

    # Long-Term Semantic Memory: find older concepts (beyond last 3) most resonant with current taste vector
    resonance_anchors: List[str] = []
    if positive_centroid and len(mastered_real) > 3:
        older = mastered_real[3:]
        scored_old = []
        for c in older:
            v = c["embedding"]
            if len(v) == len(positive_centroid):
                scored_old.append((cosine_similarity(v, positive_centroid), c))
        scored_old.sort(key=lambda x: x[0], reverse=True)
        for sim, c in scored_old[:3]:
            if sim >= 0.42:
                resonance_anchors.append(f"{c['title']} ({c.get('domain', '')}, sim={sim:.2f})")

    # Graph Frontier: find isolated explored concepts (lowest average similarity to peers) ripe for new bridges
    frontier_nodes: List[str] = []
    if len(mastered_real) >= 4:
        isolation_scores = []
        sample = mastered_real[:30]
        for i, ci in enumerate(sample):
            vi = ci["embedding"]
            sims = [
                cosine_similarity(vi, cj["embedding"])
                for j, cj in enumerate(sample)
                if i != j and len(cj["embedding"]) == len(vi)
            ]
            avg_sim = sum(sims) / len(sims) if sims else 0.0
            isolation_scores.append((avg_sim, ci))
        isolation_scores.sort(key=lambda x: x[0])
        for avg_s, c in isolation_scores[:3]:
            frontier_nodes.append(f"{c['title']} ({c.get('domain', '')})")

    # Build readable Vector Profile Digest for the Reasoning LLM
    digest_lines: List[str] = []
    if lang == "pl":
        digest_lines.append(
            f"ANALIZA WEKTOROWA GRAFU (bge-m3, {len(mastered_real)} osadzonych tematów, {len(spark_vectors)} iskier, {len(disliked_vectors)} sygnałów odrzucenia):"
        )
        if resonance_anchors:
            digest_lines.append(
                "- Dawne tematy silnie rezonujące z obecnym wektorem gustu (długa pamięć semantyczna): "
                + "; ".join(resonance_anchors)
            )
        if frontier_nodes:
            digest_lines.append(
                "- Samotne wyspy w grafie (węzły z najmniejszą liczbą powiązań - świetne punkty do rozbudowy): "
                + "; ".join(frontier_nodes)
            )
    else:
        digest_lines.append(
            f"VECTOR GRAPH ANALYSIS (bge-m3, {len(mastered_real)} embedded concepts, {len(spark_vectors)} sparks, {len(disliked_vectors)} negative signals):"
        )
        if resonance_anchors:
            digest_lines.append(
                "- Older concepts strongly resonating with current taste vector (long-term semantic memory): "
                + "; ".join(resonance_anchors)
            )
        if frontier_nodes:
            digest_lines.append(
                "- Isolated frontier islands in the graph (lowest neighbor density - prime for expansion): "
                + "; ".join(frontier_nodes)
            )

    return {
        "positive_centroid": positive_centroid,
        "negative_centroid": negative_centroid,
        "latest_anchor_vec": latest_anchor_vec,
        "known_vectors": known_vectors,
        "disliked_vectors": disliked_vectors,
        "spark_vectors": spark_vectors,
        "vector_digest_text": "\n".join(digest_lines),
        "real_count": len(mastered_real),
    }


def _role_vector_score(
    role: str,
    vec: List[float],
    vec_profile: Dict[str, Any],
) -> Tuple[float, Dict[str, float]]:
    """Compute transparent mathematical taste score for a candidate vector in a given feed role."""
    pos_c = vec_profile.get("positive_centroid")
    neg_c = vec_profile.get("negative_centroid")
    latest_v = vec_profile.get("latest_anchor_vec")
    known_vs = vec_profile.get("known_vectors") or []
    disliked_vs = vec_profile.get("disliked_vectors") or []
    spark_vs = vec_profile.get("spark_vectors") or []

    if not is_real_embedding(vec):
        return 0.0, {"pos": 0.0, "latest": 0.0, "dup": 0.0, "neg": 0.0, "spark": 0.0}

    pos_sim = cosine_similarity(vec, pos_c) if (pos_c and len(pos_c) == len(vec)) else 0.5
    latest_sim = cosine_similarity(vec, latest_v) if (latest_v and len(latest_v) == len(vec)) else pos_sim
    neg_c_sim = cosine_similarity(vec, neg_c) if (neg_c and len(neg_c) == len(vec)) else 0.0
    max_known = _max_sim(vec, known_vs)
    max_disliked = _max_sim(vec, disliked_vs)
    max_spark = _max_sim(vec, spark_vs)

    # 1. Hard semantic deduplication against already read / proposed concepts
    dup_penalty = 0.0
    if max_known >= 0.82:
        dup_penalty = -1.8
    elif max_known >= 0.74:
        dup_penalty = -0.55

    # 2. Dislike repulsion (both nearest disliked item and negative taste centroid)
    dislike_penalty = -(0.85 * max_disliked + 0.45 * max(0.0, neg_c_sim))

    # 3. Role-specific Goldilocks objective
    if role == "adjacent":
        # Close enough to interlock (~0.64), far enough to surprise, boosted by inbox Sparks
        role_score = (1.0 - abs(pos_sim - 0.64) * 2.1) + 0.35 * max_spark
    elif role == "deep_dive":
        # Tight lock onto latest explored concept / recent user questions (~0.68)
        role_score = (1.0 - abs(latest_sim - 0.68) * 2.2) + 0.20 * pos_sim
    elif role == "cross_domain":
        # Genuine structural distance (~0.36) so it leaps outside the usual cluster
        role_score = 1.0 - abs(pos_sim - 0.36) * 2.0
    else:  # mental_fog
        # Fresh, intriguing sweet-spot distance (~0.48) with novelty bonus
        role_score = (1.0 - abs(pos_sim - 0.48) * 1.8) - 0.35 * max_known

    total = role_score + dup_penalty + dislike_penalty
    return total, {
        "pos": round(pos_sim, 3),
        "latest": round(latest_sim, 3),
        "dup": round(max_known, 3),
        "neg": round(max_disliked, 3),
        "spark": round(max_spark, 3),
    }


def select_best_batch_mmr(
    candidates: List[Dict[str, Any]],
    candidate_vectors: List[List[float]],
    vec_profile: Dict[str, Any],
) -> Dict[str, Tuple[Dict[str, Any], List[float], Dict[str, float]]]:
    """
    Pick the optimal 4-card feed (1 per role) from N embedded LLM candidates using
    role-specific vector scoring + Maximal Marginal Relevance (MMR) intra-batch diversity.
    """
    enriched = []
    seen_titles = set()
    for cand, vec in zip(candidates, candidate_vectors):
        title = sanitize_dashes((cand.get("topic") or "").strip())
        if not title:
            continue
        t_key = title.lower()
        if t_key in seen_titles:
            continue
        seen_titles.add(t_key)
        role = (cand.get("role") or cand.get("vector") or "adjacent").strip().lower()
        if role not in FEED_ROLES:
            role = "adjacent"
        enriched.append({
            "topic": title,
            "domain": sanitize_dashes((cand.get("domain") or "General").strip()),
            "intuitive_model": sanitize_dashes((cand.get("intuitive_model") or "").strip()),
            "short_reason": sanitize_dashes((cand.get("short_reason") or "").strip()),
            "role": role,
            "vector": vec,
        })

    selected: Dict[str, Tuple[Dict[str, Any], List[float], Dict[str, float]]] = {}
    used_indices = set()
    picked_vectors: List[List[float]] = []

    for target_role in FEED_ROLES:
        # Prefer candidates tagged for this role, fall back to full remaining pool
        role_indices = [i for i, c in enumerate(enriched) if i not in used_indices and c["role"] == target_role]
        pool_indices = role_indices if role_indices else [i for i in range(len(enriched)) if i not in used_indices]
        if not pool_indices:
            continue

        best_idx = None
        best_score = -1e9
        best_metrics: Dict[str, float] = {}

        for idx in pool_indices:
            c = enriched[idx]
            vec = c["vector"]
            base_score, metrics = _role_vector_score(target_role, vec, vec_profile)

            # MMR Diversity penalty against already-selected cards in today's batch
            batch_overlap = _max_sim(vec, picked_vectors)
            mmr_penalty = -0.85 * batch_overlap if batch_overlap > 0.55 else -0.25 * batch_overlap
            final_score = base_score + mmr_penalty
            metrics["batch_sim"] = round(batch_overlap, 3)
            metrics["score"] = round(final_score, 3)

            if final_score > best_score:
                best_score = final_score
                best_idx = idx
                best_metrics = metrics

        if best_idx is not None:
            winner = enriched[best_idx]
            used_indices.add(best_idx)
            if is_real_embedding(winner["vector"]):
                picked_vectors.append(winner["vector"])
            selected[target_role] = (winner, winner["vector"], best_metrics)
            logger.info(
                f"[VectorRank] {target_role}: '{winner['topic']}' "
                f"score={best_metrics.get('score')} pos={best_metrics.get('pos')} "
                f"dup={best_metrics.get('dup')} neg={best_metrics.get('neg')} batch={best_metrics.get('batch_sim')}"
            )

    return selected


def sync_semantic_bridges_for_concept(
    concept_id: int,
    vec: List[float],
    min_sim: float = 0.52,
    max_bridges: int = 2,
) -> int:
    """
    Automatically wire semantic edges in concept_bridges using real bge-m3 cosine similarity
    so the Knowledge Constellation grows organically without manual tagging.
    """
    if not concept_id or not is_real_embedding(vec):
        return 0

    mastered = get_mastered_concepts_with_embeddings(limit=200)
    scored: List[Tuple[float, Dict[str, Any]]] = []
    for m in mastered:
        mid = m.get("id")
        if not mid or mid == concept_id:
            continue
        mv = m.get("embedding")
        if not is_real_embedding(mv) or len(mv) != len(vec):
            continue
        sim = cosine_similarity(vec, mv)
        if sim >= min_sim:
            scored.append((sim, m))

    scored.sort(key=lambda x: x[0], reverse=True)
    created = 0
    for sim, peer in scored[:max_bridges]:
        if not bridge_exists(concept_id, peer["id"]):
            create_bridge(
                source_id=concept_id,
                target_id=peer["id"],
                bridge_type="semantic",
                logical_reason=f"bge-m3 semantic similarity ({sim:.2f})",
            )
            created += 1
    if created:
        logger.info(f"[AutoBridge] Wired {created} bge-m3 semantic bridge(s) for concept_id={concept_id}")
    return created
