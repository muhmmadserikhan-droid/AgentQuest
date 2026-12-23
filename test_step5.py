"""Step 5 tests (offline). Run: python test_step5.py"""

from google.genai import types
import Detective as d

seen = []   # har generate() call me LLM ko kitne messages gaye


def fake_generate(contents, config):
    seen.append(len(contents))
    return types.GenerateContentResponse(candidates=[types.Candidate(
        content=types.Content(role="model", parts=[types.Part(text="reply")]))])

d.generate = fake_generate


def run(memory, window=4, turns=4):
    seen.clear()
    bot = d.Detective(memory=memory, window=window)
    for i in range(turns):
        bot.ask(f"question {i+1}")
    return list(seen)


# Har turn par LLM ko kitne messages mile (naya sawal mila kar)
print("none  :", run("none"))
print("full  :", run("full"))
print("window:", run("window", window=4))
print("odd N :", run("window", window=3))

assert run("none") == [1, 1, 1, 1]                 # goldfish: hamesha 1
assert run("full") == [1, 3, 5, 7]                 # har turn 2 messages barhte hain
assert run("window", window=4) == [1, 3, 5, 5]     # 4 purane + 1 naya = 5 par ruk gaya
assert run("window", window=3) == [1, 3, 3, 3]     # toota hua pair hata diya (user se shuru)
print("ALL PASS")