from agent_byte import get_client

for m in get_client().models.list():
    if "generateContent" in (m.supported_actions or []) and m.name:
        print(m.name.replace("models/", ""))