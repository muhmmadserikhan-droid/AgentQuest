"""Step 1 tests. Run: python test_step1.py"""

import os
import agent_byte as ab
from google.genai import errors


# ---------- Test 1: case file load ----------
case = ab.load_case()
print("Case file keys:", list(case.keys()))


# ---------- Test 2: retry logic (OFFLINE, fake client) ----------
class FakeModels:
    def __init__(self, failures):
        self.failures = failures  # list of error codes jo pehle aayenge
        self.calls = 0

    def generate_content(self, model, contents, config):
        self.calls += 1
        if self.failures:
            code = self.failures.pop(0)
            raise errors.APIError(code, {"error": {"message": "fake", "status": "FAKE"}})
        return "OK-from-fake"


class FakeClient:
    def __init__(self, failures):
        self.models = FakeModels(failures)


ab.time.sleep = lambda s: None  # test tez chalane ke liye sleep band

fake = FakeClient([429, 503])           # 2 dafa fail, phir success
ab.get_client = lambda: fake
assert ab.generate("hi") == "OK-from-fake" and fake.models.calls == 3
print("PASS: 429 aur 503 par retry hua, 3rd call success")

fake = FakeClient([401])                # galat key: retry nahi hona chahiye
ab.get_client = lambda: fake
try:
    ab.generate("hi")
    raise SystemExit("FAIL: 401 par error aana chahiye tha")
except errors.APIError:
    assert fake.models.calls == 1
    print("PASS: 401 par foran error, retry nahi")


# ---------- Test 3: LIVE call (sirf agar key maujood ho) ----------
if os.getenv("GEMINI_API_KEY"):
    import importlib; importlib.reload(ab)
    live_response = ab.generate("Say 'Agent Byte online' in 4 words.")
    print("LIVE:", live_response.text if live_response is not None else "")
else:
    print("SKIP live test: .env me GEMINI_API_KEY nahi hai")