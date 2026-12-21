"""PD 질문 자막을 사용자가 20초에 만든 질문 자막(메모먼트 꾹꾹, #00FFFF, 검정 둥근 배경, 첫 줄 'Q. ')과 똑같이 맞춘다.
캡컷 저장본 제자리 수정. 실행 전 캡컷에서 프로젝트를 닫는다."""
import json, copy, uuid, glob, os, shutil, time
D = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 릴스1편 응급실의사")
P = f"{D}/draft_info.json"
shutil.copy(P, f"draft_info_capcut_saved_{time.strftime('%m%d_%H%M')}.json")
d = json.load(open(P)); M = d["materials"]
tx = {m["id"]: m for m in M["texts"]}
def text(s): return json.loads(tx[s["material_id"]]["content"])["text"] if s["material_id"] in tx else None
segs = [s for t in d["tracks"] if t["type"] == "text" for s in t["segments"]]
proto = tx[next(s for s in segs if text(s) == "시술할 때 더 깐깐하세요?")["material_id"]]
QS = [["혹시 피부 시술하다가", "진짜 큰일 날 수도 있어요?"], ["그냥 재워서 해달라는 분들", "되게 많잖아요"]]
done = []
for lines in QS:
    for k, line in enumerate(lines):
        s = next(s for s in segs if text(s) in (line, "Q. " + line))
        new = ("Q. " + line) if k == 0 else line
        m = copy.deepcopy(proto); m["id"] = str(uuid.uuid4()).upper()
        c = json.loads(m["content"]); c["text"] = new
        c["styles"][0]["range"] = [0, len(new.encode("utf-16-le")) // 2]
        m["content"] = json.dumps(c, ensure_ascii=False)
        M["texts"].append(m); s["material_id"] = m["id"]; done.append(new)
used = {s["material_id"] for t in d["tracks"] for s in t["segments"]}
M["texts"] = [m for m in M["texts"] if m["id"] in used]
out = json.dumps(d, ensure_ascii=False)
for p in [P, P + ".bak"] + glob.glob(f"{D}/Timelines/*/draft_info.json") + glob.glob(f"{D}/Timelines/*/draft_info.json.bak") + glob.glob(f"{D}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print(done)
