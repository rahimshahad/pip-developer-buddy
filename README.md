# Pip | Python test coach

Choose a classroom example and click **Run my buddy**. Expand the two tool calls to inspect the evidence. **Replay a saved run** opens an earlier calculator investigation without contacting a provider.

## Run locally
Use Python 3.12 and install the pinned dependencies.

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Host
Deploy this repository on Streamlit Community Cloud using branch main, entrypoint app.py and Python 3.12. In the host's Secrets settings, set GEMINI_API_KEY to a key for an eligible free-tier project. The default model is gemini-2.5-flash-lite. Set GEMINI_MODEL if the project uses a different eligible model. Keep billing disabled. Visitors never supply a key. Make the app public and check a fresh investigation and Reset while signed out.

## Investigation
agent.py validates every action and dispatches only inspect_case and run_checks from the starter. The model receives the accumulated results before writing its report. Each run allows up to five model calls and four tool executions. Exit status and output come from pytest. The sample programs and tests are the original classroom files.

saved_run.json records an interactive Codex (GPT-6) verification of the same controller and real tools. The live host uses Gemini. Opening the saved recording cannot create a new result.
