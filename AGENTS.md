# CuriosityEngine — Agent Rules

Read `.agents/workflows/coding-rules.md` for the full philosophy. Key non-negotiable engineering rules for this repository:

## 1. Philosophy & Tone
- CuriosityEngine is a calm, zero-pressure **daily curiosity & built-in interactive exploration app** (Veritasium / Kurzgesagt vibe, NEVER a school textbook or streak app).
- Keep AI prose **short, vivid, and jargon-free**:
  - Live-streamed opening hooks (`/api/topics/{id}/intro/stream`): 2–3 short paragraphs (~80–120 words max), zero `###` headings.
  - Rabbit-Hole chat turns (`/api/topics/{id}/chat/stream`): max 2 short paragraphs (~60–100 words), ending with `<<<CHIPS>>>["...", "...", "..."]<<<END_CHIPS>>>` (3 short 3–6 word threads).
- Preserve the built-in modes: **4-vector Compass** (`adjacent`, `deep_dive`, `cross_domain`, `mental_fog`), **Rabbit Hole** (`session_messages`), **Inkursja** (`incursion` — world collision named after *Avengers: Doomsday*), **Paradoks** (`paradox` — 3-option counter-intuitive puzzle), **Auto-Essence**, and background **`bge-m3` semantic RAG**.

## 2. Backend & Embeddings
- LLM calls go through `backend/ai.py` (supports OpenAI-compatible gateways like local `agy-gateway` with real SSE streaming `stream_ai_chat`, plus Gemini/Anthropic).
- Embeddings (`EMBEDDING_PROVIDER=ollama`, `bge-m3`, `keep_alive: 2m`) MUST ALWAYS run **asynchronously in the background** via `schedule_concept_embedding` / `schedule_spark_embedding` (`_embedding_sem = Semaphore(1)`). Never block HTTP request handlers on embedding generation.
- All SQLite schema changes in `backend/database.py` MUST be backward-compatible (`CREATE TABLE IF NOT EXISTS` + `PRAGMA table_info` + `ALTER TABLE`).

## 3. Strict i18n, Mobile-First & iOS PWA
- **Zero hardcoded UI or prompt text** in Python/JS/HTML. Add all copy to `frontend/i18n/pl/ui.json`, `frontend/i18n/en/ui.json`, `frontend/i18n/pl/prompts.json`, and `frontend/i18n/en/prompts.json`.
- `frontend/css/mobile.css` MUST remain the **last stylesheet** in `frontend/index.html`.
- Keep mobile (`<= 768px`) buttery 60 FPS and native iOS PWA compliant:
  - Discovery fits on **1 screen without scrolling** (top 4-tab switcher + swipe left/right, single clean teaser, side-by-side CTA + Spark icon, compact `Inkursja · Paradoks · Inne` row).
  - Focus hides `.mobile-bottom-nav`, puts `←` and `✓ Opanowane` in the topbar, pins `.rh-composer` flush at `bottom: 0`, hides `.floating-spark-btn`, disables `.ambient-orb` `blur(120px)`, and uses GPU-only (`transform`/`opacity`) cover animation.
  - Always reset `state.isStreaming = false` BEFORE calling `renderRabbitHoleChips()` so follow-up chips are never left `disabled`.
  - Keep `100dvh`, `overscroll-behavior-y: none`, `16px` form controls, safe-area insets, opaque 180/192/512 PNG icons, and SF Pro system font stack.
  - Whenever changing `?v=` asset query strings in `frontend/index.html`, update `PRECACHE_ASSETS` and bump `CACHE_NAME` in `frontend/sw.js`.

## 4. Git & Deployment
- Commit messages MUST be in **English** and **exactly 2 short descriptive sentences**.
- Push every verified commit to **both** remotes: `git push github main && git push gitea main`.
- Production runs in Docker (`curiosity-engine`, port `2137`, `mem_limit: 256m`). Never commit `.env` or `data/*.db`.
