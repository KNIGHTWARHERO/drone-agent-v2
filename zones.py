p='video.py'; s=open(p,encoding='utf-8').read()
def sub(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
sub('(n/src, i, CLASSES[c]) for i, c in zip(ids, r.boxes.cls.int().tolist())',
    '(n/src, i, CLASSES[c], ("gate","driveway","garage")[min(2, int(x*3/img.shape[1]))]) for i, c, x in zip(ids, r.boxes.cls.int().tolist(), r.boxes.xywh[:,0].tolist())')
sub('for sec, tid, label in sorted(obs):','for sec, tid, label, *z in sorted(obs):\n        zone = z[0] if z else "site"')
sub('"object":label}','"object":label, "zone":zone}')
sub('#{tid} detected"','#{tid} detected at {zone}"')
sub('        if label == "person" and not tr["done"]',
    '        if label == "person" and zone == "garage" and tr["hits"] >= 3 and not tr.get("restricted"):\n            tr["restricted"] = True\n            alerts.append({"t":t,"level":"high","msg":f"Person #{tid} in restricted garage area","action":"Verify they are authorised"})\n        if label == "person" and not tr["done"]')
open(p,'w',encoding='utf-8').write(s)
