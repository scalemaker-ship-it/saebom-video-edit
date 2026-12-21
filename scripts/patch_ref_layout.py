"""2편 사용자 저장본 위에 참고 릴스 구성을 더한다(제자리 수정, 사용자 자막, 컷 유지).
- 타이틀(전 구간 유지)과 배경음악 복구: 견본(draft_info_ep1_clone.json)에서 복사
- 하늘색 박스 자리에 시기 박스(결혼식 D-90/D-14/당일, 검정 배경), 양옆 👰 신부 / 🤵 신랑 시술 목록
- 하늘색 박스와 중간 태그는 지운다. 캡컷에서 닫은 뒤 실행."""
import json, copy, uuid, glob, os, shutil, time
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 릴스2편 결혼전시술")
P = f"{D}/draft_info.json"; US = 1_000_000
shutil.copy(P, f"{HERE}/draft_info_capcut_saved_{time.strftime('%m%d_%H%M')}.json")
d = json.load(open(P)); M = d["materials"]; T = d["tracks"]
src = json.load(open(f"{HERE}/draft_info_ep1_clone.json")); SM = src["materials"]
def index(dd): return {m["id"]: (k, m) for k, v in dd["materials"].items() if isinstance(v, list) for m in v if isinstance(m, dict) and "id" in m}
idx, sidx = index(d), index(src)
def nid(): return str(uuid.uuid4()).upper()
def u16(s): return len(s.encode("utf-16-le")) // 2
def text_of(s, ix):
    k, m = ix.get(s["material_id"], (None, {}))
    return json.loads(m["content"])["text"] if k == "texts" else None
def copy_seg(seg, ix):
    s = copy.deepcopy(seg); s["id"] = nid()
    k, m = ix[seg["material_id"]]; m = copy.deepcopy(m); m["id"] = nid(); M.setdefault(k, []).append(m); idx[m["id"]] = (k, m); s["material_id"] = m["id"]
    refs = []
    for r in seg["extra_material_refs"]:
        if r in ix:
            kk, x = ix[r]; x = copy.deepcopy(x); x["id"] = nid(); M.setdefault(kk, []).append(x); idx[x["id"]] = (kk, x); refs.append(x["id"])
    s["extra_material_refs"] = refs
    return s, m
def new_track(like):
    t = {k: copy.deepcopy(v) for k, v in like.items() if k != "segments"}; t["id"] = nid(); t["segments"] = []; T.append(t); return t
def tr(a, b): x, y = int(round(a * US)), int(round(b * US)); return {"start": x, "duration": y - x}

