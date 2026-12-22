"""Agent Byte - Step 4: the Detective class and the agent loop."""

from google.genai import types

from agent_byte import generate
from prompt import BASE_PROMPT
from tools import TOOLS

MAX_STEPS = 12  # ek sawal par zyada se zyada itne "think-act" chakkar


class Detective:
    def __init__(self, log_path: str | None = None):
        self.tools = {fn.__name__: fn for fn in TOOLS}  # naam -> function
        self.log_path = log_path

    def system_prompt(self) -> str:
        """The rulebook sent with every call (Step 6 will add notebook notes)."""
        return BASE_PROMPT

    def log(self, message: str) -> None:
        """Print a line and also append it to the log file (if any)."""
        print(message)
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(message + "\n")

    def _run_tool(self, call) -> dict:
        """Execute one tool call safely; errors go back to the LLM, not crash."""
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
        contents = [types.Content(role="user", parts=[types.Part(text=question)])]

        for step in range(1, MAX_STEPS + 1):
            response = generate(contents, config)            # THINK
            candidate = (
                response.candidates[0]
                if response is not None and response.candidates
                else None
            )
            if candidate is None or candidate.content is None:
                answer = (
                    response.text
                    if response is not None and response.text
                    else "The model returned no response content."
                )
                self.log(f"[AGENT BYTE] {answer}")
                return answer
            contents.append(candidate.content)  # LLM ka jawab yaad rakho

            calls = response.function_calls if response is not None else None
            if not calls:                                    # tool nahi chahiye = final answer
                answer = response.text or "" if response is not None else ""
                self.log(f"[AGENT BYTE] {answer}")
                return answer

            self.log(f"[step {step}] LLM ne {len(calls)} tool call maangi")
            parts = []
            for c in calls:
                if c.name is None:
                    self.log("  [TOOL] Skipping function call with no name.")
                    continue
                parts.append(types.Part.from_function_response(
                    name=c.name, response=self._run_tool(c)
                ))                                          # ACT + OBSERVE
            contents.append(types.Content(role="user", parts=parts))

        answer = "I ran out of steps before reaching an answer."
        self.log(f"[AGENT BYTE] {answer}")
        return answer