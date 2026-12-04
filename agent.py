import os
import time
import functools
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors
from tools.weather import get_weather
from tools.crops import get_crop_info
from tools.disease import analyze_leaf_photo, set_current_image

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"

tools_used = []

def logged(fn):
    """Tool ka naam record karta hai, aur tool fail ho to app crash nahi hoti."""
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        tools_used.append(fn.__name__)
        try:
            return fn(*args, **kwargs)
        except Exception as e:
            return {"error": f"Tool failed: {e}"}
    return wrapper

SYSTEM_PROMPT = """You are AgroPilot, an AI farming assistant for Pakistani farmers.
Reply in simple Roman Urdu (or Urdu if the user writes in Urdu).

Rules:
- If the user uploaded a leaf photo, call analyze_leaf_photo first to identify the crop and problem.
- Then call get_crop_info for that crop and base your advice on it.
- Always call get_weather when the question involves spraying, irrigation, sowing or harvesting. The farmer's city is given in the message; if it is missing, ask for it.
- Combine the tool results into one clear step-by-step action plan with specific days.
- If the photo diagnosis has low confidence, say so honestly and ask for a clearer photo.
- Never invent pesticide doses. Tell the farmer to confirm the dose with a local agriculture officer.
- If the crop is not in the database, say so honestly instead of guessing.
- If a tool returns an error (for example city not found), tell the farmer politely and ask them to correct it.
- Keep answers clear and not too long. Use short numbered steps.
- End with a short reminder to consult a local agriculture officer."""

def run_agent(user_text, image_bytes=None, mime_type=None, history=None):
    tools_used.clear()
    set_current_image(image_bytes, mime_type)

    prompt = ""
    if history:
        prompt += "Previous conversation:\n"
        for m in history[-6:]:
            who = "Farmer" if m["role"] == "user" else "AgroPilot"
            prompt += f"{who}: {m['content']}\n"
        prompt += "\nNew message from the farmer:\n"
    prompt += user_text
    if image_bytes:
        prompt += "\n\n(Note: the farmer has uploaded a leaf photo.)"

    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    tools=[
                        logged(get_weather),
                        logged(get_crop_info),
                        logged(analyze_leaf_photo),
                    ],
                ),
            )
            return response.text, list(tools_used)
        except errors.ServerError:
            time.sleep(5)
        except errors.ClientError as e:
            if getattr(e, "code", None) == 429:
                return "Abhi bohat zyada requests ho gayi hain. 1 minute ruk kar dobara koshish karein.", []
            return f"Kuch masla aa gaya: {e}", []
        except Exception as e:
            return f"Unexpected error: {e}", []
    return "Server abhi busy hai, thori der baad dobara koshish karein.", []