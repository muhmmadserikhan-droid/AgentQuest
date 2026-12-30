"""Agent Byte - Steps 4-5: the Detective class, agent loop and short-term memory."""

from google.genai import types

from agent_byte import generate
from notebook import MEMORY_TOOLS, nb_load
from prompt import BASE_PROMPT, MEMORY_RULES
from tools import TOOLS

MAX_STEPS = 12  # ek sawal par zyada se zyada itne "think-act" chakkar


class Detective:
    def __init__(self, memory: str = "none", window: int = 4,
                 log_path: str | None = None):
        assert memory in ("none", "full", "window"), "memory: none | full | window"
        self.tools = {fn.__name__: fn for fn in TOOLS + MEMORY_TOOLS}   # naam -> function
        self.memory = memory      # none = goldfish, full = sab kuch, window = aakhri N
        self.window = window      # N = kitne aakhri MESSAGES yaad rakhne hain
        self.history = []         # goldfish pad: user/assistant messages
        self.tool_log = []  
        self.log_path = log_path

    def _past(self) -> list:
        """Which old messages should be sent to the LLM along with the new question?"""
        if self.memory == "none":
            return []
        if self.memory == "full":
            return list(self.history)
        past = self.history[-self.window:]            # sirf aakhri N messages
        while past and past[0].role != "user":        # pehla message hamesha user ka ho
            past = past[1:]
        return past

    def _remember(self, question: str, answer: str) -> None:
        """Save this question and the final answer on the goldfish pad."""
        self.history.append(types.Content(role="user", parts=[types.Part(text=question)]))
        self.history.append(types.Content(role="model", parts=[types.Part(text=answer)]))

    def _notebook_section(self) -> str:
        """Active notes from disk, formatted for the prompt (habit 1: load on startup)."""
        active = [n for n in nb_load() if n["status"] == "active"]
        if not active:
            return "CASE NOTEBOOK (active notes)\n(empty - no notes yet)\n"
        lines = [f"#{n['id']} [{n['kind']}] {n['text']} "
                 f"(source: {n['source']}, confidence {n['confidence']})" for n in active]
        return "CASE NOTEBOOK (active notes)\n" + "\n".join(lines) + "\n"

    def system_prompt(self) -> str:
        """Rulebook + memory habits + the notebook as it is right now."""
        return BASE_PROMPT + "\n" + MEMORY_RULES + "\n" + self._notebook_section()

    def log(self, message: str) -> None:
        """Print a line and also append it to the log file (if any)."""
        print(message)
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(message + "\n")

    def _run_tool(self, call) -> dict:
        """Execute one tool call safely; errors go back to the LLM, not crash."""
        self.tool_log.append(call.name)
        fn = self.tools.get(call.name)
        args = dict(call.args or {})
        if fn is None:
            result = {"error": f"No tool named '{call.name}'.",
                      "valid_tools": list(self.tools)}
        else:
            try:
                result = fn(**args)
            except Exception as e:  # galat arguments etc.
                result = {"error": f"{type(e).__name__}: {e}"}
        self.log(f"  [TOOL] {call.name}({args}) -> {result}")
        return {"result": result}

    def ask(self, question: str) -> str:
        """Run the agent loop: think -> act (tools) -> observe -> repeat -> answer."""
        self.log(f"\n[USER] {question}")
        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt(),
            tools=list(self.tools.values()),
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        )
        contents = self._past() + [types.Content(role="user", parts=[types.Part(text=question)])]

        for step in range(1, MAX_STEPS + 1):
            response = generate(contents, config)            # THINK
            candidates = getattr(response, "candidates", None) or []
            candidate = candidates[0] if candidates else None
            if candidate is None or candidate.content is None:
                answer = getattr(response, "text", None) or "I couldn't generate a response."
                self.log(f"[AGENT BYTE] {answer}")
                self._remember(question, answer)
                return answer
            contents.append(candidate.content)  # LLM ka jawab yaad rakho

            calls = getattr(response, "function_calls", None) or []
            if not calls:                                    # tool nahi chahiye = final answer
                answer = getattr(response, "text", None) or ""
                self.log(f"[AGENT BYTE] {answer}")
                self._remember(question, answer)
                return answer

            self.log(f"[step {step}] LLM ne {len(calls)} tool call maangi")
            parts = [types.Part.from_function_response(name=c.name, response=self._run_tool(c))
                     for c in calls]                         # ACT + OBSERVE
            contents.append(types.Content(role="user", parts=parts))

        answer = "I ran out of steps before reaching an answer."
        self.log(f"[AGENT BYTE] {answer}")
        self._remember(question, answer)
        return answer