video = next(t for t in T if t["type"] == "video")
cuts = sorted(video["segments"], key=lambda s: s["target_timerange"]["start"])
st = [s["target_timerange"]["start"] / US for s in cuts]; en = [(s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / US for s in cuts]
TOTAL = en[-1]
def cut_at(src_sec): return next(i for i, s in enumerate(cuts) if abs(s["source_timerange"]["start"] / US - src_sec) < 0.1)

# 1) 타이틀, 배경음악 복구 (없을 때만)
texts_now = [text_of(s, idx) or "" for t in T for s in t["segments"]]
if not any(x.startswith("💍") for x in texts_now):
    tp = next(s for t in src["tracks"] for s in t["segments"] if (text_of(s, sidx) or "").startswith("🚑"))
    s, m = copy_seg(tp, sidx); c = json.loads(m["content"]); l1, l2 = "💍결혼 앞두고💍", "시기별 시술 순서"
    a = copy.deepcopy(c["styles"][0]); b = copy.deepcopy(c["styles"][-1]); a["range"] = [0, u16(l1) + 1]; b["range"] = [u16(l1) + 1, u16(l1) + 1 + u16(l2)]
    c["styles"] = [a, b]; c["text"] = l1 + "\n" + l2; m["content"] = json.dumps(c, ensure_ascii=False)
    s["target_timerange"] = tr(0, TOTAL)
    tt = new_track(next(t for t in T if t["type"] == "text")); tt["segments"].append(s)
has_bgm = any(idx[s["material_id"]][1].get("type") == "music" for t in T if t["type"] == "audio" for s in t["segments"])
if not has_bgm:
    bp = next(s for t in src["tracks"] if t["type"] == "audio" for s in t["segments"] if sidx[s["material_id"]][1].get("type") == "music")
    s, _ = copy_seg(bp, sidx); s["target_timerange"] = tr(0, TOTAL)
    s["source_timerange"] = {"start": bp["source_timerange"]["start"], "duration": int(round(TOTAL * US))}
    at = new_track(next(t for t in T if t["type"] == "audio")); at["segments"].append(s)

# 2) 하늘색 박스, 중간 태그 지우기
tag_p = next(s for t in T for s in t["segments"] if text_of(s, idx) == "(남자친구도 같이!)")
sub_p = next(s for t in T for s in t["segments"] if text_of(s, idx) == "내년 3월이면")
for t in T:
    if t["type"] == "text":
        t["segments"] = [s for s in t["segments"] if not (abs(s["clip"]["transform"]["y"] + 0.145) < 0.01 and idx[s["material_id"]][1].get("background_color", "").upper() == "#8EDDF7") and text_of(s, idx) != "(남자친구도 같이!)"]

# 3) 시기 박스 + 신부/신랑 목록 (시각은 컷 원본 시작으로 찾는다)
c_q = cut_at(9.65); c_ul = cut_at(32.02); c_hair = cut_at(45.46); c_lift = cut_at(70.25); c_rj = cut_at(79.57); c_2w = cut_at(106.19); c_day = cut_at(147.09)
LABELS = [("결혼식 D-90", st[c_q], en[c_rj]), ("결혼식 D-14", st[c_2w], en[c_2w]), ("결혼식 당일", st[c_day], TOTAL)]
X, YH, YT, LH, SZ = 0.66, 0.36, 0.22, 0.075, 8
BRIDE = [("울세라", st[c_ul], st[c_rj]), ("울세라\n리쥬란\n스킨 보톡스", st[c_rj], en[c_rj]), ("리쥬란\n스킨 보톡스", st[c_2w], en[c_2w])]
GROOM = [("제모\n(3주 간격)", st[c_hair], st[c_lift]), ("제모\n리프팅\n사각턱 보톡스\n침샘 보톡스", st[c_lift], en[c_rj])]
def placed(proto, text, a, b, x, y, size=None):
    s, m = copy_seg(proto, idx); c = json.loads(m["content"]); sty = copy.deepcopy(c["styles"][0]); sty["range"] = [0, u16(text)]
    if size: sty["size"] = size
    c["styles"] = [sty]; c["text"] = text; m["content"] = json.dumps(c, ensure_ascii=False)
    if "words" in m: m["words"] = {"start_time": [], "end_time": [], "text": []}
    s["target_timerange"] = tr(a, b); s["clip"]["transform"] = {"x": x, "y": y}; return s
like = next(t for t in T if t["type"] == "text")
t_lab, t_head, t_list = new_track(like), new_track(like), new_track(like)
for txt, a, b in LABELS: t_lab["segments"].append(placed(tag_p, txt, a, b, 0.0, -0.145))
t_head["segments"] += [placed(sub_p, "👰\n신부", st[c_q], en[c_2w], -X, YH, SZ), placed(sub_p, "🤵\n신랑", st[c_q], en[c_2w], X, YH, SZ)]
for side, items in ((-X, BRIDE), (X, GROOM)):
    for txt, a, b in items:
        n = txt.count("\n") + 1; t_list["segments"].append(placed(sub_p, txt, a, b, side, YT - (n - 1) * LH / 2, SZ))
d["tracks"] = [t for t in T if t["segments"]]
used = {s["material_id"] for t in d["tracks"] for s in t["segments"]}
M["texts"] = [m for m in M["texts"] if m["id"] in used]
out = json.dumps(d, ensure_ascii=False)
for p in [P, P + ".bak"] + glob.glob(f"{D}/Timelines/*/draft_info.json") + glob.glob(f"{D}/Timelines/*/draft_info.json.bak") + glob.glob(f"{D}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print("총", round(TOTAL, 2), "시기", [(x, round(a, 2), round(b, 2)) for x, a, b in LABELS])
