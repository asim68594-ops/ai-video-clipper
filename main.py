from fastapi import FastAPI, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os
import uuid
import time

app = FastAPI()

# Enable CORS for frontend interaction
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Mock data for demonstration
jobs = {}

@app.get("/")
async def root():
    return {"message": "Backend is running!"}

@app.post("/upload")
async def upload_video(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    print(f"Received file: {file.filename}") # Debug print
    job_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{job_id}_{file.filename}")

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    jobs[job_id] = {"status": "processing", "shorts": []}

    # Process video in background
    background_tasks.add_task(process_video, job_id, file_path)

    return {"job_id": job_id}

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    return jobs.get(job_id, {"status": "not_found"})

def process_video(job_id: str, file_path: str):
    """
    Placeholder for AI logic:
    1. Transcription using Whisper
    2. Analyze interesting segments
    3. Crop to 9:16 using FFmpeg
    4. Burn subtitles
    """
    time.sleep(10) # Simulate processing time

    # Mock result
    jobs[job_id]["status"] = "completed"
    jobs[job_id]["shorts"] = [
        {"id": 1, "url": "https://www.w3schools.com/html/mov_bbb.mp4", "title": "Highlight 1"},
        {"id": 2, "url": "https://www.w3schools.com/html/movie.mp4", "title": "Highlight 2"}
    ]

if __name__ == "__main__":
    import uvicorn
    import os
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
