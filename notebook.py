"""Agent Byte - Step 6: long-term memory (the case notebook on disk)."""

import json
import os
from datetime import datetime

NOTEBOOK_FILE = "case_notebook.json"
KINDS = ("clue", "suspect_status", "hypothesis")


def nb_load() -> list:
    """Read all notes from disk. No file yet means an empty notebook."""
    if not os.path.exists(NOTEBOOK_FILE):
        return []
    with open(NOTEBOOK_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def nb_write(notes: list) -> None:
    """Write all notes to disk safely (temp file first, then swap)."""
    tmp = NOTEBOOK_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(notes, f, indent=2, ensure_ascii=False)
    os.replace(tmp, NOTEBOOK_FILE)  # file kabhi aadhi likhi hui nahi milegi


def save_note(kind: str, text: str, source: str, confidence: float) -> dict:
    """Save one finding in the case notebook so it survives restarts.

    Use this after every important finding. `kind` must be one of: clue,
    suspect_status, hypothesis. `source` says where the fact came from.
    `confidence` is a number from 0 to 1 (physical evidence and sensor logs
    high, eyewitness medium, anonymous tip low). Use kind hypothesis for
    anything that only looks suspicious but is not proven."""
    if kind not in KINDS:
        return {"error": f"Unknown kind '{kind}'.", "valid_kinds": list(KINDS)}
    if not text.strip():
        return {"error": "Note text is empty."}
    if not 0 <= confidence <= 1:
        return {"error": "confidence must be between 0 and 1."}
    notes = nb_load()
    for n in notes:  # same active note dobara na likhein
        if n["status"] == "active" and n["kind"] == kind and n["text"] == text.strip():
            return {"saved": False, "message": "Already in notebook.", "note": n}
    note = {
        "id": max((n["id"] for n in notes), default=0) + 1,
        "kind": kind,
        "text": text.strip(),
        "source": source.strip(),
        "confidence": confidence,
        "status": "active",
        "retract_reason": None,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    notes.append(note)
    nb_write(notes)
    return {"saved": True, "note": note}


def recall_notes(kind: str = "", keyword: str = "", include_retracted: bool = False) -> dict:
    """Look up notes in the case notebook.

    Use this to check what is already known BEFORE calling an investigation
    tool, and to answer 'where did we leave off?'. Optionally filter by
    `kind` (clue, suspect_status, hypothesis) and/or a `keyword` found in the
    text. Retracted notes are hidden unless include_retracted is true."""
    notes = nb_load()
    if not include_retracted:
        notes = [n for n in notes if n["status"] == "active"]
    if kind:
        notes = [n for n in notes if n["kind"] == kind]
    if keyword:
        notes = [n for n in notes if keyword.lower() in n["text"].lower()]
    return {"count": len(notes), "notes": notes}


def retract_note(note_id: int, reason: str) -> dict:
    """Retract (cancel) an old note when new evidence proves it wrong.

    Never deletes: the note stays in the notebook as retracted with your
    reason, as an audit trail. Give the note's id and a clear reason, then
    save a new note with the corrected fact."""
    if not reason.strip():
        return {"error": "A reason is required to retract a note."}
    notes = nb_load()
    for n in notes:
        if n["id"] == note_id:
            if n["status"] == "retracted":
                return {"error": f"Note {note_id} is already retracted."}
            n["status"] = "retracted"
            n["retract_reason"] = reason.strip()
            nb_write(notes)
            return {"retracted": True, "note": n}
    return {"error": f"No note with id {note_id}.",
            "active_ids": [n["id"] for n in notes if n["status"] == "active"]}


MEMORY_TOOLS = [save_note, recall_notes, retract_note]