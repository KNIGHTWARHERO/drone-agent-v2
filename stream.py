from datetime import datetime
import time
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

router = APIRouter()

def frames(src):
    import cv2, video
    cap = cv2.VideoCapture(int(src) if src.isdigit() else src)
    model = video.model(); model.predictor = None
    start, t0, obs = datetime.now(), time.time(), []
    try:
        while True:
            ok, img = cap.read()
            if not ok:
                break
            r = model.track(img, persist=True, classes=list(video.CLASSES), imgsz=640, verbose=False)[0]
            if r.boxes.id is not None:
                for i, c in zip(r.boxes.id.int().tolist(), r.boxes.cls.int().tolist()):
                    obs.append((time.time() - t0, i, video.CLASSES[c]))
            alerts = video.events(obs[-3000:], start)[1]
            out = r.plot()
            for n, a in enumerate(alerts[-3:]):
                cv2.putText(out, a["msg"], (10, 30 + n * 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            jpg = cv2.imencode(".jpg", out)[1].tobytes()
            yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + jpg + b"\r\n"
    finally:
        cap.release()

@router.get("/api/live")
def live(src: str = "0"):
    if not (src == "0" or src.startswith(("rtsp://", "http://"))):
        raise HTTPException(400, "Use an rtsp or http address")
    return StreamingResponse(frames(src), media_type="multipart/x-mixed-replace; boundary=frame")
