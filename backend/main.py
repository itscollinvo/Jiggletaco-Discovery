import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from spotipy import Spotify
from spotipy.oauth2 import SpotifyOAuth
from pydantic import BaseModel
from dotenv import load_dotenv
from model import get_discovery_recommendations

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:3000", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RecommendationRequest(BaseModel):
    playlist_url: str
    access_token: str

class ExportRequest(BaseModel):
    access_token: str
    track_ids: list[str]
    playlist_name: str = "Jiggletaco Discovery Mix"

CLIENT_ID = os.getenv("SPOTIPY_CLIENT_ID")
CLIENT_SECRET = os.getenv("SPOTIPY_CLIENT_SECRET")
REDIRECT_URI = os.getenv("SPOTIPY_REDIRECT_URI")
SCOPE = "user-top-read playlist-read-private playlist-modify-public playlist-modify-private"

sp_oauth = SpotifyOAuth(client_id=CLIENT_ID, client_secret=CLIENT_SECRET, redirect_uri=REDIRECT_URI, scope=SCOPE)

@app.get("/login")
async def login():
    return RedirectResponse(sp_oauth.get_authorize_url())

@app.get("/callback")
async def callback(request: Request):
    code = request.query_params.get("code")
    token_info = sp_oauth.get_access_token(code, as_dict=True)
    # Send user back to frontend with token in URL
    return RedirectResponse(f"http://127.0.0.1:3000/?access_token={token_info['access_token']}")

@app.post("/recommend")
async def recommend(data: RecommendationRequest):
    try:
        sp = Spotify(auth=data.access_token)
        playlist_id = data.playlist_url.split("/")[-1].split("?")[0]
        results = sp.playlist_tracks(playlist_id, fields="items(track(id))", limit=10)
        user_track_ids = [item['track']['id'] for item in results['items'] if item['track']]
        recommendations = get_discovery_recommendations(sp, user_track_ids)
        return {"recommendations": recommendations}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/export")
async def export_playlist(data: ExportRequest):
    try:
        sp = Spotify(auth=data.access_token)
        user_id = sp.current_user()["id"]
        new_pl = sp.user_playlist_create(user_id, name=data.playlist_name, public=True)
        sp.playlist_add_items(new_pl["id"], data.track_ids)
        return {"status": "success", "url": new_pl["external_urls"]["spotify"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)