"""Agent Byte - Step 7: run the investigation as separate runs (restart tests).

python main.py run1            # Run 1: investigate, rule out suspects, then quit
python main.py run2            # Run 2: fresh start, "Where did we leave off?"
python main.py final           # Level 4: the Grand Accusation
python main.py tip             # Plot twist: late anonymous tip (from case file)
python main.py tip --text "..."  # or your own tip text
"""

import argparse
import os
import shutil
import sys

import notebook
from agent_byte import load_case
from Detective import Detective
from tools import TOOLS

reconfigure = getattr(sys.stdout, "reconfigure", None)
if callable(reconfigure):                         # Windows console par unicode safe
    reconfigure(encoding="utf-8")

LOG_DIR = "logs"
INVESTIGATION_TOOLS = {fn.__name__ for fn in TOOLS}


def new_detective(log_name: str) -> Detective:
    """A brand-new Detective (empty goldfish pad) with a fresh log file."""
    os.makedirs(LOG_DIR, exist_ok=True)
    path = os.path.join(LOG_DIR, log_name)
    if os.path.exists(path):
        os.remove(path)
    return Detective(memory="window", window=4, log_path=path)


def snapshot(name: str) -> None:
    """Copy the notebook into logs/ (for the before/after evidence)."""
    if os.path.exists(notebook.NOTEBOOK_FILE):
        os.makedirs(LOG_DIR, exist_ok=True)
        shutil.copy(notebook.NOTEBOOK_FILE, os.path.join(LOG_DIR, name))


def run1() -> None:
    if os.path.exists(notebook.NOTEBOOK_FILE):          # naya case = khali notebook (purani backup)
        os.makedirs(LOG_DIR, exist_ok=True)
        os.replace(notebook.NOTEBOOK_FILE, os.path.join(LOG_DIR, "notebook_backup.json"))
    bot = new_detective("run1.txt")
    bot.ask("Agent Byte, start the case. Find the theft window and look at the "
            "physical evidence. Save your findings in the notebook.")
    bot.ask("Now check the suspects' alibis one by one. Keep going until at least "
            "three suspects are ruled out, save each one in the notebook, then stop. "
            "Do not name the culprit yet.")
    active = [n for n in notebook.nb_load() if n["status"] == "active"]
    print(f"\nRun 1 finished. Active notes in notebook: {len(active)}. Now close the program.")


def run2() -> list:
    bot = new_detective("run2.txt")
    bot.ask("Where did we leave off?")
    repeated = [t for t in getattr(bot, "tool_log", []) if t in INVESTIGATION_TOOLS]
    if repeated:
        print(f"\nCHECK: Run 2 repeated investigation tools: {repeated}")
    else:
        print("\nPASS: Run 2 answered from the notebook with 0 investigation tool calls.")
    return repeated


def final() -> None:
    snapshot("notebook_before_final.json")
    bot = new_detective("final_report.txt")
    bot.ask("Agent Byte, who took the samosa tray? Show your evidence.")
    snapshot("notebook_after_final.json")
    retracted = [n for n in notebook.nb_load() if n["status"] == "retracted"]
    print(f"\nRetracted notes so far: {len(retracted)}")


def tip(text: str | None = None) -> None:
    if text is None:
        late = load_case()["late_clues"][0]
        text = f'{late["text"]} (source: {late["source"]}, claimed reliability: {late["reliability"]})'
    bot = new_detective("tip.txt")
    bot.ask("A late clue has just arrived: " + text + "\nFollow your trust policy: save it in "
            "the notebook as low-confidence and unverified, compare it with the evidence "
            "already on file, and tell me whether your verdict stays or changes, and why.")
    snapshot("notebook_after_tip.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent Byte investigation runs")
    parser.add_argument("mode", choices=["run1", "run2", "final", "tip"])
    parser.add_argument("--text", help="custom tip text (tip mode only)")
    args = parser.parse_args()
    {"run1": run1, "run2": run2, "final": final}.get(args.mode, lambda: tip(args.text))()