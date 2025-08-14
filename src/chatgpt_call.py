import os
import json
from openai import OpenAI

class MovieExtractor:
    """
    A client to extract movie titles from OCR text using OpenAI's ChatGPT.
    Usage:
        extractor = MovieExtractor(api_key="YOUR_KEY", model="gpt-4o")
        result = extractor.extract(ocr_texts)
    """
    def __init__(self, api_key: str = None, model: str = "gpt-4o", temperature: float = 0.0):
        # Initialize API client
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("An OpenAI API key must be provided or set in OPENAI_API_KEY environment variable.")
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.temperature = temperature

    def extract(self, ocr_texts: list[str]) -> dict:
        """
        Sends OCR results to ChatGPT and returns a dict:
        { "movies": [ "Title1", "Title2", ... ] }
        """
        # Build prompts
        system_prompt = (
            "Extract all the possible movie titles from this dataset. "
            "Return ONLY a JSON object with a single key 'movies' whose value is an array of clean movie titles. "
        )
        user_prompt = f"Here are OCR texts:\n{ocr_texts}\n\nExtract the movie titles."  

        # Call ChatGPT
        resp = self.client.responses.create(
            model=self.model,
            instructions=system_prompt,
            input=user_prompt,
            temperature=self.temperature
        )

        # Parse JSON
        content = resp.output_text
        try:
            result = json.loads(content)
        except json.JSONDecodeError:
            # Fallback: parse lines
            titles = [line.strip('- ').strip() for line in content.splitlines() if line.strip()]
            result = {"movies": titles}
        return result


# Example usage in main.py
if __name__ == "__main__":
    from movie_extractor import MovieExtractor

    # Sample OCR data
    ocr_samples = [
        "GOLOMEMBER",
        "AUSTIN POWERS",
        "WIDESCREEN",
        "THE PIANIST",
        "8",
        "AROMAN POLANSKI FILM",
        "notebook",
        "From",
        "the best selling novel by Nicholas Sparks",
        "aboutTime",
        "12",
        "15",
        "MAD MAX",
        "STAR WARS",
        "REVENGE OF THE SITH",
        "saving",
        "private",
        "ryan",
        "5",
        "planetearth",
        "B",
        "B",
        "re",
        "see",
        "asyou",
        "B",
        "THE BLUE PLANET",
        "B",
        "a natural history of the oceans"
    ]

    extractor = MovieExtractor()
    movies = extractor.extract(ocr_samples)
    print(movies)  # -> {"movies": ["Inception", "The Godfather", "Parasite", "Avatar"]}
