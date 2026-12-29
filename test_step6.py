"""Step 6 tests (offline). Run: python test_step6.py"""

import os
import tempfile

from google.genai import types

import notebook as nb
import Detective as d

tmp = tempfile.mkdtemp()
nb.NOTEBOOK_FILE = os.path.join(tmp, "case_notebook.json")   # asli notebook ko haath nahi lagate

# --- save ---
assert nb.nb_load() == []
r1 = nb.save_note("suspect_status", "Chef ruled out: in Kitchen until 13:35", "Steam camera", 0.95)
r2 = nb.save_note("hypothesis", "Muddy footprints point to the garden", "Forensic swab", 0.4)
assert r1["note"]["id"] == 1 and r2["note"]["id"] == 2
print("PASS: notes save hue, ids 1 aur 2")

# --- bad input ---
assert "valid_kinds" in nb.save_note("gossip", "x", "y", 0.5)
assert "error" in nb.save_note("clue", "x", "y", 1.5)
assert "error" in nb.save_note("clue", "   ", "y", 0.5)
assert nb.save_note("hypothesis", "Muddy footprints point to the garden", "Forensic swab", 0.4)["saved"] is False
print("PASS: bura kind/confidence/khali text/duplicate sab handle")

# --- recall ---
assert nb.recall_notes()["count"] == 2
assert nb.recall_notes(kind="hypothesis")["count"] == 1
assert nb.recall_notes(keyword="kitchen")["count"] == 1
print("PASS: recall kind aur keyword se chalta hai")

# --- retract: audit trail, delete nahi ---
assert "error" in nb.retract_note(2, "  ")
assert "active_ids" in nb.retract_note(99, "why")
r = nb.retract_note(2, "Gardener alibi confirmed by sprinkler log")
assert r["note"]["status"] == "retracted"
assert len(nb.nb_load()) == 2                                  # note file me ab bhi maujood
assert nb.recall_notes()["count"] == 1                         # default: sirf active
assert nb.recall_notes(include_retracted=True)["count"] == 2   # audit trail dikhta hai
assert "error" in nb.retract_note(2, "again")
print("PASS: retract ne note delete nahi kiya, sirf status badla\n")

# --- restart: naya Detective purane notes disk se parhta hai ---
fresh = d.Detective()
prompt = fresh.system_prompt()
assert "Chef ruled out" in prompt and "point to the garden" not in prompt   # retracted prompt me nahi
assert "MEMORY HABITS" in prompt and "CASE NOTEBOOK" in prompt
print("PASS: restart ke baad notebook prompt me load hua (retracted wala nahi)")

# --- tools registered + Gemini schema ban sakti hai (default arguments ke saath) ---
for name in ["save_note", "recall_notes", "retract_note"]:
    assert name in fresh.tools
    fd = types.FunctionDeclaration.from_callable_with_api_option(callable=fresh.tools[name])
    assert fd.name == name
print("PASS: teeno memory tools registered, schema theek")

# --- loop ke andar save_note chalana (fake LLM) ---
def call_resp(name, args):
    p = types.Part(function_call=types.FunctionCall(name=name, args=args))
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=[p]))])

def text_resp(t):
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=[types.Part(text=t)]))])

script = [call_resp("save_note", {"kind": "clue", "text": "CCTV froze at 13:00", "source": "CCTV", "confidence": 0.95}),
          text_resp("Saved.")]
d.generate = lambda contents, config: script.pop(0)
d.Detective().ask("note it down")
assert any("CCTV froze" in n["text"] for n in nb.nb_load())
print("PASS: agent loop se save_note disk par likha gaya")
print("ALL PASS")