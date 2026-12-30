# Agent Quest: Agent Byte

Agent Byte is an autonomous detective agent that solves "The Case of the Vanished Samosa Tray".
He reads the case file only through tools, remembers the conversation (short-term memory) and
keeps a case notebook on disk (long-term memory).


## How to run

Requires Python 3.10+.

```bash
python -m venv venv
venv\Scripts\activate            # Windows (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

Create a `.env` file (never commit it, it is listed in `.gitignore`):

```
GEMINI_API_KEY=your_key_here
GEMINI_MODEL=your_model_name
```

Run the investigation as separate runs (this is what makes the restart test real):

```bash
python main.py run1     # Level 3, Run 1: investigate, rule out suspects, then quit
python main.py run2     # Level 3, Run 2: new process, "Where did we leave off?"
python main.py final    # Level 4: "Agent Byte, who took the samosa tray? Show your evidence."
python main.py tip      # Level 4: late anonymous tip (add --text "..." for your own tip)
```

Other scripts:

```bash
python test_step4.py                    # Level 1 proof: tool call vs no tool call
python goldfish_test.py none            # Level 2: no memory
python goldfish_test.py window 4        # Level 2: sliding window, N = 4
python test_step1.py ... test_step7.py  # offline tests (no API key needed)
```

To use another case, replace `case_file.json`. No code changes are needed.

## Project structure

| File | Purpose |
|---|---|
| `agent_byte.py` | Gemini client, case loader, `generate()` with retry and backoff (429/500/503) |
| `tools.py` | Level 1 tools: `search_clue`, `decode_message`, `check_alibi`, `travel_time`, bonus `add_minutes` |
| `prompts.py` | System prompt: rules, opportunity rule, trust policy, final report format, memory habits |
| `detective.py` | `Detective` class: agent loop, `MAX_STEPS`, logging, short-term memory |
| `notebook.py` | Long-term memory: `case_notebook.json`, `save_note`, `recall_notes`, `retract_note` |
| `main.py` | Runs for the restart test, final accusation and late tip |
| `logs/` | Evidence logs and notebook snapshots |

## Which LLM and IDE

- LLM: Google Gemini through the `google-genai` SDK (model set in `GEMINI_MODEL`: [WRITE YOUR MODEL NAME]).
- IDE: Visual Studio Code.
- The agent loop is written by hand (automatic function calling is turned off) so every step is logged.

## AI assistance used

I used Claude (Anthropic) as a step-by-step mentor while building this project. I rebuilt the
code module by module and can explain every line, including the tools, the agent loop and the
memory design.

## Trust policy

Sources are ranked by how much the agent may believe them:

1. **Level 1 (highest):** sensor logs, cameras, scanners, physical and forensic evidence.
2. **Level 2:** eyewitnesses and statements.
3. **Level 3 (lowest):** anonymous tips and rumours.

Rules that follow from it:

- A clue that only looks suspicious (for example footprints) is a hypothesis with low confidence
  (about 0.4), never a fact. It is retracted with a reason when stronger evidence arrives.
- A late tip is saved as low-confidence and unverified. A single low-level tip cannot overturn a
  verdict that rests on higher-level evidence. The verdict changes only if higher-level evidence
  supports the tip, and the agent must explain why.

## Memory design

- **Short-term:** sliding window of the last 4 messages (a question and its final answer).
  The three goldfish questions need at most two earlier exchanges, so 4 is the smallest N that
  works. It keeps cost and speed flat, and trades away recall of anything older.
- **Long-term:** `case_notebook.json` on disk. Notes have an id, kind, text, source, confidence,
  status and retract reason. Notes are never deleted, only retracted with a reason (audit trail).

