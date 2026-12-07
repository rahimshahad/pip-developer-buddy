"""One bounded investigation. The caller supplies the model transport."""
import json
from pathlib import Path

from tools import CASES, TOOL_DESCRIPTIONS, inspect_case, run_checks

ROOT = Path(__file__).resolve().parent
DEFAULT_TASK = "Investigate this program and explain the most important result to a beginner."
TOOLS = {"inspect_case": inspect_case, "run_checks": run_checks}


class ServiceError(Exception):
    pass


def outcome(check):
    output = check.get("output", "")
    if check.get("exit_code") == 0:
        return "Supplied checks passed"
    if check.get("exit_code") == 1 and any(
        line.startswith("FAILED ") for line in output.splitlines()
    ):
        return "A supplied check failed"
    return "Check results unavailable"


def investigate(case, task, model, decide):
    run = dict(case=case, task=task, model=model, calls=0, trace=[], report=None, error=None)
    if case not in CASES or not isinstance(task, str) or not 0 < len(task.strip()) <= 800:
        run["error"] = "Choose a bundled case and enter a request of 1–800 characters."
        return run
    prompt = (ROOT / "system_prompt.txt").read_text(encoding="utf8")
    observations = {}
    history = [dict(case_id=case, task=task, tools=TOOL_DESCRIPTIONS)]
    for call in range(1, 6):
        run["calls"] = call
        try:
            action = json.loads(decide(prompt, history))
            if not isinstance(action, dict) or action.get("case_id") != case:
                raise ValueError("Use the selected case ID.")
            name = action.get("action")
            if name == "final":
                if observations.keys() != TOOLS.keys():
                    raise ValueError("Collect both tool observations first.")
                rules = observations["inspect_case"]["requirements"]
                if action.get("requirement") not in rules:
                    raise ValueError("Quote one inspected requirement exactly.")
                for key in ("finding", "next_step", "limitation"):
                    if not isinstance(action.get(key), str) or not action[key].strip():
                        raise ValueError("Complete every report field.")
                run["report"] = {key: action[key] for key in
                                 ("requirement", "finding", "next_step", "limitation")}
                break
            if not isinstance(name, str) or name not in TOOLS:
                raise ValueError("Choose a listed action.")
            reason = action.get("reason")
            if not isinstance(reason, str) or not reason.strip():
                raise ValueError("Include a brief reason.")
            if len(run["trace"]) >= 4:
                raise ValueError("Tool budget exhausted. Use the existing observations.")
            try:
                result = TOOLS[name](case)
            except (OSError, RuntimeError):
                run["error"] = f"{name} could not start. Check the app environment and retry."
                break
            entry = dict(action=name, reason=reason, result=result)
            run["trace"].append(entry)
            observations[name] = result
            history.append(entry)
            if name == "run_checks" and outcome(result) == "Check results unavailable":
                run["error"] = "The test runner did not return a usable verdict. See its output below."
                break
        except (ValueError, TypeError) as exc:
            history.append({"controller_feedback": str(exc)[:220]})
        except ServiceError as exc:
            run["error"] = str(exc)
            break
    if not (run["report"] or run["error"]):
        run["error"] = "Pip reached the five-call limit without a valid report. Try a fresh run."
    return run
