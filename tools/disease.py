import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types, errors

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODEL = "gemini-3.5-flash-lite"

# Yahan user ki upload ki hui photo temporarily rakhi jati hai
current_image = {"bytes": None, "mime": None}

def set_current_image(image_bytes, mime_type):
    current_image["bytes"] = image_bytes
    current_image["mime"] = mime_type

def analyze_leaf_photo() -> dict:
    """Look at the crop leaf photo uploaded by the farmer and identify the
    crop and the likely disease or pest problem. Use this whenever the user
    has uploaded a photo. It takes no arguments.
    """
    if current_image["bytes"] is None:
        return {"error": "Farmer ne koi photo upload nahi ki."}

    prompt = (
        "You are a plant pathologist. Look at this crop leaf photo. "
        "Tell me: 1) which crop it most likely is, 2) the most likely disease "
        "or pest problem, 3) visible symptoms you can see, 4) your confidence "
        "(low, medium or high). If the photo is unclear or not a plant, say so "
        "honestly. Keep the answer short."
    )

    for attempt in range(5):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=[
                    types.Part.from_bytes(
                        data=current_image["bytes"],
                        mime_type=current_image["mime"],
                    ),
                    prompt,
                ],
            )
            return {"diagnosis": response.text}
        except errors.ServerError:
            time.sleep(5)
    return {"error": "Server busy hai, photo analyze nahi ho saki."}