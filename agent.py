import re, sqlite3
from datetime import datetime

OBJECTS = {"truck":"truck","pickup":"truck","car":"car","van":"van","bike":"bike",
           "motorcycle":"bike","person":"person","man":"person","woman":"person",
           "people":"person","dog":"dog","fire":"fire","smoke":"smoke"}
COLORS = ("blue","red","white","black","silver","green","yellow")
GAP = 120      # seconds unseen before it counts as a new visit
LOITER = 60    # seconds in one zone

def detect(text):
    words, found = re.findall(r"[a-z]+", text.lower()), []
    for i, w in enumerate(words):
        obj = OBJECTS.get(w)
        if not obj or "no" in words[max(0,i-2):i]:
            continue
        color = next((c for c in reversed(words[max(0,i-3):i]) if c in COLORS), "")
        found.append((obj, color))
    return list(dict.fromkeys(found))

def run(frames):
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE idx(frame INT, t TEXT, zone TEXT, alt REAL, object TEXT, color TEXT, text TEXT)")
    seen, logs, alerts = {}, [], []
    for n, f in enumerate(sorted(frames, key=lambda f: f["t"]), 1):
        now, zone = datetime.fromisoformat(f["t"]), f["zone"]
        night = now.hour >= 22 or now.hour < 6
        for obj, color in detect(f["text"]) or [("none","")]:
            db.execute("INSERT INTO idx VALUES(?,?,?,?,?,?,?)",
                       (n, f["t"], zone, f.get("alt"), obj, color, f["text"]))
            if obj == "none":
                continue
            name = f"{color} {obj}".strip()
            # people are tracked per zone, vehicles across the property
            key = (name, zone if obj == "person" else "")
            s = seen.get(key)
            new = not s or (now - s["last"]).total_seconds() > GAP
            if new:
                past = s["visits"] if s and s["last"].date() == now.date() else 0
                s = seen[key] = {"first":now, "visits":past+1, "zone":zone, "flags":set()}
                logs.append({"t":f["t"], "msg":f"{name.capitalize()} spotted at {zone} (visit {s['visits']} today)"})
            if s["zone"] != zone:
                s["zone"], s["first"] = zone, now
            s["last"] = now

            def alert(rule, level, msg, action):
                if rule not in s["flags"]:
                    s["flags"].add(rule)
                    alerts.append({"t":f["t"], "level":level, "rule":rule, "msg":msg, "action":action})
            if obj in ("fire","smoke"):
                alert("hazard","critical",f"{name.capitalize()} at {zone}","Call emergency services and keep the drone on it")
            if obj == "person" and night:
                alert("night_person","high",f"Person at {zone} at night","Hover, record and notify the owner")
            if obj == "person" and (now - s["first"]).total_seconds() >= LOITER:
                alert("loitering","critical" if night else "medium",f"Person loitering at {zone}","Notify the owner and keep watching")
            if obj in ("car","truck","van","bike") and s["visits"] >= 2:
                alert("repeat_vehicle","medium",f"{name.capitalize()} is back, visit {s['visits']} today","Check it against known vehicles")
    return db, logs, alerts

def query(db, obj="", start="", end=""):
    sql, args = "SELECT * FROM idx WHERE 1=1", []
    for cond, val in (("object=?",obj), ("t>=?",start), ("t<=?",end)):
        if val:
            sql += " AND " + cond; args.append(val)
    cols = ("frame","t","zone","alt","object","color","text")
    return [dict(zip(cols, r)) for r in db.execute(sql + " ORDER BY t", args)]
