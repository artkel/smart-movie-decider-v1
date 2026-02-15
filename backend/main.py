from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import services
import database

app = FastAPI()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Database
database.init_db()

class QueryRequest(BaseModel):
    query: str
    page: int = 1

class ActionRequest(BaseModel):
    movie_id: int
    action: str # 'watched' or 'favorite'

@app.post("/api/search")
async def search_movies(request: QueryRequest):
    # 0. Fetch user history
    watched_ids = {a[0] for a in database.get_user_actions("watched")}
    favorite_ids = [a[0] for a in database.get_user_actions("favorite")]
    
    favorite_titles = []
    if favorite_ids:
        favorite_titles = services.get_movie_titles(favorite_ids)
    
    user_history = {"favorites": favorite_titles}

    # 1. AI Parse intent into TMDB filters
    filters = services.parse_user_query(request.query, user_history=user_history)
    if not filters:
        raise HTTPException(status_code=400, detail="AI could not understand the query.")
    
    # 2. Call TMDB Discover
    raw_movies = services.fetch_movies_from_tmdb(filters, page=request.page)
    
    if not raw_movies:
        return {
            "movies": [], 
            "summary": "I couldn't find any movies matching those exact criteria. Try broadening your request!", 
            "page": request.page
        }
    
    # Filter out watched movies
    new_movies = [m for m in raw_movies if m['id'] not in watched_ids]
    
    # Define limit: 3 for first load, 5 for "suggest more"
    limit = 3 if request.page == 1 else 5
    selected_movies = new_movies[:limit]
    
    if not selected_movies and raw_movies:
        # If all movies on this page were watched, try to get more (recursive or just notify)
        return {
            "movies": [],
            "summary": "You've seen all the top matches in this category! Try 'Suggest More' or a different query.",
            "page": request.page
        }

    # 3. Enrich with Extras (Cast, Posters, Trailers)
    enriched_movies = []
    for m in selected_movies:
        extras = services.get_movie_extras(m['id'])
        enriched_movies.append({
            "id": m['id'],
            "title": m['title'],
            "rating": m['vote_average'],
            "release_date": m['release_date'][:4] if m.get('release_date') else "N/A",
            "overview": m['overview'],
            **extras
        })
    
    # 4. Generate AI Reasoning
    summary = services.get_movie_details_with_reasoning(enriched_movies, request.query, user_history=user_history)
    
    return {
        "movies": enriched_movies,
        "summary": summary,
        "page": request.page
    }

@app.post("/api/action")
async def take_action(request: ActionRequest):
    if request.action not in ['watched', 'favorite']:
        raise HTTPException(status_code=400, detail="Invalid action.")
    database.add_user_action(request.movie_id, request.action)
    return {"status": "success"}

@app.get("/api/history")
async def get_history():
    actions = database.get_user_actions()
    return {"actions": [{"movie_id": a[0], "action": a[1]} for a in actions]}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
