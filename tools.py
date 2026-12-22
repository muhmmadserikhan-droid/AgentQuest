"""Agent Byte - Step 2: Level 1 tools (plain Python functions)."""

from datetime import datetime, timedelta

from agent_byte import load_case


def _norm(text: str) -> str:
    """Lowercase, remove dots, collapse spaces: 'Prof.  Pixel' -> 'prof pixel'."""
    return " ".join(text.lower().replace(".", "").split())


def _match_suspect(name: str, case: dict):
    """Return the official suspect name for exact/unique partial input, else None."""
    key = _norm(name)
    if not key:
        return None
    for official in case["suspects"]:
        if _norm(official) == key:
            return official
    hits = [o for o in case["suspects"] if key in _norm(o)]
    return hits[0] if len(hits) == 1 else None


def search_clue(keyword: str) -> dict:
    """Search the case clues for a keyword.

    Use this first when you need evidence, e.g. footprints, a note, CCTV,
    crumbs, ciphers. Returns every matching clue with its id, text, source
    and reliability (low/medium/high). Matches clue keywords, text and source."""
    case = load_case()
    key = keyword.strip().lower()
    if not key:
        return {"found": False, "message": "Empty keyword. Try 'footprints', 'note' or 'cctv'."}

    def hit(clue: dict, word: str) -> bool:
        return (word in clue["text"].lower() or word in clue["source"].lower()
                or any(word in k.lower() or k.lower() in word for k in clue["keywords"]))

    matches = [c for c in case["clues"] if hit(c, key)]
    if not matches:  # fallback: "secret note" -> try "secret", "note" alag alag
        words = [w for w in key.split() if len(w) >= 3]
        matches = [c for c in case["clues"] if any(hit(c, w) for w in words)]
    if not matches:
        return {"found": False, "message": f"Nothing found for '{keyword}'. Try a different keyword."}
    return {"found": True, "matches": matches}


def decode_message(text: str, shift: int) -> str:
    """Decode a Caesar-cipher message by moving each letter BACK by `shift`.

    Use this for secret or scrambled notes. The shift number comes from a
    clue (find it with search_clue), never guess it. Do NOT use this for
    normal questions about what a Caesar cipher is."""
    out = []
    for ch in text:
        if ch.isalpha() and ch.isascii():
            base = ord("A") if ch.isupper() else ord("a")
            out.append(chr((ord(ch) - base - shift) % 26 + base))
        else:
            out.append(ch)
    return "".join(out)


def check_alibi(suspect: str) -> dict:
    """Return where `suspect` was confirmed to be, and until when.

    Use this when you need to know if a suspect could have been at the
    Cafeteria. Returns place, confirmed_from, confirmed_until (HH:MM) and
    source. Valid names come from case_file.json."""
    case = load_case()
    official = _match_suspect(suspect, case)
    if official is None:
        return {"error": f"Unknown suspect '{suspect}'.",
                "valid_suspects": case["suspects"]}
    return {"suspect": official, **case["alibis"][official]}


def travel_time(place: str) -> dict:
    """Return minutes on foot from `place` to the crime scene (Cafeteria).

    Use this with the place from check_alibi to see how long a suspect
    needs to reach the Cafeteria. Valid places come from case_file.json."""
    case = load_case()
    key = _norm(place)
    for name, minutes in case["travel_minutes_to_scene"].items():
        if _norm(name) == key:
            return {"place": name, "minutes_to_scene": minutes}
    return {"error": f"Unknown place '{place}'.",
            "valid_places": list(case["travel_minutes_to_scene"].keys())}


def add_minutes(time: str, minutes: int) -> str:
    """Add `minutes` to a 24-hour clock `time` ('HH:MM') and return 'HH:MM'.

    Use this for ALL clock arithmetic, e.g. confirmed_until + travel time =
    earliest arrival. Never add times in your head."""
    try:
        t = datetime.strptime(time.strip(), "%H:%M")
    except ValueError:
        return f"Error: '{time}' is not in HH:MM format, e.g. '13:05'."
    return (t + timedelta(minutes=minutes)).strftime("%H:%M")


TOOLS = [search_clue, decode_message, check_alibi, travel_time, add_minutes]