"""캡컷 저장본 속도 변경(제자리 수정). 영상 컷 길이 = 원본 길이 / 새 속도(1/30초 단위),
자막, 박스, 태그, 스티커는 컷 안 상대 위치 그대로 옮기고, 효과음은 시작점만 옮기고, 배경음악은 전체 길이에 맞춘다.
사용: python3 patch_speed.py 1.08   (캡컷에서 닫은 뒤)"""
import json, glob, os, shutil, sys, time
NEW = float(sys.argv[1])
D = os.environ.get("DRAFT") or os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 릴스1편 응급실의사")
P = f"{D}/draft_info.json"
shutil.copy(P, f"draft_info_before_speed_{time.strftime('%m%d_%H%M')}.json")
d = json.load(open(P)); M = d["materials"]
US = 1_000_000
idx = {m["id"]: (k, m) for k, v in M.items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
video = next(t for t in d["tracks"] if t["type"] == "video")
vs = sorted(video["segments"], key=lambda s: s["target_timerange"]["start"])
old, new, t0 = [], [], 0
for s in vs:
    a, ln = s["target_timerange"]["start"], s["target_timerange"]["duration"]
    nl = int(round(round(s["source_timerange"]["duration"] / NEW / US * 30) / 30 * US))
    old.append((a, a + ln)); new.append((t0, t0 + nl))
    s["target_timerange"] = {"start": t0, "duration": nl}
    s["speed"] = s["source_timerange"]["duration"] / nl
    for r in s["extra_material_refs"]:
        if r in idx and idx[r][0] == "speeds":
            idx[r][1]["speed"] = s["speed"]
    t0 += nl
TOTAL = t0
def mp(t):
    for (a, b), (na, nb) in zip(old, new):
        if a <= t <= b:
            return na + int(round((t - a) * (nb - na) / max(b - a, 1)))
    return TOTAL if t > old[-1][1] else 0
for t in d["tracks"]:
    if t["type"] == "video":
        continue
    for s in t["segments"]:
        a, ln = s["target_timerange"]["start"], s["target_timerange"]["duration"]
        if t["type"] == "audio":
            mat = idx.get(s["material_id"], (None, {}))[1]
            if mat.get("type") == "music":
                na, nb = mp(a), mp(a + ln)
                s["target_timerange"] = {"start": na, "duration": nb - na}
                s["source_timerange"]["duration"] = nb - na
            else:
                na = mp(a); s["target_timerange"] = {"start": na, "duration": min(ln, TOTAL - na)}
        else:
            na, nb = mp(a), mp(a + ln)
            s["target_timerange"] = {"start": na, "duration": max(nb - na, 1)}
d["duration"] = TOTAL
out = json.dumps(d, ensure_ascii=False)
for p in [P, P + ".bak"] + glob.glob(f"{D}/Timelines/*/draft_info.json") + glob.glob(f"{D}/Timelines/*/draft_info.json.bak") + glob.glob(f"{D}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
meta = f"{D}/draft_meta_info.json"
mj = json.load(open(meta)); mj["tm_duration"] = TOTAL; json.dump(mj, open(meta, "w"), ensure_ascii=False)
print(f"속도 {NEW}, 총 {TOTAL/US:.2f}초 (이전 {old[-1][1]/US:.2f}초), 컷 {len(vs)}")
