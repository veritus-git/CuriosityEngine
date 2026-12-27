"""
CuriosityEngine - Database Layer.
Full Graph & Vector Knowledge Architecture:
- concepts (knowledge nodes)
- sparks (quick side-thoughts / sparks inbox)
- concept_bridges (associative edges & reasoning)
- user_cognitive_profile (mental model preferences)
"""

import sqlite3
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from .context import current_user

logger = logging.getLogger("curiosity.database")
DATA_DIR = Path(__file__).parent.parent / "data"


def init_db_schema(conn: sqlite3.Connection):
    """Initialize or migrate the database schema."""
    cursor = conn.cursor()
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS concepts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL UNIQUE,
            domain TEXT NOT NULL DEFAULT 'general',
            summary TEXT,
            intuitive_model TEXT,
            difficulty TEXT DEFAULT 'intermediate',
            status TEXT NOT NULL DEFAULT 'suggested',
            embedding TEXT,
            source_mode TEXT DEFAULT 'adjacent',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            mastered_at TEXT
        );

        CREATE TABLE IF NOT EXISTS sparks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            raw_text TEXT NOT NULL,
            parent_concept_id INTEGER,
            embedding TEXT,
            status TEXT NOT NULL DEFAULT 'inbox',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (parent_concept_id) REFERENCES concepts(id)
        );

        CREATE TABLE IF NOT EXISTS concept_bridges (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_concept_id INTEGER NOT NULL,
            target_concept_id INTEGER NOT NULL,
            bridge_type TEXT NOT NULL DEFAULT 'adjacent',
            logical_reason TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (source_concept_id) REFERENCES concepts(id),
            FOREIGN KEY (target_concept_id) REFERENCES concepts(id)
        );

        CREATE TABLE IF NOT EXISTS session_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            concept_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            chips_json TEXT DEFAULT '[]',
            created_at TEXT NOT NULL DEFAULT (datetime('now')),
            FOREIGN KEY (concept_id) REFERENCES concepts(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_session_messages_concept ON session_messages(concept_id, id);

        CREATE TABLE IF NOT EXISTS user_cognitive_profile (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            learning_style TEXT DEFAULT 'top-down_analogical',
            grounding_level TEXT DEFAULT 'builder',
            active_domains TEXT DEFAULT '["math", "computer_science"]',
            custom_instructions TEXT DEFAULT '',
            language TEXT DEFAULT 'pl',
            form_of_address TEXT DEFAULT 'neutral',
            onboarded INTEGER DEFAULT 0,
            starter_cards_json TEXT DEFAULT '[]',
            updated_at TEXT NOT NULL DEFAULT (datetime('now'))
        );

        INSERT OR IGNORE INTO user_cognitive_profile (id) VALUES (1);
    """)

    # Ensure new columns exist on existing databases (backward-compatible migrations)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(user_cognitive_profile)")
    columns = [row[1] for row in cursor.fetchall()]
    if "onboarded" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN onboarded INTEGER DEFAULT 0")
    if "starter_cards_json" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN starter_cards_json TEXT DEFAULT '[]'")
    if "form_of_address" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN form_of_address TEXT DEFAULT 'neutral'")
    if "daily_generated_date" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN daily_generated_date TEXT DEFAULT ''")
    if "daily_paradox_json" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN daily_paradox_json TEXT DEFAULT ''")
    if "daily_paradox_date" not in columns:
        cursor.execute("ALTER TABLE user_cognitive_profile ADD COLUMN daily_paradox_date TEXT DEFAULT ''")

    cursor.execute("PRAGMA table_info(concepts)")
    concept_cols = [row[1] for row in cursor.fetchall()]
    if "essence" not in concept_cols:
        cursor.execute("ALTER TABLE concepts ADD COLUMN essence TEXT DEFAULT ''")
    if "follow_up_chips" not in concept_cols:
        cursor.execute("ALTER TABLE concepts ADD COLUMN follow_up_chips TEXT DEFAULT '[]'")
    if "paradox_json" not in concept_cols:
        cursor.execute("ALTER TABLE concepts ADD COLUMN paradox_json TEXT DEFAULT ''")
    if "feedback" not in concept_cols:
        cursor.execute("ALTER TABLE concepts ADD COLUMN feedback INTEGER DEFAULT 0")
    if "bookmarked" not in concept_cols:
        cursor.execute("ALTER TABLE concepts ADD COLUMN bookmarked INTEGER DEFAULT 0")

    # Auto-migration from legacy tables if present
    _migrate_legacy_data(conn)
    conn.commit()


def _migrate_legacy_data(conn: sqlite3.Connection):
    """Migrate data from legacy topics & user_preferences if they exist."""
    cursor = conn.cursor()
    
    # Check if legacy 'topics' table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='topics'")
    if cursor.fetchone():
        try:
            rows = cursor.execute("SELECT * FROM topics").fetchall()
            for r in rows:
                r_dict = dict(r)
                title = r_dict.get("title")
                if not title:
                    continue
                # Map old status
                old_status = r_dict.get("status", "suggested")
                new_status = "mastered" if old_status == "completed" else old_status
                
                cursor.execute("""
                    INSERT OR IGNORE INTO concepts 
                    (title, summary, intuitive_model, difficulty, status, source_mode, created_at, mastered_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    title,
                    r_dict.get("description") or r_dict.get("short_reason"),
                    r_dict.get("connection"),
                    r_dict.get("difficulty", "intermediate"),
                    new_status,
                    r_dict.get("source_mode", "adjacent"),
                    r_dict.get("created_at", datetime.now().isoformat()),
                    datetime.now().isoformat() if new_status == "mastered" else None
                ))
            logger.info("Migrated legacy topics to concepts table.")
        except Exception as e:
            logger.warning(f"Legacy topics migration notice: {e}")

    # Check legacy 'user_preferences'
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='user_preferences'")
    if cursor.fetchone():
        try:
            row = cursor.execute("SELECT * FROM user_preferences WHERE id = 1").fetchone()
            if row:
                r = dict(row)
                lang = r.get("language", "en")
                cursor.execute("""
                    UPDATE user_cognitive_profile 
                    SET language = ?, updated_at = datetime('now')
                    WHERE id = 1
                """, (lang,))
        except Exception as e:
            logger.warning(f"Legacy preferences migration notice: {e}")


