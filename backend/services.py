import os
import json
import requests
import google.generativeai as genai
from dotenv import load_dotenv

# Load root .env
load_dotenv(os.path.join(os.path.dirname(__file__), "../../.env"))

TMDB_API_READ_ACCESS_TOKEN = os.getenv("TMDB_API_READ_ACCESS_TOKEN")
# Try both names for Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

model = None
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
else:
    print("WARNING: GEMINI_API_KEY or GOOGLE_API_KEY not found in .env")

# TMDB Genre IDs
GENRES = {
    "action": 28, "adventure": 12, "animation": 16, "comedy": 35,
    "crime": 80, "documentary": 99, "drama": 18, "family": 10751,
    "fantasy": 14, "history": 36, "horror": 27, "music": 10402,
    "mystery": 96, "romance": 10749, "science fiction": 878,
    "tv movie": 10770, "thriller": 53, "war": 10752, "western": 37
}

def parse_user_query(query: str, user_history: dict = None):
    """Uses Gemini to translate natural language into TMDB filters."""
    history_context = ""
    if user_history and user_history.get("favorites"):
        history_context = f"\nThe user has previously favorited these movies: {', '.join(user_history['favorites'])}. Use this to understand their taste/vibe preferences."

    prompt = f"""
    You are a movie expert AI. Translate the user query into structured TMDB search filters.
    Return ONLY a JSON object.
    {history_context}
    
    User Query: "{query}"
    
    Available Genres: {list(GENRES.keys())}
    
    The JSON should follow this structure (use null if not mentioned):
    {{
        "with_genres": [list of genre IDs],
        "primary_release_date_gte": "YYYY-MM-DD",
        "primary_release_date_lte": "YYYY-MM-DD",
        "vote_average_gte": number,
        "with_keywords": ["keyword1", "keyword2"]
    }}
    
    For "vintage" or "prior to 1980s", use lte="1979-12-31".
    For "90s", use gte="1990-01-01" and lte="1999-12-31".
    """
    
    if not model:
        print("Error: Gemini model not initialized.")
        return None
        
    try:
        response = model.generate_content(prompt)
        # Clean response if it contains markdown
        text = response.text.strip().replace("```json", "").replace("```", "")
        return json.loads(text)
    except Exception as e:
        print(f"Gemini Parsing Error: {e}")
        return None

def get_movie_details_with_reasoning(movies: list, user_query: str, user_history: dict = None):
    """Generates a summary of why these movies were picked, considering user history."""
    movie_info = "\n".join([f"- {m['title']}: {m['overview']}" for m in movies])
    
    history_context = ""
    if user_history and user_history.get("favorites"):
        history_context = f"\nThe user has these movies in their favorites: {', '.join(user_history['favorites'])}. If relevant, mention how the suggestions connect to their existing taste."

    prompt = f"""
    Based on the user's request: "{user_query}"
    {history_context}
    
    I found these movies:
    {movie_info}
    
    Write a short, friendly summary (2-3 sentences) explaining why these represent a perfect match for the user's specific context.
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        print(f"Gemini Reasoning Error: {e}")
        return "Enjoy your movie night!"

def fetch_movies_from_tmdb(filters: dict, page: int = 1):
    """Calls TMDB Discover API with extracted filters."""
    url = "https://api.themoviedb.org/3/discover/movie"
    
    params = {
        "include_adult": "false",
        "include_video": "false",
        "language": "en-US",
        "page": str(page),
        "sort_by": "popularity.desc",
        "vote_count.gte": 100 # Quality threshold
    }
    
    if filters.get("with_genres"):
        params["with_genres"] = ",".join(map(str, filters["with_genres"]))
    if filters.get("primary_release_date_gte"):
        params["primary_release_date.gte"] = filters["primary_release_date_gte"]
    if filters.get("primary_release_date_lte"):
        params["primary_release_date.lte"] = filters["primary_release_date_lte"]
    if filters.get("vote_average_gte"):
        params["vote_average.gte"] = str(filters["vote_average_gte"])

    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {TMDB_API_READ_ACCESS_TOKEN}"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        results = response.json().get("results", [])
        return results
    except Exception as e:
        print(f"TMDB Fetch Error: {e}")
        return []

def get_movie_extras(movie_id: int):
    """Fetches posters, trailers, and cast for a specific movie."""
    url = f"https://api.themoviedb.org/3/movie/{movie_id}"
    params = {
        "append_to_response": "videos,credits",
        "language": "en-US"
    }
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {TMDB_API_READ_ACCESS_TOKEN}"
    }
    
    try:
        response = requests.get(url, params=params, headers=headers)
        response.raise_for_status()
        data = response.json()
        
        # Extract YouTube trailer
        videos = data.get("videos", {}).get("results", [])
        trailer_key = next((v["key"] for v in videos if v["type"] == "Trailer" and v["site"] == "YouTube"), None)
        trailer_url = f"https://www.youtube.com/watch?v={trailer_key}" if trailer_key else None
        
        # Extract top 4 cast
        cast = data.get("credits", {}).get("cast", [])[:4]
        cast_list = [{"name": c["name"], "profile_path": c.get("profile_path")} for c in cast]
        
        return {
            "trailer_url": trailer_url,
            "cast": cast_list,
            "poster_url": f"https://image.tmdb.org/t/p/w500{data.get('poster_path')}" if data.get('poster_path') else None
        }
    except Exception as e:
        print(f"TMDB Details Error: {e}")
        return {"trailer_url": None, "cast": [], "poster_url": None}

def get_movie_titles(movie_ids: list):
    """Fetches titles for a list of movie IDs."""
    titles = []
    headers = {
        "accept": "application/json",
        "Authorization": f"Bearer {TMDB_API_READ_ACCESS_TOKEN}"
    }
    for movie_id in movie_ids:
        try:
            url = f"https://api.themoviedb.org/3/movie/{movie_id}"
            response = requests.get(url, headers=headers)
            if response.status_code == 200:
                titles.append(response.json().get("title"))
        except:
            continue
    return titles
