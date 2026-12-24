def f(t, zone, text, day="2026-12-25"):
    return {"t":f"{day}T{t}", "zone":zone, "alt":30, "text":text}

FRAMES = [
    f("00:01:00","main gate","A person standing at the gate"),
    f("00:02:30","main gate","Person still waiting by the gate"),
    f("09:00:00","garage","A blue truck parked at the garage"),
    f("10:00:00","driveway","Empty driveway, no person visible"),
    f("12:00:00","main gate","Blue truck entering through the gate"),
    f("14:00:00","back yard","Smoke rising near the shed"),
]
