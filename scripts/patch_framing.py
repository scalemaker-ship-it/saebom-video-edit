"""원장님 확대: 상단 검은 공간 없애고 아빠다리(하단) 안 보이게. 기본 컷 1.3배, 질문 컷 1.5배(=1.3x1.15), 위치 y -0.30."""
import json, glob, os
DRAFT = os.environ.get("DRAFT") or os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 3편 보톡스OX")
BASE, ZOOM, Y = 1.3, 1.5, -0.30
path = f"{DRAFT}/draft_info.json"; d = json.load(open(path))
v = next(t for t in d["tracks"] if t["type"] == "video")["segments"]
for s in v:
    z = ZOOM if s["clip"]["scale"]["x"] > 1.05 else BASE
    s["clip"]["scale"] = {"x": z, "y": z}; s["clip"]["transform"] = {"x": 0.0, "y": Y}
out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print([s["clip"]["scale"]["x"] for s in v])