def get_connection(username_override: Optional[str] = None) -> sqlite3.Connection:
    """Get SQLite connection for the current user session."""
    username = username_override if username_override is not None else current_user.get()
    safe_username = "".join(c for c in username if c.isalnum()) or "default"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db_path = DATA_DIR / f"curiosity_{safe_username}.db"

    needs_init = not db_path.exists()
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")

    if needs_init:
        init_db_schema(conn)
    else:
        # Verify schema
        init_db_schema(conn)

    return conn


def init_db():
    """Explicitly verify connection on startup."""
    conn = get_connection()
    conn.close()


# ─── Concepts (Knowledge Nodes) ───

def create_concept(
    title: str,
    domain: str = "general",
    summary: Optional[str] = None,
    intuitive_model: Optional[str] = None,
    difficulty: str = "intermediate",
    status: str = "suggested",
    embedding: Optional[List[float]] = None,
    source_mode: str = "adjacent"
) -> Dict[str, Any]:
    """Create a concept or update an existing one."""
    conn = get_connection()
    cursor = conn.cursor()
    
    emb_str = json.dumps(embedding) if embedding else None
    
    cursor.execute("""
        INSERT INTO concepts (title, domain, summary, intuitive_model, difficulty, status, embedding, source_mode)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(title) DO UPDATE SET
            domain = excluded.domain,
            summary = COALESCE(excluded.summary, concepts.summary),
            intuitive_model = COALESCE(excluded.intuitive_model, concepts.intuitive_model),
            difficulty = excluded.difficulty,
            status = excluded.status,
            source_mode = excluded.source_mode
    """, (title, domain, summary, intuitive_model, difficulty, status, emb_str, source_mode))
    
    conn.commit()
    row = cursor.execute("SELECT * FROM concepts WHERE title = ?", (title,)).fetchone()
    conn.close()
    return dict(row) if row else {}


