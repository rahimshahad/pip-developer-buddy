import json

from google import genai
from google.genai import types

from agent import ServiceError

DEFAULT_MODEL = "gemini-2.5-flash-lite"


def gemini_decider(key, model):
    def decide(prompt, history):
        if not key:
            raise ServiceError("Live model access is unconfigured. The app owner can set GEMINI_API_KEY in server secrets. You can replay a saved run below.")
        try:
            with genai.Client(api_key=key, http_options=types.HttpOptions(timeout=25000)) as client:
                response = client.models.generate_content(
                    model=model, contents=json.dumps(history, ensure_ascii=False),
                    config=types.GenerateContentConfig(system_instruction=prompt,
                        temperature=0.2, response_mime_type="application/json"),
                )
            return response.text or ""
        except Exception as exc:
            code = getattr(exc, "code", None)
            if code == 429:
                raise ServiceError("The model quota is exhausted. Try later or replay a saved run.") from exc
            raise ServiceError("The model service is unavailable. The owner can check the model name, key, and connection. A saved replay is available below.") from exc
    return decide
