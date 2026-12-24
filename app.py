import os, tempfile
from fastapi import FastAPI, UploadFile, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from datetime import datetime
import agent
from scenario import FRAMES

app = FastAPI()
import stream
app.include_router(stream.router)
import ai
app.include_router(ai.router)

class Frame(BaseModel):
    t: datetime
    zone: str = Field(max_length=50)
    alt: float = 30
    text: str = Field(max_length=300)

class Req(BaseModel):
    frames: list[Frame] = Field(default=[], max_length=500)
    object: str = ""

@app.post("/api/run")
def run(req: Req):
    frames = [{**x.model_dump(), "t":x.t.replace(tzinfo=None).isoformat()} for x in req.frames] or FRAMES
    db, logs, alerts = agent.run(frames)
    return {"input":frames, "logs":logs, "alerts":alerts, "index":agent.query(db, req.object)}

@app.post("/api/video")
def video_run(file: UploadFile):
    import video
    data = file.file.read(30_000_001)
    if len(data) > 30_000_000:
        raise HTTPException(413, "Video must be under 30 MB")
    with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
        tmp.write(data)
    try:
        return video.analyse(tmp.name)
    finally:
        os.remove(tmp.name)

if os.path.isdir("web/dist"):
    app.mount("/", StaticFiles(directory="web/dist", html=True))