def get_concept(concept_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_concept_by_title(title: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM concepts WHERE LOWER(title) = LOWER(?)", (title.strip(),)).fetchone()
    conn.close()
    return dict(row) if row else None


_PL_FOLD_TABLE = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def _concept_tokens(text: str) -> List[str]:
    """Fold Polish diacritics, lowercase, strip punctuation, return meaningful tokens."""
    folded = (text or "").translate(_PL_FOLD_TABLE).lower()
    cleaned = "".join(ch if (ch.isalnum() or ch.isspace()) else " " for ch in folded)
    stop = {"w", "z", "i", "o", "na", "do", "od", "po", "za", "sie", "to", "a", "the", "of", "in", "on", "to", "and"}
    return [t for t in cleaned.split() if len(t) >= 2 and t not in stop]


def _tokens_match_polish(q_tokens: List[str], c_tokens: List[str]) -> bool:
    """
    True when two concept titles clearly refer to the same concept even across Polish inflections
    (e.g. 'Paradoksu urodzin' vs 'Paradoks urodzin', 'Czarnego łabędzia' vs 'Paradoks czarnego łabędzia').
    """
    if not q_tokens or not c_tokens:
        return False

    def _tok_sim(a: str, b: str) -> bool:
        if a == b:
            return True
        # Shared prefix of at least 5 chars (or 4 for 4-5 char words) handles Polish case endings
        min_len = min(len(a), len(b))
        if min_len < 4:
            return False
        pref = 0
        for ca, cb in zip(a, b):
            if ca == cb:
                pref += 1
            else:
                break
        required = 4 if min_len <= 5 else 5
        return pref >= required and (pref / max(len(a), len(b))) >= 0.62

    matched_q = sum(1 for qt in q_tokens if any(_tok_sim(qt, ct) for ct in c_tokens))
    matched_c = sum(1 for ct in c_tokens if any(_tok_sim(ct, qt) for qt in q_tokens))

    # Full match of both sides (inflection variants of the same phrase)
    if matched_q == len(q_tokens) and matched_c == len(c_tokens):
        return True

    # Allow 1 extra framing word (e.g. 'Paradoks czarnego łabędzia' vs 'Czarny łabędź')
    if len(q_tokens) >= 2 and len(c_tokens) >= 2:
        if matched_q == len(q_tokens) and abs(len(c_tokens) - len(q_tokens)) <= 1:
            return True
        if matched_c == len(c_tokens) and abs(len(c_tokens) - len(q_tokens)) <= 1:
            return True

    return False


def find_existing_concept_smart(title: str) -> Optional[Dict[str, Any]]:
    """
    Find an already-existing concept matching `title` (exact, normalized, or Polish inflection match).
    Strongly prioritizes already-explored threads (status active/mastered with a real intro) so
    branching into a previously studied topic reopens that existing chat instead of duplicating it.
    """
    raw = (title or "").strip()
    if not raw:
        return None

    conn = get_connection()
    # 1. Exact case-insensitive match, prioritizing explored concepts with real content
    row = conn.execute(
        """
        SELECT * FROM concepts
        WHERE LOWER(title) = LOWER(?)
        ORDER BY
            CASE
                WHEN status IN ('active', 'mastered') AND length(COALESCE(intuitive_model, '')) >= 150 THEN 0
                WHEN status IN ('active', 'mastered') THEN 1
                WHEN status IN ('suggested', 'queued') THEN 2
                ELSE 3
            END,
            id DESC
        LIMIT 1
        """,
        (raw,),
    ).fetchone()
    if row:
        conn.close()
        return dict(row)

    # 2. Normalized & Polish stem-token match across existing concepts
    q_tokens = _concept_tokens(raw)
    if not q_tokens:
        conn.close()
        return None

    rows = conn.execute(
        """
        SELECT * FROM concepts
        WHERE status IN ('active', 'mastered', 'suggested', 'queued')
        ORDER BY
            CASE
                WHEN status IN ('active', 'mastered') AND length(COALESCE(intuitive_model, '')) >= 150 THEN 0
                WHEN status IN ('active', 'mastered') THEN 1
                ELSE 2
            END,
            id DESC
        LIMIT 300
        """
    ).fetchall()
    conn.close()

    q_norm = " ".join(q_tokens)
    for r in rows:
        c_tokens = _concept_tokens(r["title"] or "")
        if not c_tokens:
            continue
        if " ".join(c_tokens) == q_norm or _tokens_match_polish(q_tokens, c_tokens):
            return dict(r)
    return None


def get_active_concept() -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM concepts WHERE status = 'active' ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_suggested_concept() -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM concepts WHERE status = 'suggested' ORDER BY created_at DESC LIMIT 1"
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def get_latest_batch_proposals() -> Dict[str, Dict[str, Any]]:
    """Return the active 4-vector topic proposals currently in suggested status."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM concepts WHERE status = 'suggested' ORDER BY id DESC LIMIT 12"
    ).fetchall()
    conn.close()
    
    proposals: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        d = dict(r)
        mode = d.get("source_mode") or "adjacent"
        if mode not in proposals:
            proposals[mode] = d
    return proposals


def get_queued_batch_proposals() -> Dict[str, Dict[str, Any]]:
    """Return pre-computed background vector-ranked proposals waiting in queued status."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM concepts WHERE status = 'queued' ORDER BY id DESC LIMIT 12"
    ).fetchall()
    conn.close()

    proposals: Dict[str, Dict[str, Any]] = {}
    for r in rows:
        d = dict(r)
        mode = d.get("source_mode") or "adjacent"
        if mode not in proposals:
            proposals[mode] = d
    return proposals


def promote_queued_batch_to_suggested(retire_action: str = "proposed_unselected") -> Dict[str, Dict[str, Any]]:
    """Atomically retire current suggested cards and promote pre-computed queued cards to suggested."""
    conn = get_connection()
    queued_rows = conn.execute(
        "SELECT id, source_mode FROM concepts WHERE status = 'queued' ORDER BY id DESC LIMIT 12"
    ).fetchall()
    if not queued_rows:
        conn.close()
        return {}

    seen_modes = set()
    promote_ids = []
    for r in queued_rows:
        m = r["source_mode"] or "adjacent"
        if m not in seen_modes:
            seen_modes.add(m)
            promote_ids.append(r["id"])

    if len(promote_ids) < 4:
        conn.close()
        return {}

    conn.execute("UPDATE concepts SET status = ? WHERE status = 'suggested'", (retire_action,))
    placeholders = ",".join("?" for _ in promote_ids)
    conn.execute(f"UPDATE concepts SET status = 'suggested' WHERE id IN ({placeholders})", promote_ids)
    conn.execute("UPDATE concepts SET status = 'proposed_unselected' WHERE status = 'queued'")
    conn.commit()
    conn.close()
    return get_latest_batch_proposals()


def clear_queued_proposals():
    """Invalidate stale queued background proposals (e.g. after explicit user taste feedback)."""
    conn = get_connection()
    conn.execute("UPDATE concepts SET status = 'proposed_unselected' WHERE status = 'queued'")
    conn.commit()
    conn.close()


def get_all_concepts_full_with_embeddings(limit: int = 250) -> List[Dict[str, Any]]:
    """Return full concept metadata + parsed embedding vectors for vector taste profiling & dedup."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT id, title, domain, summary, essence, status, source_mode, feedback, bookmarked,
                  embedding, created_at, mastered_at
           FROM concepts
           WHERE embedding IS NOT NULL
           ORDER BY id DESC LIMIT ?""",
        (limit,),
    ).fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        try:
            vec = json.loads(d["embedding"]) if d.get("embedding") else None
            d["embedding"] = vec if isinstance(vec, list) else None
        except Exception:
            d["embedding"] = None
        res.append(d)
    return res


