import os
import time
import psycopg2
import redis
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Tibetan AI Music Engine")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- DATABASE RETRY LOGIC ---
def get_db_connection():
    while True:
        try:
            
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST', 'db'),
                database=os.getenv('DB_NAME', 'tibetan_ai'), 
                user=os.getenv('DB_USER', 'tibetan'),
                password=os.getenv('DB_PASSWORD', 'devpassword')
            )
            print("✅ FastAPI: Connected to Tibetan AI Database")
            return conn
        except Exception as e:
            print(f"⏳ FastAPI: Connection failed ({e}). Retrying in 2s...")
            time.sleep(2)

# Global connection for simple GET requests
db_conn = get_db_connection()

# Redis Setup
redis_url = os.getenv('REDIS_URL', 'redis://tibetan_redis:6379/0')
cache = redis.from_url(redis_url, decode_responses=True)

@app.get("/")
def home():
    return {
        "status": "Tibetan AI Engine Online",
        "port": 8001,
        "database": "Connected"
    }

@app.get("/library")
def get_library():
    """Returns all songs for the frontend."""
    # We create a new cursor for every request to avoid 'zombie' connection issues
    try:
        cursor = db_conn.cursor()
        cursor.execute("SELECT id, title, genre, prompt FROM songs ORDER BY id DESC")
        rows = cursor.fetchall()
        cursor.close()

        songs = []
        for row in rows:
            songs.append({
                "id": row[0],
                "title": row[1],
                "genre": row[2],
                "prompt": row[3],
                "play_url": f"http://localhost:8001/play/{row[0]}"
            })
        return {"library": songs}
    except Exception as e:
        print(f"❌ Library Error: {e}")
        raise HTTPException(status_code=500, detail="Could not fetch library")

@app.post("/create")
def create_music(prompt: str, genre: str):
    print(f"🎨 AI GENERATOR: Received request! Genre: {genre} | Prompt: {prompt}")
    
    try:
        # We use a fresh connection for the POST to be safe
        conn = get_db_connection()
        with conn:
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO songs (title, prompt, genre) VALUES (%s, %s, %s) RETURNING id;",
                    (f"Tibetan {genre}", prompt, genre)
                )
                new_id = cursor.fetchone()[0]
                # conn.commit() is handled automatically by the 'with conn' block
        
        conn.close() # Close fresh connection

        cache.set(f"status:{new_id}", "Processing AI Generation...")
        print(f"💾 DATABASE: Saved song ID {new_id}.")
        
        return {"song_id": new_id, "status": "Queued"}
        
    except Exception as e:
        print(f"❌ DATABASE ERROR: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/play/{song_id}")
def play_song(song_id: int):
    # Use global connection
    cursor = db_conn.cursor()
    cursor.execute("SELECT file_path FROM songs WHERE id = %s", (song_id,))
    result = cursor.fetchone()
    cursor.close()

    if not result or not result[0] or not os.path.exists(result[0]):
        raise HTTPException(status_code=404, detail="Audio file not found on server")

    return FileResponse(path=result[0], media_type="audio/mpeg")

@app.get("/status/{song_id}")
def check_status(song_id: int):
    status = cache.get(f"status:{song_id}")
    return {"song_id": song_id, "status": status or "Unknown ID"}