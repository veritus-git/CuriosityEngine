"""
CuriosityEngine - Prompt Templates & Loader.
All text, templates, and system prompts are loaded dynamically from i18n/{lang}/prompts.json.
Zero hardcoded language strings in Python code.
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger("curiosity.prompts")
I18N_DIR = Path(__file__).parent.parent / "frontend" / "i18n"

_prompts_cache: Dict[str, dict] = {}


def load_prompts(language: str = "en") -> dict:
    """Load prompts.json for the given language with fallback to 'en'."""
    lang = language or "en"
    if lang in _prompts_cache:
        return _prompts_cache[lang]

    prompts_file = I18N_DIR / lang / "prompts.json"
    if not prompts_file.exists():
        logger.warning(f"Prompts file not found for '{lang}', falling back to 'en'")
        prompts_file = I18N_DIR / "en" / "prompts.json"
        lang = "en"

    try:
        data = json.loads(prompts_file.read_text(encoding="utf-8"))
        _prompts_cache[lang] = data
        return data
    except (json.JSONDecodeError, OSError) as e:
        logger.error(f"Failed to load prompts for '{lang}': {e}")
        return {}


def _get(data: dict, *keys, default="") -> Any:
    val = data
    for k in keys:
        if isinstance(val, dict):
            val = val.get(k, default)
        else:
            return default
    return val if val is not None else default


def _get_grounding_instruction(level: str, language: str = "en") -> str:
    level = level or "builder"
    if language == "pl":
        if level == "ground_zero":
            return (
                "STYL JĘZYKA (Jasno od zera, bez spłycania): Nie zakładaj wcześniejszej wiedzy specjalistycznej - każde trudniejsze pojęcie "
                "wytłumacz prosto w locie i zaczynaj od namacalnego obrazu w głowie. NIE traktuj jednak tego jako zakazu wchodzenia w głąb: "
                "gdy temat jest konkretny albo użytkownik pyta o mechanizm pod maską, pokaż jak to naprawdę działa krok po kroku na małych, "
                "konkretnych przykładach liczbowych i wizualizacjach zamiast zatrzymywać się na samej powierzchni."
            )
        elif level == "deep":
            return (
                "STYL JĘZYKA (Zaawansowany / Akademicki): Pisz na solidnym poziomie uniwersyteckim / inżynierskim - ścisłe mechanizmy, "
                "formalna precyzja, konkretne zależności, ograniczenia i niuanse, bez spłycania."
            )
        else:
            return (
                "STYL JĘZYKA (Średni / Inżynierski): Naturalny balans między mocną, konkretną intuicją a realnym mechanizmem pod maską. "
                "Konkretnie, merytorycznie i po ludzku - jak świetna rozmowa z bystrym znajomym, który naprawdę rozumie temat."
            )
    else:
        if level == "ground_zero":
            return (
                "EXPLANATION STYLE (Clear from scratch, never shallow): Assume zero prerequisites - translate technical terms on the fly "
                "and anchor ideas in vivid mental pictures. Never treat this as a ban on real depth: when exploring a specific mechanism or "
                "answering how something actually works under the hood, walk through the genuine mechanics step by step with concrete small examples and visuals."
            )
        elif level == "deep":
            return (
                "EXPLANATION STYLE (Advanced / University): Write with genuine university/engineering rigor - precise mechanisms, "
                "first-principles logic, formal nuances, and tradeoffs without watering anything down."
            )
        else:
            return (
                "EXPLANATION STYLE (Intermediate / Builder): A natural balance between crisp intuition and how things actually work under the hood. "
                "Substantive, clear, and conversational."
            )


def _get_adaptive_depth_instruction(concept: Dict[str, Any], is_chat: bool, language: str = "en") -> str:
    """
    Dynamically adapt explanation depth to WHERE the user is in the curiosity journey:
    - Broad entry / paradox / cross-domain -> Intuition + analogy + clean visual ('aha!' first).
    - Branched sub-concept / deep-dive / specific query -> 50/50 3Blue1Brown clarity + real mechanism under the hood.
    - Follow-up chat -> Match question specificity: full concrete mechanics & worked examples when asked 'how it works'.
    """
    source_mode = (concept.get("source_mode") or "").lower()
    title_lower = (concept.get("title") or "").lower()

    if is_chat:
        if language == "pl":
            return (
                "ADAPTACYJNA GŁĘBIA ROZMOWY: Zawsze tłumacz jasno, naturalnie i po ludzku, ale dopasuj konkretność dokładnie do pytania:\n"
                "- Jeśli użytkownik pyta o zasadę działania konkretnego mechanizmu/elementu (np. macierze, AI, algorytm, jak to policzyć): "
                "NIE ślizgaj się po samej metaforze - wejdź w realny mechanizm pod maską z konkretnymi danymi, małym rozpisaniem krok po kroku (np. małe liczby, konkretny przykład) i schematem SVG.\n"
                "- Jeśli użytkownik prosi prościej albo pyta o intuicję/paradoks: postaw na krystalicznie jasną analogię i obrazek."
            )
        return (
            "ADAPTIVE CHAT DEPTH: Always stay clear, natural, and human, while matching the exact specificity of the question:\n"
            "- When the user asks how a specific mechanism works under the hood (e.g. matrices, AI, algorithms, calculations): "
            "do NOT stop at surface metaphors - explain the real mechanics step by step with concrete worked examples (small numbers/steps) and an SVG visual.\n"
            "- When the user asks for a simpler take or broader intuition: lean into vivid analogy and visual clarity."
        )

    is_paradox_or_broad = (
        source_mode in ("mental_fog", "paradox", "incursion", "cross_domain", "starter_select")
        or "paradoks" in title_lower
        or "paradox" in title_lower
    )

    if is_paradox_or_broad:
        if language == "pl":
            return (
                "TRYB WEJŚCIA (Temat ogólny / Paradoks / Ciekawostka wysokich lotów): "
                "Priorytet to lekkość, błyskotliwa intuicja, świetna analogia i klarowna wizualizacja SVG, dzięki którym czytelnik "
                "natychmiast łapie sedno i pamięta ideę na tyle dobrze, że sam opowie ją znajomym. Bez zbędnej ściany wzorów na starcie."
            )
        return (
            "ENTRY MODE (Broad Idea / Paradox): Prioritize effortless intuition, a vivid analogy, and a clean SVG visual so the core idea "
            "clicks immediately and sticks memorably without an unnecessary wall of equations."
        )

    # Branched sub-concept, deep_dive, adjacent, or direct user_thought / spark -> 50/50 3Blue1Brown mode
    if language == "pl":
        return (
            "TRYB ROZWINIĘCIA (50/50 - Styl 3Blue1Brown: Jasno + Konkret Pod Maską): "
            "To konkretna odnoga, głęboki mechanizm albo własne pytanie użytkownika. "
            "Połącz krystalicznie jasny, naturalny język i dobrą intuicję (50%) z PRAWDZIWYM mechanizmem pod maską (50%) - "
            "nie zatrzymuj się na samej powierzchni! Pokaż konkretnie jak to działa na małym, czytelnym przykładzie (np. małe liczby, konkretne kroki, "
            "jak w praktyce działa dana struktura) oraz zobrazuj to czystym schematem SVG."
        )
    return (
        "DEEP-BRANCH MODE (50/50 - 3Blue1Brown Style: Crystal Clarity + Real Mechanics): "
        "This is a specific sub-concept, deep dive, or direct user query. Combine natural, crystal-clear intuition (50%) with the REAL mechanism "
        "under the hood (50%) - never stay purely on the surface! Walk through a small concrete worked example (small numbers/steps) plus a clean SVG diagram."
    )


def _get_form_of_address_instruction(form: Optional[str], language: str = "en") -> str:
    form = (form or "neutral").strip()
    if language == "pl":
        if form == "male":
            return "FORMA ZWROTU DO UŻYTKOWNIKA: Zwracaj się per 'ty' w formie męskiej."
        elif form == "female":
            return "FORMA ZWROTU DO UŻYTKOWNIKA: Zwracaj się per 'ty' w formie żeńskiej."
        elif form == "ty":
            return "FORMA ZWROTU DO UŻYTKOWNIKA: Zwracaj się bezpośrednio i swobodnie per 'ty'."
        elif form == "neutral":
            return "FORMA ZWROTU DO UŻYTKOWNIKA: Używaj naturalnych, neutralnych form bez nacechowania płciowego."
        else:
            return f"FORMA ZWROTU DO UŻYTKOWNIKA: Preferowane zwroty: {form}"
    return ""


def _get_knowledge_depth_instruction(mastered_count: int, language: str = "en") -> str:
    """Generate dynamic instruction to keep topics intellectually sharp from day one while growing deeper over time."""
    if language == "pl":
        if mastered_count <= 3:
            return (
                f"FAZA EKSPLORACJI (Mocny start - {mastered_count} poznanych tematów): "
                "Użytkownik dopiero buduje swój graf, więc pierwsze tematy MUSZĄ zrobić efekt 'wow' i mieć realną głębię intelektualną "
                "(poziom najlepszych odcinków Veritasium, 3Blue1Brown, Quanta Magazine, Computerphile). "
                "BEZWZGLĘDNIE UNIKAJ banalnych ciekawostek z podstawówki (typu: czemu palce marszczą się w wodzie, czemu ziewanie jest zaraźliwe, "
                "czemu bańki są okrągłe, czemu gwiazdy mrugają, czemu nie połaskoczesz siebie, czemu jedzenie w samolocie smakuje gorzej). "
                "Zamiast tego proponuj nieoczywiste, głębokie mechanizmy, paradoksy, ukryte zasady działania technologii, matematyki, fizyki, biologii lub umysłu, "
                "które naprawdę zmieniają sposób patrzenia na świat. ZAWSZE generuj świeże i oryginalne zagadnienia."
            )
        elif mastered_count <= 9:
            return (
                f"FAZA EKSPLORACJI (Rozgałęzianie i Systemy - {mastered_count} poznanych tematów): "
                "Użytkownik ma już kilka kotwic w grafie. Proponuj nieoczywiste mechanizmy pod maską, zaskakujące kompromisy projektowe, "
                "paradoksy statystyczne/fizyczne i śmiałe połączenia między dziedzinami. Zero banałów."
            )
        else:
            return (
                f"FAZA EKSPLORACJI (Głęboka Eksploracja i Niuanse - {mastered_count} poznanych tematów): "
                "Użytkownik ma bogatą bazę wiedzy. Wchodź w głębokie mechanizmy pod maską, nieoczywiste teorie, subtelne pułapki i zaawansowane powiązania."
            )
    else:
        if mastered_count <= 3:
            return (
                f"EXPLORATION STAGE (High-Impact Start - {mastered_count} explored concepts): "
                "The user is just building their graph, so early topics MUST deliver genuine intellectual 'wow' "
                "(think Veritasium deep dives, 3Blue1Brown, Quanta Magazine, Computerphile). "
                "STRICTLY BAN clichéd elementary-school trivia (wrinkled fingers in water, contagious yawning, round soap bubbles, twinkling stars, tickling yourself, airplane food). "
                "Instead, propose non-obvious mechanisms, deep paradoxes, and hidden principles of tech, math, physics, biology, economics, or cognition "
                "that genuinely shift how the user sees the world. Always synthesize fresh concepts."
            )
        elif mastered_count <= 9:
            return (
                f"EXPLORATION STAGE (Branching & Systems - {mastered_count} explored concepts): "
                "The user has several anchors in their graph. Suggest non-obvious under-the-hood mechanisms, surprising tradeoffs, "
                "paradoxes, and sharp cross-domain connections. Zero clichés."
            )
        else:
            return (
                f"EXPLORATION STAGE (Deep Specialization & Nuance - {mastered_count} explored concepts): "
                "The user has an extensive knowledge graph. Dive into deep under-the-hood mechanisms, edge cases, and subtle unifying principles."
            )


def build_generation_prompts(
    vector: str,
    recent_concepts: List[Dict[str, Any]],
    all_titles: List[str],
    profile: Dict[str, Any],
    extra_context: Optional[str] = None,
    mastered_count: int = 0,
    previously_proposed: Optional[List[Dict[str, Any]]] = None,
    recent_user_questions: Optional[List[Dict[str, Any]]] = None,
    skipped_concepts: Optional[List[Dict[str, Any]]] = None,
    liked_concepts: Optional[List[Dict[str, Any]]] = None,
) -> tuple[str, str]:
    """
    Build system and user prompts for topic generation based on the chosen vector.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    # 1. Build Context
    labels = _get(prompts, "context_labels", default={})
    ctx_parts = []

    # Knowledge Depth Guidance
    ctx_parts.append(_get_knowledge_depth_instruction(mastered_count, lang))

    if recent_concepts:
        lines = []
        for c in recent_concepts[:8]:
            line = f"- {c['title']} ({c.get('domain', 'general')})"
            detail = (c.get("essence") or c.get("summary") or "")[:180]
            if detail:
                line += f": {detail}"
            lines.append(line)
        recent_label = _get(labels, "recent_history", default="Recent knowledge nodes:")
        ctx_parts.append(f"{recent_label}\n" + "\n".join(lines))

    if recent_user_questions:
        q_lines = [
            f"- [{q.get('concept_title', '')}] {q.get('content', '')[:160]}"
            for q in recent_user_questions[:8]
            if q.get("content")
        ]
        if q_lines:
            q_label = (
                "Ostatnie własne pytania użytkownika (NAJWAŻNIEJSZY sygnał realnego poziomu i zainteresowań - dopasuj poziom i ambicję tematów do tego stylu!):"
                if lang == "pl" else
                "Recent questions asked by the user (STRONGEST signal of real intellectual depth and taste - calibrate topic ambition to match!):"
            )
            ctx_parts.append(f"{q_label}\n" + "\n".join(q_lines))

    if liked_concepts:
        lk_lines = [f"- {c['title']} ({c.get('domain', '')})" for c in liked_concepts[:8] if c.get("title")]
        if lk_lines:
            lk_label = (
                "Tematy, które użytkownik POLUBIŁ lub ZAPISAŁ (dawaj więcej w tym klimacie i na tym poziomie!):"
                if lang == "pl" else
                "Topics the user explicitly LIKED or BOOKMARKED (give more with this vibe and depth!):"
            )
            ctx_parts.append(f"{lk_label}\n" + "\n".join(lk_lines))

    if skipped_concepts:
        sk_lines = [f"- {s['title']} ({s.get('domain', '')})" for s in skipped_concepts[:10] if s.get("title")]
        if sk_lines:
            sk_label = (
                "Tematy pominięte lub porzucone (NIE zainteresowały użytkownika - unikaj podobnego stylu i banalności):"
                if lang == "pl" else
                "Skipped or abandoned topics (did NOT engage the user - steer away from this style/level):"
            )
            ctx_parts.append(f"{sk_label}\n" + "\n".join(sk_lines))

    if previously_proposed:
        prop_lines = [
            f"- {p['title']} ({p.get('domain', 'general')})"
            for p in previously_proposed[:10]
            if p.get("title")
        ]
        if prop_lines:
            p_label = "Tematy proponowane w przeszłości (widziane przez użytkownika):" if lang == "pl" else "Previously proposed topics shown to the user:"
            ctx_parts.append(f"{p_label}\n" + "\n".join(prop_lines) + "\n" + (
                "ZASADA PROPOZYCJI: Powyższe tematy były już wcześniej proponowane. NIE powtarzaj ich ani bardzo podobnych wariantów."
                if lang == "pl" else
                "PROPOSAL PRINCIPLE: The above topics were already offered. Do NOT repeat them or close variants."
            ))

    if all_titles:
        all_label = _get(labels, "all_topics", default="All explored titles:")
        ctx_parts.append(f"{all_label} {', '.join(all_titles[:50])}")

    if profile:
        pref_lines = []
        if profile.get("grounding_level"):
            g_label = _get(labels, "grounding_level", default="Grounding level:")
            pref_lines.append(f"{g_label} {profile['grounding_level']}")
            pref_lines.append(_get_grounding_instruction(level, lang))
        if profile.get("active_domains"):
            d_label = _get(labels, "preferred_areas", default="Active domains:")
            pref_lines.append(f"{d_label} {', '.join(profile['active_domains'])}")
        address_inst = _get_form_of_address_instruction(form_of_address, lang)
        if address_inst:
            pref_lines.append(address_inst)
        if profile.get("custom_instructions"):
            c_label = _get(labels, "custom_notes", default="User notes:")
            pref_lines.append(f"{c_label} {profile['custom_instructions']}")
        if pref_lines:
            header = _get(labels, "user_preferences", default="Cognitive profile:")
            ctx_parts.append(f"{header}\n" + "\n".join(pref_lines))

    full_context = "\n\n".join(ctx_parts).strip()

    # 2. System Prompt
    system_prompt = _get(prompts, "topic_generation", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    # 3. User Message Template
    tg = _get(prompts, "topic_generation", default={})
    user_template = _get(tg, vector, default="") or _get(tg, "default", default="")
    
    user_msg = user_template.replace("{context}", full_context)
    if extra_context:
        user_msg = user_msg.replace("{user_request}", extra_context)
        user_msg = user_msg.replace("{spark_text}", extra_context)

    return system_prompt, user_msg


def build_candidate_reasoning_prompts(
    recent_concepts: List[Dict[str, Any]],
    all_titles: List[str],
    profile: Optional[Dict[str, Any]] = None,
    language: Optional[str] = None,
    inbox_sparks: Optional[List[Dict[str, Any]]] = None,
    mastered_count: int = 0,
    previously_proposed: Optional[List[Dict[str, Any]]] = None,
    recent_user_questions: Optional[List[Dict[str, Any]]] = None,
    skipped_concepts: Optional[List[Dict[str, Any]]] = None,
    liked_concepts: Optional[List[Dict[str, Any]]] = None,
    vector_digest_text: str = "",
) -> tuple[str, str]:
    """
    Build prompts for the multi-candidate Reasoning Strategist (generates explicit reasoning +
    8 diverse candidates across the 4 roles for downstream bge-m3 vector scoring & MMR selection).
    """
    lang = language or (profile.get("language", "pl") if profile else "pl")
    prompts = load_prompts(lang)
    _, base_user_ctx_wrapper = build_batch_generation_prompts(
        recent_concepts=recent_concepts,
        all_titles=all_titles,
        profile=profile,
        language=lang,
        inbox_sparks=inbox_sparks,
        mastered_count=mastered_count,
        previously_proposed=previously_proposed,
        recent_user_questions=recent_user_questions,
        skipped_concepts=skipped_concepts,
        liked_concepts=liked_concepts,
    )

    full_context = base_user_ctx_wrapper
    if vector_digest_text and vector_digest_text.strip():
        full_context = vector_digest_text.strip() + "\n\n" + full_context

    system_prompt = _get(prompts, "batch_candidates_reasoning", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    user_template = _get(prompts, "batch_candidates_reasoning", "user", default="{context}")
    user_msg = user_template.replace("{context}", full_context)
    return system_prompt, user_msg


def build_batch_generation_prompts(
    recent_concepts: List[Dict[str, Any]],
    all_titles: List[str],
    profile: Optional[Dict[str, Any]] = None,
    language: Optional[str] = None,
    inbox_sparks: Optional[List[Dict[str, Any]]] = None,
    mastered_count: int = 0,
    previously_proposed: Optional[List[Dict[str, Any]]] = None,
    recent_user_questions: Optional[List[Dict[str, Any]]] = None,
    skipped_concepts: Optional[List[Dict[str, Any]]] = None,
    liked_concepts: Optional[List[Dict[str, Any]]] = None,
) -> tuple[str, str]:
    """
    Build prompts to generate 4 distinct topic proposals simultaneously in a single AI request:
    'adjacent', 'deep_dive', 'cross_domain', and 'mental_fog'.
    """
    lang = language or (profile.get("language", "en") if profile else "en")
    prompts = load_prompts(lang)
    labels = _get(prompts, "context_labels", default={})

    # 1. Context construction
    ctx_parts = []

    # Progressive Knowledge Depth Guidance
    ctx_parts.append(_get_knowledge_depth_instruction(mastered_count, lang))

    if recent_concepts:
        history_lines = [
            f"- {c['title']} ({c.get('domain', 'general')}): {(c.get('essence') or c.get('summary') or '')[:180]}"
            for c in recent_concepts[:8]
        ]
        h_label = _get(labels, "recent_history", default="Recently explored/mastered concepts:")
        ctx_parts.append(f"{h_label}\n" + "\n".join(history_lines))

    if recent_user_questions:
        q_lines = [
            f"- [{q.get('concept_title', '')}] {q.get('content', '')[:160]}"
            for q in recent_user_questions[:8]
            if q.get("content")
        ]
        if q_lines:
            q_label = (
                "Ostatnie własne pytania użytkownika w rozmowach (KLUCZOWY sygnał jego realnej ciekawości i poziomu - kieruj się tym tonem i ambicją!):"
                if lang == "pl" else
                "Recent questions the user actually asked in threads (KEY signal of their real curiosity and intellectual level - calibrate to this!):"
            )
            ctx_parts.append(f"{q_label}\n" + "\n".join(q_lines))

    if liked_concepts:
        lk_lines = [f"- {c['title']} ({c.get('domain', '')})" for c in liked_concepts[:8] if c.get("title")]
        if lk_lines:
            lk_label = (
                "Tematy, które użytkownik POLUBIŁ lub ZAPISAŁ (złoty kompas gustu - celuj w ten klimat!):"
                if lang == "pl" else
                "Topics the user explicitly LIKED or BOOKMARKED (gold standard for their taste!):"
            )
            ctx_parts.append(f"{lk_label}\n" + "\n".join(lk_lines))

    if skipped_concepts:
        sk_lines = [f"- {s['title']} ({s.get('domain', '')})" for s in skipped_concepts[:10] if s.get("title")]
        if sk_lines:
            sk_label = (
                "Tematy pominięte lub porzucone (NIE zainteresowały użytkownika - zmień kierunek i podnieś poziom intrygi):"
                if lang == "pl" else
                "Skipped or abandoned topics (did NOT click with the user - shift direction and raise intellectual intrigue):"
            )
            ctx_parts.append(f"{sk_label}\n" + "\n".join(sk_lines))

    if previously_proposed:
        prop_lines = [
            f"- {p['title']} ({p.get('domain', 'general')})"
            for p in previously_proposed[:12]
            if p.get("title")
        ]
        if prop_lines:
            p_label = "Tematy proponowane w przeszłości (widziane przez użytkownika):" if lang == "pl" else "Previously proposed topics shown to the user:"
            ctx_parts.append(f"{p_label}\n" + "\n".join(prop_lines) + "\n" + (
                "ZASADA PROPOZYCJI: Powyższe tematy były już wcześniej proponowane. NIE powtarzaj ich ani bardzo podobnych wariantów."
                if lang == "pl" else
                "PROPOSAL PRINCIPLE: The above topics were already offered. Do NOT repeat them or close variants."
            ))

    if inbox_sparks:
        spark_lines = [f"- {s.get('raw_text', '')}" for s in inbox_sparks[:4] if s.get('raw_text')]
        if spark_lines:
            s_label = "Zapisane przelotne dygresje w skrzynce (Sparks):" if lang == "pl" else "Inbox sparks & transient thoughts:"
            ctx_parts.append(f"{s_label}\n" + "\n".join(spark_lines))

    if all_titles:
        t_label = _get(labels, "all_topics", default="All previously touched topics:")
        ctx_parts.append(f"{t_label} {', '.join(all_titles[-35:])}")

    if profile:
        pref_lines = []
        level = profile.get("grounding_level", "builder")
        form_of_address = profile.get("form_of_address", "neutral")
        l_label = _get(labels, "grounding_level", default="Grounding level:")
        pref_lines.append(f"{l_label} {level}")
        pref_lines.append(_get_grounding_instruction(level, lang))
        if profile.get("active_domains"):
            d_label = _get(labels, "preferred_areas", default="Active domains:")
            pref_lines.append(f"{d_label} {', '.join(profile['active_domains'])}")
        address_inst = _get_form_of_address_instruction(form_of_address, lang)
        if address_inst:
            pref_lines.append(address_inst)
        if profile.get("custom_instructions"):
            c_label = _get(labels, "custom_notes", default="User notes:")
            pref_lines.append(f"{c_label} {profile['custom_instructions']}")
        if pref_lines:
            header = _get(labels, "user_preferences", default="Cognitive profile:")
            ctx_parts.append(f"{header}\n" + "\n".join(pref_lines))

    full_context = "\n\n".join(ctx_parts).strip()

    # 2. System Prompt
    system_prompt = _get(prompts, "batch_topic_generation", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    # 3. User Message Template
    user_template = _get(prompts, "batch_topic_generation", "user", default="")
    user_msg = user_template.replace("{context}", full_context)

    return system_prompt, user_msg


def build_dynamic_prompt_synthesis_prompts(
    concept_title: str,
    domain: str = "General",
    known_concepts: Optional[List[str]] = None,
    profile: Optional[Dict[str, Any]] = None
) -> tuple[str, str]:
    """
    Build prompts to synthesize a custom, concise, 2-3 sentence prompt for external LLMs
    specifically instructing how to teach that topic without rigid boilerplate or self-explaining.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    prompts = load_prompts(lang)

    system_prompt = _get(prompts, "prompt_synthesis", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    user_template = _get(prompts, "prompt_synthesis", "user", default="")
    known_str = ", ".join(known_concepts[:4]) if known_concepts else ("Brak" if lang == "pl" else "None")

    user_msg = user_template.replace("{topic}", concept_title)
    user_msg = user_msg.replace("{domain}", domain)
    user_msg = user_msg.replace("{level}", level)
    user_msg = user_msg.replace("{known_concepts}", known_str)

    return system_prompt, user_msg


def build_active_session_synthesis_prompts(
    concept_title: str,
    domain: str = "General",
    summary: str = "",
    known_concepts: Optional[List[str]] = None,
    profile: Optional[Dict[str, Any]] = None
) -> tuple[str, str]:
    """
    Build prompts to synthesize both a captivating, rich introduction (story/analogy/problem genesis)
    and a natural prompt for external LLMs for the active learning session.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    prompts = load_prompts(lang)

    system_prompt = _get(prompts, "active_session_synthesis", "system", default="")
    if not system_prompt:
        system_prompt = _get(prompts, "prompt_synthesis", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    user_template = _get(prompts, "active_session_synthesis", "user", default="")
    if not user_template:
        user_template = _get(prompts, "prompt_synthesis", "user", default="")

    known_str = ", ".join(known_concepts[:4]) if known_concepts else ("Brak" if lang == "pl" else "None")

    user_msg = user_template.replace("{topic}", concept_title)
    user_msg = user_msg.replace("{domain}", domain)
    user_msg = user_msg.replace("{level}", level)
    user_msg = user_msg.replace("{summary}", summary or "")
    user_msg = user_msg.replace("{known_concepts}", known_str)

    return system_prompt, user_msg


def build_direct_topic_prompts(
    title: str,
    domain: str,
    summary: str,
    profile: Optional[Dict[str, Any]] = None
) -> tuple[str, str]:
    """
    Build prompts to generate intuitive analogy and mental model for an explicitly chosen topic.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    system_prompt = _get(prompts, "topic_generation", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    grounding = _get_grounding_instruction(level, lang)
    address_inst = _get_form_of_address_instruction(form_of_address, lang)

    if lang == "pl":
        user_msg = (
            f"Użytkownik wybrał konkretny temat: \"{title}\" (Dziedzina: {domain}).\n"
            f"Krótki opis/pytanie wyjściowe: \"{summary}\"\n\n"
            f"{grounding}\n"
            f"{address_inst}\n\n"
            f"Sformatuj odpowiedź JSON DOKŁADNIE dla tego wybranego pojęcia \"{title}\" "
            f"tworząc zwięzły most logiczny (short_reason) i namacalny model mentalny / analogię (intuitive_model)."
        )
    else:
        user_msg = (
            f"User explicitly selected topic: \"{title}\" (Domain: {domain}).\n"
            f"Initial spark / description: \"{summary}\"\n\n"
            f"{grounding}\n\n"
            f"Format the JSON response specifically for this exact topic \"{title}\" "
            f"providing a concise bridge reason (short_reason) and a tangible intuitive_model / analogy."
        )

    return system_prompt, user_msg


def build_multiconcept_parse_prompts(
    raw_text: str,
    main_topic: str,
    language: str = "en"
) -> tuple[str, str]:
    """
    Prompt to parse multiple co-explored concepts from user's freeform session reflections.
    """
    prompts = load_prompts(language)
    system_prompt = _get(prompts, "concept_parsing", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    user_template = _get(prompts, "concept_parsing", "user", default="")
    user_msg = user_template.replace("{raw_text}", raw_text).replace("{main_topic}", main_topic)

    return system_prompt, user_msg


def build_external_learning_prompt(
    concept_title: str,
    domain: str = "general",
    intuitive_model: Optional[str] = None,
    known_concepts: Optional[List[str]] = None,
    profile: Optional[Dict[str, Any]] = None
) -> str:
    """
    Build a dynamic, single-paragraph copyable prompt for external LLMs (ChatGPT/Claude/Gemini)
    tailored to user's grounding level and intuition approach without rigid numbered boilerplate.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    prompts = load_prompts(lang)

    learning_prompts = prompts.get("learning_prompts", {})
    template = learning_prompts.get(level) or learning_prompts.get("builder") or (
        "Wytłumacz mi pojęcie \"{topic}\" ({domain}) w podejściu Top-Down i intuicyjnym.{known_context}"
        if lang == "pl" else
        "Explain \"{topic}\" ({domain}) using a Top-Down intuitive approach.{known_context}"
    )

    known_context = ""
    if known_concepts:
        prefix = learning_prompts.get("known_context_prefix", " (Nawiąż do: {known_concepts})")
        known_str = ", ".join(known_concepts[:4])
        known_context = prefix.replace("{known_concepts}", known_str)

    prompt = template.replace("{topic}", concept_title)
    prompt = prompt.replace("{domain}", domain)
    prompt = prompt.replace("{known_context}", known_context)
    return prompt.strip()


def build_cold_start_generation_prompts(
    interests: List[str],
    level: str,
    recent_thought: Optional[str] = None,
    rejected_topics: Optional[List[str]] = None,
    language: str = "en"
) -> tuple[str, str]:
    """
    Build prompts for dynamically generating 4 starter spark cards based on onboarding inputs.
    """
    prompts = load_prompts(language)
    system_prompt = _get(prompts, "cold_start_generation", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    user_template = _get(prompts, "cold_start_generation", "user", default="")
    interests_str = ", ".join(interests) if interests else "General STEM & Curiosity"
    thought_str = recent_thought if recent_thought else "None provided"

    rejected_context = ""
    if rejected_topics:
        if language == "pl":
            rejected_context = f"\nUŻYTKOWNIK ODRZUCIŁ TE PROPOZYCJE (nie sugeruj ich ani pokrewnych): {', '.join(rejected_topics)}."
        else:
            rejected_context = f"\nTHE USER REJECTED THESE TOPICS (do NOT suggest them or close synonyms): {', '.join(rejected_topics)}."

    user_msg = user_template.replace("{interests}", interests_str)
    user_msg = user_msg.replace("{level}", level or "builder")
    user_msg = user_msg.replace("{recent_thought}", thought_str)
    user_msg = user_msg.replace("{rejected_context}", rejected_context)

    return system_prompt, user_msg


def build_thought_to_concept_prompts(
    thought: str,
    profile: Optional[Dict[str, Any]] = None
) -> tuple[str, str]:
    """
    Build prompts to transform user's raw thought/query into a single, concrete, captivating concept topic.
    """
    lang = profile.get("language", "en") if profile else "en"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    system_prompt = _get(prompts, "topic_generation", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    system_prompt = system_prompt.replace("{language_instruction}", lang_instruction)

    grounding = _get_grounding_instruction(level, lang)
    address_inst = _get_form_of_address_instruction(form_of_address, lang)

    if lang == "pl":
        user_msg = (
            f"Użytkownik wpisał swoją własną myśl / pytanie / impuls ciekawości:\n"
            f"\"{thought}\"\n\n"
            f"{grounding}\n"
            f"{address_inst}\n\n"
            f"ZASADY TYTUŁOWANIA:\n"
            f"- Tytuł (topic) ma mieć 2 do 5 słów, być naturalny, prosty i konkretny (jak tytuł dobrego artykułu technologicznego, a NIE pracy akademickiej!).\n"
            f"- NEGATYWNE PRZYKŁADY (ZAKAZ ZBYTNIEGO FORMALIZMU I NADĘCIA):\n"
            f"  ❌ Myśl: 'chciałbym zgłębić temat macierzy w kontekście AI' -> BŁĄD: 'Transformacje liniowe macierzy wag w sieciach neuronowych'\n"
            f"  ❌ Myśl: 'jak działa kompresja wideo' -> BŁĄD: 'Algorytmy transformaty kosinusowej w kodekach MPEG'\n"
            f"  ❌ Myśl: 'dlaczego ludzie boją się straty' -> BŁĄD: 'Psychologiczne ujęcie asymetrii awersji do ryzyka w teorii perspektywy'\n"
            f"- POZYTYWNE PRZYKŁADY NATURALNEJ SYNTEZY:\n"
            f"  ✔️ Myśl: 'chciałbym zgłębić temat macierzy w kontekście AI' -> Tytuł: 'Macierze w modelach AI'\n"
            f"  ✔️ Myśl: 'jak działa kompresja wideo' -> Tytuł: 'Kompresja wideo i klatki kluczowe'\n"
            f"  ✔️ Myśl: 'dlaczego ludzie boją się straty' -> Tytuł: 'Teoria perspektywy i awersja do straty'\n"
            f"  ✔️ Myśl: 'jak silnik szachowy ocenia pozycję' -> Tytuł: 'Ocena pozycji w szachach'\n"
            f"  ✔️ Myśl: 'dlaczego niebo jest niebieskie' -> Tytuł: 'Rozpraszanie Rayleigha i błękit nieba'\n\n"
            f"Przekształć wpisaną myśl użytkownika w JEDNO konkretne pojęcie według powyższego standardu.\n"
            f"Odpowiedz WYŁĄCZNIE poprawnym JSON."
        )
    else:
        user_msg = (
            f"The user entered their own thought / question / curiosity spark:\n"
            f"\"{thought}\"\n\n"
            f"{grounding}\n"
            f"{address_inst}\n\n"
            f"TITLE NAMING RULES:\n"
            f"- Title (topic) must be 2 to 5 words, natural, crisp, and direct (like a great tech article title, NOT a dry PhD thesis!).\n"
            f"- NEGATIVE EXAMPLES (AVOID OVERLY FORMAL / BLOATED TITLES):\n"
            f"  ❌ Input: 'explore matrices in AI' -> BAD: 'Linear Transformations of Weight Matrices in Deep Neural Networks'\n"
            f"  ❌ Input: 'how video compression works' -> BAD: 'Discrete Cosine Transform Algorithms in MPEG Standards'\n"
            f"- POSITIVE EXAMPLES OF CRISP TITLES:\n"
            f"  ✔️ Input: 'explore matrices in AI' -> Title: 'Matrices in AI Models'\n"
            f"  ✔️ Input: 'how video compression works' -> Title: 'Video Compression & Keyframes'\n"
            f"  ✔️ Input: 'how chess engines evaluate moves' -> Title: 'Position Evaluation in Chess'\n\n"
            f"Transform the user's input thought into ONE concrete concept following this standard.\n"
            f"Respond ONLY with valid JSON."
        )

    return system_prompt, user_msg


def build_intro_stream_messages(
    concept: Dict[str, Any],
    related_concepts: Optional[List[Dict[str, Any]]] = None,
    profile: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    """Build messages for live streaming a short, punchy opening hook for an active concept."""
    lang = profile.get("language", "pl") if profile else "pl"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    sys_tpl = _get(prompts, "intro_stream", "system", default="")
    lang_inst = _get(prompts, "language_instruction", default="")
    sys_prompt = sys_tpl.replace("{language_instruction}", lang_inst)

    ctx_parts = [
        _get_adaptive_depth_instruction(concept, is_chat=False, language=lang),
        _get_grounding_instruction(level, lang),
    ]
    addr = _get_form_of_address_instruction(form_of_address, lang)
    if addr:
        ctx_parts.append(addr)
    if related_concepts:
        rel_str = ", ".join(r["title"] for r in related_concepts[:3])
        ctx_parts.append(
            f"Kontekst wiedzy czytelnika (możesz używać tych pojęć jak oczywistego tła, ale ABSOLUTNIE NIGDY nie pisz 'które już badałeś', 'jak już wiesz' ani nie wspominaj o historii rozmów): {rel_str}"
            if lang == "pl" else
            f"Reader's background familiarity (treat naturally as shared context, NEVER say 'which you already studied' or mention past sessions): {rel_str}"
        )

    user_tpl = _get(prompts, "intro_stream", "user", default="")
    user_msg = (
        user_tpl
        .replace("{topic}", concept.get("title", ""))
        .replace("{domain}", concept.get("domain", "General"))
        .replace("{summary}", concept.get("summary", ""))
        .replace("{context}", "\n".join(ctx_parts))
    )
    return [
        {"role": "system", "content": sys_prompt},
        {"role": "user", "content": user_msg},
    ]


def build_rabbit_hole_chat_messages(
    concept: Dict[str, Any],
    history_messages: List[Dict[str, Any]],
    user_message: str,
    mode: Optional[str] = None,
    related_concepts: Optional[List[Dict[str, Any]]] = None,
    profile: Optional[Dict[str, Any]] = None,
) -> List[Dict[str, str]]:
    """Build multi-turn chat messages for the built-in Rabbit-Hole exploration thread."""
    lang = profile.get("language", "pl") if profile else "pl"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    sys_template = _get(prompts, "rabbit_hole_chat", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    sys_prompt = sys_template.replace("{language_instruction}", lang_instruction)

    grounding = _get_grounding_instruction(level, lang)
    adaptive_depth = _get_adaptive_depth_instruction(concept, is_chat=True, language=lang)
    address_inst = _get_form_of_address_instruction(form_of_address, lang)

    ctx_blocks = [
        f"TOPIC: {concept.get('title', '')} ({concept.get('domain', 'General')})",
        f"INITIAL HOOK:\n{(concept.get('intuitive_model') or concept.get('summary') or '')[:1400]}",
        adaptive_depth,
        grounding,
    ]
    if address_inst:
        ctx_blocks.append(address_inst)

    if related_concepts:
        rel_lines = [
            f"- {r['title']} ({r.get('domain', '')}): {(r.get('essence') or r.get('summary') or '')[:140]}"
            for r in related_concepts[:3]
        ]
        rel_header = (
            "TŁO WIEDZY CZYTELNIKA (używaj naturalnie tylko jeśli pasuje - ZAKAZ wspominania, że czytelnik już to badał/znał):"
            if lang == "pl" else
            "READER'S BACKGROUND CONTEXT (use naturally only if relevant - NEVER mention that they studied/explored it before):"
        )
        ctx_blocks.append(rel_header + "\n" + "\n".join(rel_lines))

    full_system = sys_prompt + "\n\n" + "\n\n".join(ctx_blocks)

    messages: List[Dict[str, str]] = [{"role": "system", "content": full_system}]
    for m in history_messages[-14:]:
        role = m.get("role")
        content = (m.get("content") or "").strip()
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})

    final_user = (user_message or "").strip()
    if mode and mode != "free":
        mode_hint = _get(prompts, "rabbit_hole_chat", "mode_hints", mode, default="")
        if mode_hint:
            final_user = f"{mode_hint}\n\n{final_user}".strip() if final_user else mode_hint

    messages.append({"role": "user", "content": final_user})
    return messages


def build_session_essence_prompts(
    concept: Dict[str, Any],
    transcript: str,
    notes: Optional[str] = None,
    profile: Optional[Dict[str, Any]] = None,
) -> tuple[str, str]:
    lang = profile.get("language", "pl") if profile else "pl"
    prompts = load_prompts(lang)
    sys_prompt = _get(prompts, "session_essence", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    sys_prompt = sys_prompt.replace("{language_instruction}", lang_instruction)

    user_tpl = _get(prompts, "session_essence", "user", default="")
    user_msg = (
        user_tpl
        .replace("{topic}", concept.get("title", ""))
        .replace("{domain}", concept.get("domain", "General"))
        .replace("{intro}", (concept.get("intuitive_model") or concept.get("summary") or "")[:900])
        .replace("{transcript}", transcript[:3500])
        .replace("{notes}", notes or ("Brak" if lang == "pl" else "None"))
    )
    return sys_prompt, user_msg


def build_incursion_prompts(
    world_a: str,
    world_b: str,
    profile: Optional[Dict[str, Any]] = None,
) -> tuple[str, str]:
    lang = profile.get("language", "pl") if profile else "pl"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    sys_prompt = _get(prompts, "incursion", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    sys_prompt = sys_prompt.replace("{language_instruction}", lang_instruction)

    profile_ctx = "\n".join(filter(None, [
        _get_grounding_instruction(level, lang),
        _get_form_of_address_instruction(form_of_address, lang),
    ]))
    user_tpl = _get(prompts, "incursion", "user", default="")
    user_msg = (
        user_tpl
        .replace("{world_a}", world_a.strip())
        .replace("{world_b}", world_b.strip())
        .replace("{profile_context}", profile_ctx)
    )
    return sys_prompt, user_msg


def build_paradox_prompts(
    avoid_titles: List[str],
    profile: Optional[Dict[str, Any]] = None,
) -> tuple[str, str]:
    lang = profile.get("language", "pl") if profile else "pl"
    level = profile.get("grounding_level", "builder") if profile else "builder"
    form_of_address = profile.get("form_of_address", "neutral") if profile else "neutral"
    prompts = load_prompts(lang)

    sys_prompt = _get(prompts, "paradox", "system", default="")
    lang_instruction = _get(prompts, "language_instruction", default="")
    sys_prompt = sys_prompt.replace("{language_instruction}", lang_instruction)

    domains = ", ".join((profile or {}).get("active_domains") or []) or ("Nauka, Technologia, Psychologia" if lang == "pl" else "Science, Tech, Psychology")
    ctx = "\n".join(filter(None, [
        f"Interests: {domains}",
        _get_grounding_instruction(level, lang),
        _get_form_of_address_instruction(form_of_address, lang),
    ]))
    user_tpl = _get(prompts, "paradox", "user", default="")
    user_msg = (
        user_tpl
        .replace("{context}", ctx)
        .replace("{avoid_titles}", ", ".join(avoid_titles[:40]) or "None")
    )
    return sys_prompt, user_msg