def bridge_exists(source_id: int, target_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        """SELECT 1 FROM concept_bridges
           WHERE (source_concept_id = ? AND target_concept_id = ?)
              OR (source_concept_id = ? AND target_concept_id = ?)
           LIMIT 1""",
        (source_id, target_id, target_id, source_id),
    ).fetchone()
    conn.close()
    return row is not None


def update_concept_status(concept_id: int, status: str):
    conn = get_connection()
    if status == "mastered":
        conn.execute(
            "UPDATE concepts SET status = ?, mastered_at = datetime('now') WHERE id = ?",
            (status, concept_id)
        )
    else:
        conn.execute("UPDATE concepts SET status = ? WHERE id = ?", (status, concept_id))
    conn.commit()
    conn.close()


def update_concept_intuitive_model(concept_id: int, intuitive_model: str):
    conn = get_connection()
    conn.execute("UPDATE concepts SET intuitive_model = ? WHERE id = ?", (intuitive_model, concept_id))
    conn.commit()
    conn.close()


def update_concept_embedding(concept_id: int, embedding: List[float], username: Optional[str] = None):
    conn = get_connection(username_override=username)
    conn.execute(
        "UPDATE concepts SET embedding = ? WHERE id = ?",
        (json.dumps(embedding), concept_id),
    )
    conn.commit()
    conn.close()


