import agent
from scenario import FRAMES, f

db, logs, alerts = agent.run(FRAMES)
rules = [a["rule"] for a in alerts]

def test_truck_logged():
    assert any("Blue truck spotted at garage" in l["msg"] for l in logs)
def test_midnight_alert():
    assert "night_person" in rules and "loitering" in rules
def test_repeat_vehicle():
    assert "repeat_vehicle" in rules
def test_hazard():
    assert "hazard" in rules
def test_negation():
    assert agent.detect("no person visible") == []
def test_query_by_object():
    assert len(agent.query(db, "truck")) == 2
def test_daytime_walk_is_quiet():
    assert agent.run([f("11:00:00","gate","A man walks past")])[2] == []

def test_video_loitering_and_flicker():
    from datetime import datetime
    import video
    obs = [(s, 1, "person") for s in range(12)] + [(0, 2, "car")]
    logs, alerts, _ = video.events(obs, datetime(2026,12,25,0,0))
    assert len(logs) == 1
    assert [a["level"] for a in alerts] == ["high","critical"]
