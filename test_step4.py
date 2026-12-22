"""Step 4 tests. Run: python test_step4.py"""

import os
from google.genai import types
import Detective as d


# ---------- Test 1 (OFFLINE): loop ko ek scripted "fake LLM" se chalao ----------
def call_resp(name, args):
    part = types.Part(function_call=types.FunctionCall(name=name, args=args))
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=[part]))])

def text_resp(text):
    return types.GenerateContentResponse(
        candidates=[types.Candidate(content=types.Content(role="model", parts=[types.Part(text=text)]))])

script = [call_resp("search_clue", {"keyword": "note"}),
          call_resp("decode_message", {"text": "FUXPEV OHDG WR D TXLHW SODFH", "shift": 3}),
          text_resp("CRUMBS LEAD TO A QUIET PLACE")]
d.generate = lambda contents, config: script.pop(0)     # asli Gemini ki jagah fake

bot = d.Detective()
answer = bot.ask("What does the secret note say?")
assert answer == "CRUMBS LEAD TO A QUIET PLACE" and not script
print("PASS: loop ne 2 tool calls chalayin phir final answer diya\n")

# bad tool name se crash nahi hona chahiye
script = [call_resp("fly_to_moon", {}), text_resp("ok")]
assert d.Detective().ask("test") == "ok"
print("PASS: unknown tool par crash nahi\n")

# infinite loop se bachaav
d.MAX_STEPS = 3
script = [call_resp("search_clue", {"keyword": "x"}) for _ in range(10)]
assert "ran out of steps" in d.Detective().ask("loop forever")
print("PASS: MAX_STEPS ne loop rok diya\n")


# ---------- Test 2 (LIVE): Level 1 checkpoint proof ----------
if os.getenv("GEMINI_API_KEY"):
    import importlib, agent_byte
    importlib.reload(agent_byte); importlib.reload(d)
    os.makedirs("logs", exist_ok=True)
    bot = d.Detective(log_path="logs/level1_proof.txt")
    bot.ask("What does the secret note say?")    # tool call hona chahiye
    bot.ask("What is a Caesar cipher?")          # koi tool call NAHI honi chahiye
    print("\nLog saved: logs/level1_proof.txt")
else:
    print("SKIP live test: .env me GEMINI_API_KEY nahi hai")