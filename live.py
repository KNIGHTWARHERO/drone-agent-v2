import sys, time, cv2, video
from datetime import datetime

src = sys.argv[1] if len(sys.argv) > 1 else "0"
cap = cv2.VideoCapture(int(src) if src.isdigit() else src)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
model, start, t0, obs, shown = video.model(), datetime.now(), time.time(), [], set()
while time.time() - t0 < 120:
    ok, img = cap.read()
    if not ok:
        print("No video from source"); break
    r = model.track(img, persist=True, classes=list(video.CLASSES), imgsz=640, verbose=False)[0]
    if r.boxes.id is None:
        continue
    sec = time.time() - t0
    for i, c, x in zip(r.boxes.id.int().tolist(), r.boxes.cls.int().tolist(), r.boxes.xywh[:,0].tolist()):
        zone = ("gate","driveway","garage")[min(2, int(x*3/img.shape[1]))]
        obs.append((sec, i, video.CLASSES[c], zone))
    logs, alerts, _ = video.events(obs, start)
    for e in logs + alerts:
        if e["msg"] not in shown:
            shown.add(e["msg"]); print(e["t"][11:], e["msg"])
