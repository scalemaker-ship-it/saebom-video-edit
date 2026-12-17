"""3편 효과음 보강 (캡컷 저장본 제자리 수정).
- O 박스: 딩동 대신 정답음(回答正确-963433)
- 질문 컷(확대 컷) 시작: UI 알림음(UI提示-7718)
효과음 소재는 사용자 다른 캡컷 프로젝트(이슬인스타템플릿 1번)에서 볼륨까지 그대로 복사한다.
"""
import json, copy, uuid, glob, os
P = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft")
DRAFT = os.environ.get("DRAFT") or f"{P}/새봄 3편 보톡스OX"
SRC = f"{P}/이슬인스타템플릿 1번/draft_info.json"
US = 1_000_000


def nid():
    return str(uuid.uuid4()).upper()


path = f"{DRAFT}/draft_info.json"
d = json.load(open(path)); M = d["materials"]
src = json.load(open(SRC)); SM = src["materials"]
sw = {m["id"]: (k, m) for k, v in SM.items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}


def src_proto(name):
    m = next(m for m in SM["audios"] if m.get("name") == name)
    s = next(s for t in src["tracks"] if t["type"] == "audio" for s in t["segments"] if s["material_id"] == m["id"])
    return s


def add_sound(proto, at, tracks):
    s = copy.deepcopy(proto); s["id"] = nid()
    k, m = sw[proto["material_id"]]; m = copy.deepcopy(m); m["id"] = nid(); M[k].append(m); am[m["id"]] = m; s["material_id"] = m["id"]
    refs = []
    for r in proto["extra_material_refs"]:
        if r in sw:
            kk, x = sw[r]; x = copy.deepcopy(x); x["id"] = nid(); M.setdefault(kk, []).append(x); refs.append(x["id"])
    s["extra_material_refs"] = refs
    a = int(round(at * US)); s["target_timerange"] = {"start": a, "duration": proto["target_timerange"]["duration"]}
    for t in tracks:
        if all(x["target_timerange"]["start"] + x["target_timerange"]["duration"] <= a
               or a + s["target_timerange"]["duration"] <= x["target_timerange"]["start"] for x in t["segments"]):
            t["segments"].append(s); return
    nt = {k: copy.deepcopy(v) for k, v in tracks[-1].items() if k != "segments"}; nt["id"] = nid(); nt["segments"] = [s]
    d["tracks"].append(nt); tracks.append(nt)


tx = {m["id"]: m for m in M["texts"]}
am = {m["id"]: m for m in M["audios"]}
def text_of(s):
    return json.loads(tx[s["material_id"]]["content"])["text"] if s["material_id"] in tx else None

atracks = [t for t in d["tracks"] if t["type"] == "audio" and not any(am[s["material_id"]].get("type") == "music" for s in t["segments"])]
bigs = [s for t in d["tracks"] if t["type"] == "text" for s in t["segments"] if text_of(s) in ("O", "X")]
correct, notify = src_proto("回答正确-963433"), src_proto("UI提示-7718")

# O 박스의 딩동 지우고 정답음
for b in bigs:
    if text_of(b) == "O":
        st = b["target_timerange"]["start"]
        for t in atracks:
            t["segments"] = [s for s in t["segments"] if not (am[s["material_id"]].get("name", "").startswith("门铃") and abs(s["target_timerange"]["start"] - st) < 50_000)]
        add_sound(correct, st / US, atracks)
# 질문 컷(확대) 시작에 알림음
video = next(t for t in d["tracks"] if t["type"] == "video")
qs = [s["target_timerange"]["start"] / US for s in video["segments"] if s["clip"]["scale"]["x"] > 1.01]
busy = [s["target_timerange"]["start"] / US for t in atracks for s in t["segments"]]
qs = [at for at in qs if all(abs(at - b) > 0.1 for b in busy)]   # 이미 효과음 있는 자리는 건너뜀
for at in qs:
    add_sound(notify, at, atracks)
d["tracks"] = [t for t in d["tracks"] if t["segments"]]

out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") \
        + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print("정답음", [round(b["target_timerange"]["start"] / US, 2) for b in bigs if text_of(b) == "O"], "알림음", [round(x, 2) for x in qs])
