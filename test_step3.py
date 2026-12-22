"""Step 3 tests. Run: python test_step3.py"""

from agent_byte import load_case
from prompt import BASE_PROMPT
from tools import TOOLS

# 1) Prompt me har zaroori hissa hai?
for part in ["RULES", "OPPORTUNITY RULE", "TRUST POLICY",
             "FINAL REPORT FORMAT", "Verdict", "Trail", "Doubts", "Could do it?"]:
    assert part in BASE_PROMPT, f"missing: {part}"

# 2) Jo tools prompt me naam se aaye, wo sach me maujood hain?
tool_names = {t.__name__ for t in TOOLS}
for name in ["search_clue", "check_alibi", "travel_time", "add_minutes"]:
    assert name in BASE_PROMPT and name in tool_names, name

# 3) Hard-coding check: prompt me koi suspect ya jagah ka naam NAHI hona chahiye
case = load_case()
secrets = case["suspects"] + list(case["travel_minutes_to_scene"].keys())
leaks = [s for s in secrets if s.lower() in BASE_PROMPT.lower()]
assert not leaks, f"hard-coded names in prompt: {leaks}"

print(f"Prompt length: {len(BASE_PROMPT)} characters")
print("ALL PASS")