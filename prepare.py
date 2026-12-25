import base64, json, pathlib, cv2
from datetime import datetime
import video

VIDEO_PATHS = [
    pathlib.Path(r"D:\11512441-hd_1080_1920_60fps.mp4"),
    pathlib.Path(r"D:\12183581-hd_1080_1920_60fps.mp4"),
    pathlib.Path(r"D:\12329614-hd_1080_1920_60fps.mp4")
]

for path in sorted(pathlib.Path("web/public/demo").glob("clip*.mp4")):
    cap = cv2.VideoCapture(str(path))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    w, h = int(cap.get(3)), int(cap.get(4))
    step, n, obs, frames, shots = max(1, round(fps/5)), 0, [], [], []
    model = video.model(); model.predictor = None
    while n < fps*30:
        ok, img = cap.read()
        if not ok:
            break
        if n % step == 0:
            r = model.track(img, persist=True, classes=list(video.CLASSES), imgsz=1280, conf=0.12, verbose=False)[0]
            boxes = []
            if r.boxes.id is not None:
                for i, c, b in zip(r.boxes.id.int().tolist(), r.boxes.cls.int().tolist(), r.boxes.xyxy.tolist()):
                    zone = ("gate","driveway","garage")[min(2, int((b[0]+b[2])/2*3/w))]
                    obs.append((n/fps, i, video.CLASSES[c], zone))
                    boxes.append({"id":i, "label":video.CLASSES[c], "box":[round(v) for v in b]})
            frames.append({"sec":round(n/fps,2), "boxes":boxes})
            if boxes and n % (step*25) == 0 and len(shots) < 6:
                jpg = cv2.imencode(".jpg", cv2.resize(r.plot(), (480, int(480*h/w))))[1]
                shots.append({"sec":round(n/fps,1), "img":base64.b64encode(jpg).decode()})
        n += 1
    cap.release()
    logs, alerts, index = video.events(obs, datetime(2026,12,25,0,0))
    summary = f"{path.stem}: {len(logs)} tracked objects and {len(alerts)} alerts (simulated time: midnight)."
    path.with_suffix(".json").write_text(json.dumps({"summary":summary,"logs":logs,"alerts":alerts,"index":index,"shots":shots,"w":w,"h":h,"frames":frames}))
    print(summary)
