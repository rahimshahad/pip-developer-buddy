import json
import os

import streamlit as st

from agent import CASES, DEFAULT_TASK, ROOT, investigate, outcome
from provider import DEFAULT_MODEL, gemini_decider

st.set_page_config(page_title="Pip · Python test coach", page_icon="🔎", layout="centered")


def config(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


def clear_result():
    st.session_state.pop("view", None)


def reset():
    st.session_state.case = "calculator"
    st.session_state.task = DEFAULT_TASK
    clear_result()


def show_run(run, replay):
    st.divider()
    st.subheader("Saved replay" if replay else "Live investigation")
    st.caption(f"{run['case']}  ·  {run['model']}  ·  {run['calls']} model decisions")
    if replay:
        st.info("Recorded earlier. Opening this replay makes no model calls and runs no tests.")
    st.write("**Request**", run["task"])
    if run["error"]:
        st.warning(run["error"])
    check = None
    for i, step in enumerate(run["trace"]):
        result = step["result"]
        with st.expander(f"{i+1}. {step['action']}({run['case']})"):
            st.write(step["reason"])
            if step["action"] == "inspect_case":
                st.markdown("**Written requirements**")
                for rule in result["requirements"]:
                    st.write("• " + rule)
                st.code(result["source_code"], language="python")
                st.caption("Supplied tests")
                st.code(result["test_code"], language="python")
            else:
                check = result
                st.code(result.get("command", "Runner timed out"), language="text")
                st.caption(f"Exit status · {result.get('exit_code', result['status'])}")
                st.code(result["output"], language="text")
            following = run["trace"][i+1:i+2]
            st.write("**Next**", following[0]["reason"] if following else
                     run["report"]["finding"] if run["report"] else run["error"])
    if report := run["report"]:
        st.subheader(outcome(check))
        st.caption("Written requirement")
        st.write(report["requirement"])
        lines = check["output"].strip().splitlines()
        excerpt = [line for line in lines if line.lstrip().startswith(("E ", "FAILED "))]
        st.code("\n".join(excerpt[:3] + lines[-1:]), language="text")
        st.write(report["finding"])
        st.markdown("**Suggested next step**")
        st.write(report["next_step"])
        st.markdown("**What these checks leave open**")
        st.write(report["limitation"])
        st.download_button("Save this investigation", json.dumps(run, indent=2),
                           file_name=f"{run['case']}-run.json", mime="application/json")


st.markdown("""<style>
.stApp {background: #f7f6f0}
.block-container {padding-top:3.5rem;max-width:55rem}
h1,h2,h3 {letter-spacing:-.035em}
.coach {display:inline-block;border-left:4px solid #ef9964;padding-left:.7rem;
font:600 .83rem monospace;letter-spacing:.08em;color:#226051}
</style><div class="coach">PIP / PYTHON TEST COACH</div>""", unsafe_allow_html=True)
st.title("Investigate a program")
st.write("Pip reads a small Python program and runs its classroom tests. Follow the evidence to see what worked, what failed, and what to try next.")
with st.container(border=True):
    case = st.selectbox("Classroom example", list(CASES), key="case",
                        format_func=lambda s: s.replace("_", " ").title(), on_change=clear_result)
    task = st.text_area("What should Pip investigate?", value=DEFAULT_TASK, key="task",
                        max_chars=800, on_change=clear_result)
    buttons = st.columns([2, 1, 2])
    start = buttons[0].button("Run my buddy", type="primary", use_container_width=True)
    buttons[1].button("Reset", on_click=reset, use_container_width=True)
if start:
    clear_result()
    model = config("GEMINI_MODEL", DEFAULT_MODEL)
    with st.spinner("Pip is investigating…"):
        st.session_state.view = (investigate(case, task, model,
                                  gemini_decider(config("GEMINI_API_KEY"), model)), False)

if st.button("Replay a saved run", help="Open a recorded calculator investigation."):
    st.session_state.view = (json.loads((ROOT / "saved_run.json").read_text(encoding="utf8")), True)

if "view" in st.session_state:
    show_run(*st.session_state.view)
