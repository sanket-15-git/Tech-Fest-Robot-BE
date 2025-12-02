# db.py
from __future__ import annotations

import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# sessions.json will sit next to this file
DATA_PATH = Path(__file__).resolve().parent / "sessions.json"

# In-memory state
_state: Dict[str, Any] = {
    "sessions": {},            # session_id -> { started_at, last_updated, active, messages: [...] }
    "current_session_id": None # last active session (for convenience)
}

# Hard cap per session (messages, not turns)
MAX_MESSAGES_PER_SESSION = 20


def _now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def load_state() -> None:
    """
    Load sessions from sessions.json into memory.
    Call this once at app startup.
    """
    global _state
    if DATA_PATH.exists():
        try:
            with DATA_PATH.open("r", encoding="utf-8") as f:
                _state = json.load(f)
        except Exception:
            # If file is corrupted, start fresh but don't crash the robot.
            _state = {"sessions": {}, "current_session_id": None}
    else:
        _state = {"sessions": {}, "current_session_id": None}


def _save_state() -> None:
    """
    Safely write state to disk using a temp file + rename.
    """
    tmp_path = DATA_PATH.with_suffix(".tmp")
    with tmp_path.open("w", encoding="utf-8") as f:
        json.dump(_state, f, ensure_ascii=False, indent=2)
    tmp_path.replace(DATA_PATH)


def start_new_session() -> str:
    """
    Create a new session and make it the current active one.
    Returns the new session_id (string).
    """
    global _state
    session_id = uuid.uuid4().hex
    now = _now_iso()
    _state["sessions"][session_id] = {
        "started_at": now,
        "last_updated": now,
        "active": True,
        "messages": []  # list of {role, content, intent, ts}
    }
    _state["current_session_id"] = session_id
    _save_state()
    return session_id


def get_current_session_id() -> Optional[str]:
    """
    Return current active session_id, or None if there is none.
    """
    return _state.get("current_session_id")


def set_current_session(session_id: str) -> None:
    """
    Manually set which session is 'current' (optional helper).
    """
    if session_id in _state["sessions"]:
        _state["current_session_id"] = session_id
        _save_state()


def close_session(session_id: Optional[str] = None) -> None:
    """
    Mark a session as inactive.
    If session_id is None, use current_session_id.
    """
    global _state
    sid = session_id or _state.get("current_session_id")
    if not sid:
        return
    sess = _state["sessions"].get(sid)
    if not sess:
        return
    sess["active"] = False
    sess["last_updated"] = _now_iso()
    if _state.get("current_session_id") == sid:
        _state["current_session_id"] = None
    _save_state()


def append_message(
    session_id: str,
    role: str,
    content: str,
    intent: Optional[str] = None
) -> None:
    """
    Append a message to a session.
    role: 'user' or 'assistant'
    intent: optional, e.g. 'Greetings', 'Tech-Fest-Info', 'General Chat'
    """
    global _state

    if session_id not in _state["sessions"]:
        # Auto-create if somehow missing
        now = _now_iso()
        _state["sessions"][session_id] = {
            "started_at": now,
            "last_updated": now,
            "active": True,
            "messages": []
        }

    sess = _state["sessions"][session_id]
    sess["messages"].append({
        "role": role,
        "content": content,
        "intent": intent,
        "ts": _now_iso()
    })

    # Hard-cap messages to keep memory low
    if len(sess["messages"]) > MAX_MESSAGES_PER_SESSION:
        sess["messages"] = sess["messages"][-MAX_MESSAGES_PER_SESSION:]

    sess["last_updated"] = _now_iso()
    _state["current_session_id"] = session_id
    _save_state()


def get_recent_messages(session_id: str, max_turns: int = 6) -> List[Dict[str, Any]]:
    """
    Return recent messages for context.
    max_turns = user+assistant pairs → 2 * max_turns messages.
    Oldest first.
    """
    sess = _state["sessions"].get(session_id)
    if not sess:
        return []

    msgs = sess["messages"]
    # Each turn ≈ user + assistant, so we take 2 * max_turns
    n = 2 * max_turns
    return msgs[-n:]


def get_all_sessions() -> Dict[str, Any]:
    """
    Optional: inspect for debugging/logs.
    """
    return _state["sessions"]
