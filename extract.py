
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import ValidationError

from schema import Extracted


# Find project files
BASE_DIR = Path(__file__).resolve().parent

# Load API key and model settings
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = os.getenv("GEMINI_MODEL", "gemini-3.6-flash")

# Read extraction instructions
PROMPT_FILE = BASE_DIR / "prompts" / "extract.txt"


def extract_information(user_text):

    # Handle empty input without calling Gemini
    if not user_text.strip():
        return Extracted()

    if not API_KEY:
        raise ValueError("GEMINI_API_KEY is missing from .env")

    # Read the prompt
    prompt = PROMPT_FILE.read_text(encoding="utf-8")

    # Create Gemini client
    client = genai.Client(api_key=API_KEY)

    # Initial user input
    contents = f"Extract information from this input:\n{user_text}"

    # Try up to 3 times
    for attempt in range(3):

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=prompt,
                    response_mime_type="application/json",
                    response_schema=Extracted,
                ),
            )

            # Validate Gemini's JSON using Pydantic
            result = Extracted.model_validate_json(response.text)

            return result

        except (ValidationError, ValueError) as error:

            print(
                f"Attempt {attempt + 1} failed: {error}",
                file=sys.stderr
            )

            # Send the validation error back to Gemini
            contents = (
                f"Original input:\n{user_text}\n\n"
                f"Your previous response failed validation.\n"
                f"Validation error:\n{error}\n\n"
                f"Please correct your response and return valid JSON."
            )

    raise ValueError("Gemini failed validation after 3 attempts")



def main():

    # Get text from command line
    if len(sys.argv) < 2:
        user_text = ""
    else:
        user_text = " ".join(sys.argv[1:])

    try:
        result = extract_information(user_text)

        # Print only clean JSON to standard output
        print(result.model_dump_json(indent=2))

    except Exception as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