def update_concept_essence(concept_id: int, essence: str):
    conn = get_connection()
    conn.execute("UPDATE concepts SET essence = ? WHERE id = ?", (essence.strip(), concept_id))
    conn.commit()
    conn.close()


def update_concept_chips(concept_id: int, chips: List[str]):
    conn = get_connection()
    conn.execute(
        "UPDATE concepts SET follow_up_chips = ? WHERE id = ?",
        (json.dumps(chips or [], ensure_ascii=False), concept_id),
    )
    conn.commit()
    conn.close()


def update_concept_paradox(concept_id: int, paradox: Dict[str, Any]):
    conn = get_connection()
    conn.execute(
        "UPDATE concepts SET paradox_json = ? WHERE id = ?",
        (json.dumps(paradox or {}, ensure_ascii=False), concept_id),
    )
    conn.commit()
    conn.close()


def update_concept_feedback(
    concept_id: int,
    feedback: Optional[int] = None,
    bookmarked: Optional[bool] = None,
) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    if feedback is not None:
        val = max(-1, min(1, int(feedback)))
        conn.execute("UPDATE concepts SET feedback = ? WHERE id = ?", (val, concept_id))
        if val == -1:
            conn.execute(
                "UPDATE concepts SET status = 'skipped' WHERE id = ? AND status = 'suggested'",
                (concept_id,),
            )
    if bookmarked is not None:
        conn.execute("UPDATE concepts SET bookmarked = ? WHERE id = ?", (1 if bookmarked else 0, concept_id))
    conn.commit()
    row = conn.execute("SELECT * FROM concepts WHERE id = ?", (concept_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def get_liked_concepts(limit: int = 12) -> List[Dict[str, Any]]:
    """Return concepts explicitly upvoted or bookmarked by the user."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT id, title, domain, summary, essence, feedback, bookmarked
           FROM concepts
           WHERE feedback = 1 OR bookmarked = 1
           ORDER BY id DESC LIMIT ?""",
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_daily_paradox_cache(today_str: str) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    row = conn.execute(
        "SELECT daily_paradox_json, daily_paradox_date FROM user_cognitive_profile WHERE id = 1"
    ).fetchone()
    conn.close()
    if row and row["daily_paradox_date"] == today_str and row["daily_paradox_json"]:
        try:
            data = json.loads(row["daily_paradox_json"])
            if isinstance(data, dict) and data.get("question"):
                return data
        except Exception:
            pass
    return None


def save_daily_paradox_cache(today_str: str, paradox: Dict[str, Any]):
    conn = get_connection()
    conn.execute(
        "UPDATE user_cognitive_profile SET daily_paradox_json = ?, daily_paradox_date = ?, updated_at = datetime('now') WHERE id = 1",
        (json.dumps(paradox, ensure_ascii=False), today_str),
    )
    conn.commit()
    conn.close()


# ─── Session Messages (Built-in Rabbit-Hole Exploration Thread) ───

def add_session_message(
    concept_id: int,
    role: str,
    content: str,
    chips: Optional[List[str]] = None,
    username: Optional[str] = None,
) -> Dict[str, Any]:
    conn = get_connection(username_override=username)
    cursor = conn.cursor()
    chips_json = json.dumps(chips or [], ensure_ascii=False)
    cursor.execute(
        "INSERT INTO session_messages (concept_id, role, content, chips_json) VALUES (?, ?, ?, ?)",
        (concept_id, role, content, chips_json),
    )
    msg_id = cursor.lastrowid
    conn.commit()
    row = cursor.execute("SELECT * FROM session_messages WHERE id = ?", (msg_id,)).fetchone()
    conn.close()
    return _format_session_message(dict(row)) if row else {}


def get_session_messages(concept_id: int, limit: int = 80) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM session_messages WHERE concept_id = ? ORDER BY id ASC LIMIT ?",
        (concept_id, limit),
    ).fetchall()
    conn.close()
    return [_format_session_message(dict(r)) for r in rows]


def _format_session_message(row: Dict[str, Any]) -> Dict[str, Any]:
    try:
        row["chips"] = json.loads(row.get("chips_json") or "[]")
    except Exception:
        row["chips"] = []
    return row


def get_mastered_concepts_with_embeddings(limit: int = 200) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, domain, summary, essence, embedding, mastered_at, source_mode, "
        "length(COALESCE(intuitive_model, '')) AS intro_len "
        "FROM concepts WHERE status = 'mastered' AND embedding IS NOT NULL "
        "ORDER BY mastered_at DESC, id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        try:
            d["embedding"] = json.loads(d["embedding"]) if d.get("embedding") else None
        except Exception:
            d["embedding"] = None
        res.append(d)
    return res


def update_daily_generated_date(date_str: str, username: Optional[str] = None):
    conn = get_connection(username_override=username)
    conn.execute(
        "UPDATE user_cognitive_profile SET daily_generated_date = ?, updated_at = datetime('now') WHERE id = 1",
        (date_str,),
    )
    conn.commit()
    conn.close()


def archive_unselected_batch_proposals(exclude_id: Optional[int] = None):
    """
    Transition any remaining suggested concepts to 'proposed_unselected'.
    Preserves them in database history so the AI maintains memory of past recommendations.
    """
    conn = get_connection()
    if exclude_id is not None:
        conn.execute(
            "UPDATE concepts SET status = 'proposed_unselected' WHERE status = 'suggested' AND id != ?",
            (exclude_id,)
        )
    else:
        conn.execute(
            "UPDATE concepts SET status = 'proposed_unselected' WHERE status = 'suggested'"
        )
    conn.commit()
    conn.close()


def reject_all_suggested_concepts(new_status: str = "proposed_unselected"):
    conn = get_connection()
    conn.execute("UPDATE concepts SET status = ? WHERE status = 'suggested'", (new_status,))
    conn.commit()
    conn.close()


def get_previously_proposed_concepts(limit: int = 25) -> List[Dict[str, Any]]:
    """Return concepts that were previously proposed to the user for AI context."""
    conn = get_connection()
    rows = conn.execute(
        "SELECT id, title, domain, summary, source_mode, created_at, status FROM concepts "
        "WHERE status IN ('proposed_unselected', 'skipped', 'suggested') "
        "ORDER BY created_at DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_mastered_concepts(limit: int = 50) -> List[Dict[str, Any]]:
    """Return concepts actually explored by the user (excludes unvisited auto-extracted graph bridge stubs)."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM concepts
           WHERE status = 'mastered'
             AND (source_mode != 'co_explored' OR LENGTH(COALESCE(intuitive_model, '')) > 0)
           ORDER BY mastered_at DESC, id DESC LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_concepts(limit: int = 10) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM concepts WHERE status IN ('mastered', 'active') ORDER BY COALESCE(mastered_at, created_at) DESC LIMIT ?",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_recent_user_questions(limit: int = 12) -> List[Dict[str, Any]]:
    """Return recent user-authored Rabbit-Hole questions with their concept titles for taste & depth calibration."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT m.content, c.title as concept_title, c.domain as concept_domain
           FROM session_messages m
           JOIN concepts c ON m.concept_id = c.id
           WHERE m.role = 'user' AND LENGTH(TRIM(m.content)) >= 6
           ORDER BY m.id DESC LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_skipped_or_abandoned_concepts(limit: int = 15) -> List[Dict[str, Any]]:
    """Return concepts explicitly disliked, skipped, or abandoned so the engine learns what fails to engage the user."""
    conn = get_connection()
    rows = conn.execute(
        """SELECT id, title, domain, source_mode, status, feedback
           FROM concepts
           WHERE feedback = -1 OR status IN ('skipped', 'abandoned')
           ORDER BY id DESC LIMIT ?""",
        (limit,)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_concept_titles() -> List[str]:
    conn = get_connection()
    rows = conn.execute("SELECT title FROM concepts ORDER BY id DESC").fetchall()
    conn.close()
    return [r["title"] for r in rows]


def get_all_concepts_with_embeddings() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT id, title, domain, summary, embedding FROM concepts WHERE embedding IS NOT NULL").fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        if d.get("embedding"):
            try:
                d["embedding"] = json.loads(d["embedding"])
            except Exception:
                d["embedding"] = None
        res.append(d)
    return res


# ─── Sparks (Side Thoughts & Inbox) ───

def create_spark(raw_text: str, parent_concept_id: Optional[int] = None, embedding: Optional[List[float]] = None) -> Dict[str, Any]:
    conn = get_connection()
    cursor = conn.cursor()
    emb_str = json.dumps(embedding) if embedding else None
    cursor.execute(
        "INSERT INTO sparks (raw_text, parent_concept_id, embedding, status) VALUES (?, ?, ?, 'inbox')",
        (raw_text.strip(), parent_concept_id, emb_str)
    )
    spark_id = cursor.lastrowid
    conn.commit()
    row = cursor.execute("SELECT * FROM sparks WHERE id = ?", (spark_id,)).fetchone()
    conn.close()
    return dict(row) if row else {}


def get_sparks(status: str = "inbox", limit: int = 50) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """SELECT s.*, c.title as parent_title 
           FROM sparks s 
           LEFT JOIN concepts c ON s.parent_concept_id = c.id 
           WHERE s.status = ? 
           ORDER BY s.created_at DESC LIMIT ?""",
        (status, limit)
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_spark_status(spark_id: int, status: str):
    conn = get_connection()
    conn.execute("UPDATE sparks SET status = ? WHERE id = ?", (status, spark_id))
    conn.commit()
    conn.close()


def update_spark_embedding(spark_id: int, embedding: List[float], username: Optional[str] = None):
    conn = get_connection(username_override=username)
    conn.execute(
        "UPDATE sparks SET embedding = ? WHERE id = ?",
        (json.dumps(embedding), spark_id),
    )
    conn.commit()
    conn.close()


def get_sparks_with_embeddings() -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("SELECT id, raw_text, embedding FROM sparks WHERE status = 'inbox' AND embedding IS NOT NULL").fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        if d.get("embedding"):
            try:
                d["embedding"] = json.loads(d["embedding"])
            except Exception:
                d["embedding"] = None
        res.append(d)
    return res


# ─── Bridges (Knowledge Graph Edges) ───

def create_bridge(source_id: int, target_id: int, bridge_type: str = "adjacent", logical_reason: str = "") -> Dict[str, Any]:
    if source_id == target_id:
        return {}
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO concept_bridges (source_concept_id, target_concept_id, bridge_type, logical_reason)
        VALUES (?, ?, ?, ?)
    """, (source_id, target_id, bridge_type, logical_reason))
    bridge_id = cursor.lastrowid
    conn.commit()
    row = cursor.execute("SELECT * FROM concept_bridges WHERE id = ?", (bridge_id,)).fetchone()
    conn.close()
    return dict(row) if row else {}


def get_bridges_for_concept(concept_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute("""
        SELECT b.*, 
               src.title as source_title, 
               tgt.title as target_title
        FROM concept_bridges b
        JOIN concepts src ON b.source_concept_id = src.id
        JOIN concepts tgt ON b.target_concept_id = tgt.id
        WHERE b.source_concept_id = ? OR b.target_concept_id = ?
    """, (concept_id, concept_id)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_graph_data() -> Dict[str, Any]:
    """Return real explored nodes and bridges for the Constellation view (excluding unvisited co_explored stubs)."""
    conn = get_connection()
    real_filter = (
        "status IN ('mastered', 'active') "
        "AND NOT (source_mode = 'co_explored' AND length(COALESCE(intuitive_model, '')) < 40)"
    )
    nodes_rows = conn.execute(
        f"SELECT id, title, domain, status, difficulty, bookmarked, feedback, summary "
        f"FROM concepts WHERE {real_filter} ORDER BY id ASC"
    ).fetchall()
    real_ids = {r["id"] for r in nodes_rows}
    links_rows = conn.execute(
        """
        SELECT b.id, b.source_concept_id as source, b.target_concept_id as target, b.bridge_type, b.logical_reason
        FROM concept_bridges b
        JOIN concepts s ON b.source_concept_id = s.id
        JOIN concepts t ON b.target_concept_id = t.id
        WHERE s.status IN ('mastered', 'active') AND t.status IN ('mastered', 'active')
        """
    ).fetchall()
    conn.close()
    filtered_links = [
        dict(r) for r in links_rows
        if r["source"] in real_ids and r["target"] in real_ids and r["source"] != r["target"]
    ]
    return {
        "nodes": [dict(r) for r in nodes_rows],
        "links": filtered_links
    }


# ─── Multi-Concept Session Completion ───

def complete_multiconcept_session(
    active_concept_id: int,
    extra_concepts: Optional[List[Dict[str, Any]]] = None,
    notes: Optional[str] = None
) -> Dict[str, Any]:
    """
    Mark primary active concept as mastered, create and mark co-explored concepts,
    and build connecting bridges between them.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # 1. Mark main concept mastered
    cursor.execute(
        "UPDATE concepts SET status = 'mastered', mastered_at = datetime('now') WHERE id = ?",
        (active_concept_id,)
    )

    created_extra_ids = []
    if extra_concepts:
        for ec in extra_concepts:
            title = ec.get("title", "").strip()
            if not title:
                continue
            domain = ec.get("domain", "general")
            summary = ec.get("summary", "")
            
            cursor.execute("""
                INSERT INTO concepts (title, domain, summary, status, mastered_at, source_mode)
                VALUES (?, ?, ?, 'mastered', datetime('now'), 'co_explored')
                ON CONFLICT(title) DO UPDATE SET 
                    status = 'mastered',
                    mastered_at = datetime('now')
            """, (title, domain, summary))
            
            row = cursor.execute("SELECT id FROM concepts WHERE title = ?", (title,)).fetchone()
            if row and row["id"] != active_concept_id:
                cid = row["id"]
                created_extra_ids.append(cid)
                # Create bridge to active concept
                cursor.execute("""
                    INSERT INTO concept_bridges (source_concept_id, target_concept_id, bridge_type, logical_reason)
                    VALUES (?, ?, 'co_explored', ?)
                """, (active_concept_id, cid, ec.get("reason", "Co-explored during session")))

    conn.commit()
    main_concept = cursor.execute("SELECT * FROM concepts WHERE id = ?", (active_concept_id,)).fetchone()
    conn.close()

    return {
        "main_concept": dict(main_concept) if main_concept else None,
        "co_explored_ids": created_extra_ids,
        "notes": notes
    }


# ─── Cognitive Profile ───

def get_profile() -> Dict[str, Any]:
    conn = get_connection()
    row = conn.execute("SELECT * FROM user_cognitive_profile WHERE id = 1").fetchone()
    conn.close()
    if row:
        d = dict(row)
        try:
            d["active_domains"] = json.loads(d.get("active_domains") or "[]")
        except Exception:
            d["active_domains"] = []
        try:
            d["starter_cards"] = json.loads(d.get("starter_cards_json") or "[]")
        except Exception:
            d["starter_cards"] = []
        d["onboarded"] = bool(d.get("onboarded", 0))
        d["form_of_address"] = d.get("form_of_address") or "neutral"
        return d
    return {
        "learning_style": "top-down_analogical",
        "grounding_level": "builder",
        "active_domains": [],
        "custom_instructions": "",
        "language": "pl",
        "form_of_address": "neutral",
        "onboarded": False,
        "starter_cards": []
    }


def update_profile(
    learning_style: Optional[str] = None,
    grounding_level: Optional[str] = None,
    active_domains: Optional[List[str]] = None,
    custom_instructions: Optional[str] = None,
    language: Optional[str] = None,
    form_of_address: Optional[str] = None,
    onboarded: Optional[bool] = None,
    starter_cards: Optional[List[Dict[str, Any]]] = None
) -> Dict[str, Any]:
    conn = get_connection()
    current = get_profile()

    style = learning_style if learning_style is not None else current["learning_style"]
    grounding = grounding_level if grounding_level is not None else current.get("grounding_level", "builder")
    domains = json.dumps(active_domains if active_domains is not None else current.get("active_domains", []))
    instructions = custom_instructions if custom_instructions is not None else current.get("custom_instructions", "")
    lang = language if language is not None else current.get("language", "pl")
    address = form_of_address if form_of_address is not None else current.get("form_of_address", "neutral")
    is_onboarded = int(onboarded) if onboarded is not None else int(current.get("onboarded", False))
    cards_json = json.dumps(starter_cards if starter_cards is not None else current.get("starter_cards", []))

    conn.execute("""
        UPDATE user_cognitive_profile
        SET learning_style = ?,
            grounding_level = ?,
            active_domains = ?,
            custom_instructions = ?,
            language = ?,
            form_of_address = ?,
            onboarded = ?,
            starter_cards_json = ?,
            updated_at = datetime('now')
        WHERE id = 1
    """, (style, grounding, domains, instructions, lang, address, is_onboarded, cards_json))
    conn.commit()
    conn.close()
    return get_profile()

