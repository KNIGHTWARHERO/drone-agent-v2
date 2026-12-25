import base64, cv2
from datetime import datetime, timedelta
from functools import lru_cache

CLASSES = {0:"person",1:"bicycle",2:"car",3:"motorcycle",5:"bus",7:"truck",16:"dog"}

@lru_cache
def model():
    from ultralytics import YOLO
    return YOLO("yolo11m.pt")

def events(obs, start, loiter=10):
    """obs: (seconds, track_id, label) -> logs, alerts, index"""
    tracks, logs, alerts, index = {}, [], [], []
    for sec, tid, label, *z in sorted(obs):
        zone = z[0] if z else "site"
        at = start + timedelta(seconds=sec)
        t, night = at.isoformat(timespec="seconds"), at.hour >= 22 or at.hour < 6
        tr = tracks.setdefault(tid, {"first":sec, "hits":0, "done":False})
        tr["hits"] += 1
        index.append({"t":t, "sec":round(sec,1), "track":tid, "object":label, "zone":zone})
        if tr["hits"] == 3:  # ignore one or two frame flickers
            logs.append({"t":t, "msg":f"{label.capitalize()} #{tid} detected at {zone}"})
            if label == "person" and night:
                alerts.append({"t":t,"level":"high","msg":f"Person #{tid} on site at night","action":"Hover, record and notify the owner"})
        if label == "person" and zone == "garage" and tr["hits"] >= 3 and not tr.get("restricted"):
            tr["restricted"] = True
            alerts.append({"t":t,"level":"high","msg":f"Person #{tid} in restricted garage area","action":"Verify they are authorised"})
        if label == "person" and not tr["done"] and tr["hits"] >= 3 and sec - tr["first"] >= loiter:
            tr["done"] = True
            alerts.append({"t":t,"level":"critical" if night else "medium","msg":f"Person #{tid} in view for over {loiter}s","action":"Check whether they are loitering"})
    return logs, alerts, index

def analyse(path, start=datetime(2026,12,25,0,0), fps=5, max_sec=60):
    cap = cv2.VideoCapture(path)
    src = cap.get(cv2.CAP_PROP_FPS) or 25
    step, n, obs, shots, seen = max(1, round(src/fps)), 0, [], [], set()
    m = model(); m.predictor = None  # fresh tracker for each video
    while n < src*max_sec:
        ok, img = cap.read()
        if not ok: break
        if n % step == 0:
            r = m.track(img, persist=True, tracker="bytetrack.yaml", classes=list(CLASSES), imgsz=1280, conf=0.12, verbose=False)[0]
            if r.boxes.id is not None:
                ids = r.boxes.id.int().tolist()
                obs += [(n/src, i, CLASSES[c], ("gate","driveway","garage")[min(2, int(x*3/img.shape[1]))]) for i, c, x in zip(ids, r.boxes.cls.int().tolist(), r.boxes.xywh[:,0].tolist())]
                if set(ids) - seen and len(shots) < 8:
                    seen |= set(ids)
                    jpg = cv2.imencode(".jpg", cv2.resize(r.plot(), (480, int(480*img.shape[0]/img.shape[1]))))[1]
                    shots.append({"sec":round(n/src,1), "img":base64.b64encode(jpg).decode()})
        n += 1
    cap.release()
    logs, alerts, index = events(obs, start)
    counts = {}
    for tid, label in {(o[1], o[2]) for o in obs if sum(x[1]==o[1] for x in obs) >= 3}:
        counts[label] = counts.get(label, 0) + 1
    what = ", ".join(f"{v} {k}" for k, v in counts.items()) or "nothing of interest"
    return {"summary":f"Tracked {what} in {n/src:.0f}s of footage, with {len(alerts)} alert(s).",
            "logs":logs, "alerts":alerts, "index":index, "shots":shots}
