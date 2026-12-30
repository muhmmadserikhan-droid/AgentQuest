"""Step 7 tests (offline, fake LLM). Run: python test_step7.py"""

import os
import tempfile

from google.genai import types

import Detective as d
import main
import notebook as nb

tmp = tempfile.mkdtemp()
nb.NOTEBOOK_FILE = os.path.join(tmp, "case_notebook.json")
main.LOG_DIR = os.path.join(tmp, "logs")

seen = []     # LLM ko jo sawal gaye


def fake_generate(contents, config):
    seen.append(contents[-1].parts[0].text)
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=[types.Part(text="ok")]))])

d.generate = fake_generate

# Run 1: purani notebook backup hoti hai, naye logs bante hain
nb.save_note("clue", "old note", "x", 0.5)
main.run1()
assert os.path.exists(os.path.join(main.LOG_DIR, "notebook_backup.json"))
assert not os.path.exists(nb.NOTEBOOK_FILE)
assert os.path.exists(os.path.join(main.LOG_DIR, "run1.txt"))
print("PASS: run1 ne purani notebook backup ki, naya log banaya")

# Run 2: sirf notebook se jawab (fake LLM koi tool nahi chalata)
nb.save_note("suspect_status", "Chef ruled out", "Steam camera", 0.95)
assert main.run2() == []
print("PASS: run2 me 0 investigation tool calls")

# Final: before/after snapshots
main.final()
for f in ["notebook_before_final.json", "notebook_after_final.json", "final_report.txt"]:
    assert os.path.exists(os.path.join(main.LOG_DIR, f)), f
assert seen[-1] == "Agent Byte, who took the samosa tray? Show your evidence."
print("PASS: final ne exact ek line wala sawal pucha aur before/after notebook save ki")

# Tip: case file ki late_clue ya custom text prompt me jati hai
main.tip()
assert "anonymous" in seen[-1].lower() and "unverified" in seen[-1]
main.tip("Somebody saw a unicorn")
assert "unicorn" in seen[-1]
assert os.path.exists(os.path.join(main.LOG_DIR, "notebook_after_tip.json"))
print("PASS: tip (file se aur --text se) kaam karta hai")
print("ALL PASS")