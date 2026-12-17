"""새봄 템플릿(2편 최종본 복제)을 견본으로 새 편 타임라인을 조립한다.
견본에서 가져오는 것: 영상 보정(피부, 색), 타이틀, Q 박스, 강조 태그, 이름표, 나선 화살표, 고양이 스티커,
말자막, 하늘색 박스 + 큰 글자, 효과음, 배경음악. 실행 전 캡컷에서 이 프로젝트를 닫는다.
"""
import json, copy, uuid, glob, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DRAFT = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 3편 보톡스OX")
FILES = {"A": f"{DRAFT}/media/20261212_153731_1080_soft.mov"}
WAV = {"A": f"{HERE}/153731"}
SPEED = 1.05
US = 1_000_000
ZOOM = 1.15
MIN_CALLOUT = 1.0

TITLE = ("💉보톡스 O/X💉", "팩트 체크해 드림")
QTEXT = "Q. 보톡스에 대한 소문\n어디까지 진짜일까요?"

# (파일, 원본 시작, 원본 끝, 확대, [(자막, 원본 시각)], 박스(설명, 큰 글자) 또는 None)
CUTS = [
    ("A", 1.45, 4.80, 1.0, [], None),
    ("A", 4.80, 6.45, ZOOM, [("맞자마자 효과가 나온다?", 4.80)], None),
    ("A", 6.85, 10.50, 1.0, [("며칠 지나서부터", 7.53), ("최대 4주 정도까지", 8.81), ("기다려 봐야 됩니다", 9.95)],
     ("맞자마자 효과", "X")),
    ("A", 64.87, 67.42, ZOOM, [("맞으면 주름 잡히는 걸", 64.87), ("미룰 수 있다?", 66.52)], None),
    ("A", 67.45, 74.10, 1.0, [("보톡스는 근육의 움직임을", 68.40), ("제한시키는 것이기 때문에", 70.58),
                              ("주름 잡히는 걸", 72.10), ("약간 미룰 수는 있습니다", 73.18)], ("주름 미루기", "O")),
    ("A", 103.30, 106.15, ZOOM, [("자주 맞으면", 103.30), ("무조건 내성이 생긴다?", 104.34)], None),
    ("A", 106.25, 116.30, 1.0, [("보톡스를 자주 맞는다고 해서", 106.90), ("무조건 내성이 생기는 건 아니고", 108.20),
                                ("보톡스를 어느 부위에 어떻게", 110.32), ("적정한 용량을 맞느냐에 따라서", 112.00),
                                ("내성이 생길 수도 있고", 114.12), ("안 생길 수도 있어요", 115.22)], ("자주 맞으면 내성", "X")),
    ("A", 117.75, 120.55, ZOOM, [("맞는 날 사우나나 음주는", 117.75), ("무조건 피해야 한다?", 119.46)], None),
    ("A", 141.80, 148.20, 1.0, [("2, 3일 정도는", 142.64), ("체온이 올라가거나", 143.50), ("사우나 그리고 음주", 144.58),
                                ("이런 것들은 피해 주시는 게", 146.24), ("가장 좋습니다", 147.54)], ("당일 사우나, 음주", "O")),
    ("A", 151.15, 153.60, ZOOM, [("먹는 약은", 151.15), ("말 안 해도 좋다?", 152.29)], None),
    ("A", 172.78, 179.00, 1.0, [("혹시라도 아스피린 같은 약을", 173.88), ("드시고 계신다면", 175.40),
                                ("말을 해 주셔야", 176.52), ("멍을 예방할 수 있어요", 177.64)], ("복용 중인 약", "X")),
    ("A", 186.80, 198.50, 1.0, [("보톡스가 다들", 186.80), ("가성비 시술이라고 하는데요", 187.67),
                                ("남들이 여기 맞아서 좋았다 그래서", 189.55), ("맞는 것보다는", 191.89),
                                ("본인한테 맞는 보톡스를", 192.69), ("선택하시고", 194.53),
                                ("적절한 용량, 적절한 부위에", 195.65), ("맞는 게 가장 좋습니다", 197.25)], None),
]
TAGS = [("(꿀팁 저장 저장!!)", 1, 1, "pico"), ("(용량, 부위가 먼저!)", 11, 11, "click")]


def nid():
    return str(uuid.uuid4()).upper()


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                                capture_output=True, text=True).stdout)


path = f"{DRAFT}/draft_info.json"
d = json.load(open(path))
M = d["materials"]
where = {}
for k, v in M.items():
    if isinstance(v, list):
        for m in v:
            if isinstance(m, dict) and "id" in m:
                where[m["id"]] = k


def get(mid):
    return next(m for m in M[where[mid]] if m["id"] == mid)


def clone_seg(seg):
    s = copy.deepcopy(seg); s["id"] = nid()
    k = where[seg["material_id"]]
    m = copy.deepcopy(get(seg["material_id"])); m["id"] = nid(); M[k].append(m); where[m["id"]] = k
    s["material_id"] = m["id"]
    refs = []
    for r in seg["extra_material_refs"]:
        kk = where.get(r)
        if not kk:
            continue
        x = copy.deepcopy(get(r)); x["id"] = nid()
        if "algorithm_artifact_path" in x:
            x["algorithm_artifact_path"] = ""   # 얼굴 인식 데이터는 컷마다 캡컷이 새로 만든다
        M[kk].append(x); where[x["id"]] = kk; refs.append(x["id"])
    s["extra_material_refs"] = refs
    return s, m


def tr(a, ln):
    x = int(round(a * US)); y = int(round((a + ln) * US))
    return {"start": x, "duration": y - x}


def text_of(s):
    return json.loads(get(s["material_id"])["content"])["text"]


T = d["tracks"]
def track_with(pred):
    for t in T:
        if t["segments"] and pred(t, t["segments"][0]):
            return t
    raise KeyError


tv = track_with(lambda t, s: t["type"] == "video")
vid_proto = sorted(tv["segments"], key=lambda s: s["target_timerange"]["start"])[0]
t_title = track_with(lambda t, s: t["type"] == "text" and "40, 50대 시술" in text_of(s))
t_tag = track_with(lambda t, s: t["type"] == "text" and text_of(s).startswith("Q."))
q_proto = t_tag["segments"][0]
tag_proto = next(s for s in t_tag["segments"] if text_of(s).startswith("(꿀팁"))
t_name = track_with(lambda t, s: t["type"] == "text" and text_of(s) == "오명훈 원장")
t_spiral = track_with(lambda t, s: t["type"] == "sticker" and "Spiral" in (get(s["material_id"]).get("name") or ""))
t_cats = track_with(lambda t, s: t["type"] == "sticker" and "cats" in (get(s["material_id"]).get("name") or ""))
t_sub = max((t for t in T if t["type"] == "text"), key=lambda t: len(t["segments"]))
sub_proto = t_sub["segments"][0]
t_box = track_with(lambda t, s: t["type"] == "text" and text_of(s) == "턱선, 얼굴 처짐")
t_big = track_with(lambda t, s: t["type"] == "text" and text_of(s) == "울쎄라")
box_proto = next(s for s in t_box["segments"] if text_of(s) == "턱선, 얼굴 처짐")
big_proto = next(s for s in t_big["segments"] if text_of(s) == "울쎄라")
aud = {}
atracks = [t for t in T if t["type"] == "audio"]
for t in atracks:
    for s in t["segments"]:
        aud.setdefault((get(s["material_id"]).get("name") or "").split("(")[0].strip(), s)
SFX = {"type": aud["PC typing keyboard Kacha sound"] if "PC typing keyboard Kacha sound" in aud else aud["PC typing keyboard Kacha"],
       "pico": aud["Picorin ↑ 1"], "ding": aud["门铃声叮咚15"], "click": aud["Mouse click sound"],
       "pop": aud["pop!"], "bgm": aud["Energetic Road Rock"]}

ri = [20000]
def stamp(s):
    s["render_index"] = ri[0]; ri[0] += 1
    return s


# 1) 영상
real = {k: dur(v) for k, v in FILES.items()}
segs, starts, t0 = [], [], 0.0
for f, a, b, sc, _, _ in CUTS:
    s, m = clone_seg(vid_proto)
    m.update(path=FILES[f], material_name=os.path.basename(FILES[f]), width=1080, height=1920,
             duration=int(real[f] * US), local_material_id=str(uuid.uuid4()), unique_id=uuid.uuid4().hex)
    tl = round((b - a) / SPEED * US) / US
    s["source_timerange"] = {"start": int(round(a * US)), "duration": int(round(tl * SPEED * US))}
    s["target_timerange"] = tr(t0, tl)
    s["speed"] = SPEED
    for r in s["extra_material_refs"]:
        if where[r] == "speeds":
            get(r)["speed"] = SPEED
    s["clip"]["scale"] = {"x": sc, "y": sc}
    starts.append(t0); segs.append(s)
    t0 = (s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / US
TOTAL = t0
ends = starts[1:] + [TOTAL]
tv["segments"] = segs


def tl_of(i, src):
    return starts[i] + (src - CUTS[i][1]) / SPEED


# 2) 텍스트
def text_seg(proto, text, at, ln):
    s, m = clone_seg(proto)
    c = json.loads(m["content"])
    st = copy.deepcopy(c["styles"][0]); st["range"] = [0, u16(text)]
    c["styles"] = [st]; c["text"] = text
    m["content"] = json.dumps(c, ensure_ascii=False)
    if "words" in m:
        m["words"] = {"start_time": [], "end_time": [], "text": []}
    s["target_timerange"] = tr(at, ln)
    return stamp(s)


def title_seg():
    s, m = clone_seg(t_title["segments"][0])
    c = json.loads(m["content"]); st = c["styles"]
    l1, l2 = TITLE
    a = copy.deepcopy(st[0]); a["range"] = [0, u16(l1) + 1]          # 첫 줄 + 줄바꿈: 흰색
    b = copy.deepcopy(st[-1]); b["range"] = [u16(l1) + 1, u16(l1) + 1 + u16(l2)]  # 둘째 줄: #6AFFFA
    c["styles"] = [a, b]; c["text"] = l1 + "\n" + l2
    m["content"] = json.dumps(c, ensure_ascii=False)
    s["target_timerange"] = tr(0, TOTAL)
    return stamp(s)


t_title["segments"] = [title_seg()]

sfx = [("type", 0.0)]
tags = [text_seg(q_proto, QTEXT, 0, ends[0])]
for text, i, j, fx in TAGS:
    tags.append(text_seg(tag_proto, text, starts[i], ends[j] - starts[i])); sfx.append((fx, starts[i]))
t_tag["segments"] = tags

name_len = t_name["segments"][0]["target_timerange"]["duration"] / US
name_len = min(name_len, ends[0])
t_name["segments"] = [text_seg(t_name["segments"][0], "오명훈 원장", 0, name_len)]


def sticker(proto, at, ln):
    s, _ = clone_seg(proto); s["target_timerange"] = tr(at, ln)
    return stamp(s)


t_spiral["segments"] = [sticker(t_spiral["segments"][0], 0, name_len)]
t_cats["segments"] = [sticker(t_cats["segments"][0], starts[1], ends[1] - starts[1])]

# 자막: 경계는 받아쓰기 시각 ±0.25초 안에서 음량이 가장 작은 지점
sys.path.insert(0, HERE)
_env = {}
def env(f):
    if f not in _env:
        import wave
        w = wave.open(WAV[f] + ".wav"); sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(float) / 32768
        n = sr // 100
        x = x[: len(x) // n * n].reshape(-1, n)
        _env[f] = 10 * np.log10((x ** 2).mean(1) + 1e-10)
    return _env[f]


def snap(f, t, a, b):
    e = env(f)
    lo, hi = max(int((t - 0.25) * 100), int(a * 100)), min(int((t + 0.25) * 100), int(b * 100) - 10)
    if hi <= lo:
        return t
    return (lo + int(np.argmin(e[lo:hi]))) / 100


subs, boxes, bigs = [], [], []
for i, (f, a, b, sc, lines, co) in enumerate(CUTS):
    lines = [(txt, src if (j == 0 and co is None) else snap(f, src, a, b)) for j, (txt, src) in enumerate(lines)]
    items = []
    for k, (txt, src) in enumerate(lines):
        st = tl_of(i, max(src, a))
        en = tl_of(i, lines[k + 1][1]) if k + 1 < len(lines) else ends[i]
        items.append([txt, st, en])
    if co:
        c_end = max(starts[i] + MIN_CALLOUT, items[0][1] if items else ends[i])
        c_end = min(c_end, ends[i])
        boxes.append(text_seg(box_proto, co[0], starts[i], c_end - starts[i]))
        bigs.append(text_seg(big_proto, co[1], starts[i], c_end - starts[i]))
        sfx.append(("ding", starts[i]))
        while items and items[0][1] < c_end:     # 박스와 겹치는 자막은 뒤로 밀고, 0.5초 안 되면 다음 줄과 합친다
            if items[0][2] - c_end < 0.5 and len(items) > 1:
                nxt = items.pop(1); items[0] = [items[0][0] + " " + nxt[0], c_end, nxt[2]]
            else:
                items[0][1] = c_end; break
    for txt, st, en in items:
        subs.append(text_seg(sub_proto, txt, st, en - st))
t_sub["segments"] = subs
t_box["segments"] = boxes
t_big["segments"] = bigs

# 3) 효과음 + 배경음악
bgm = SFX["bgm"]
for t in atracks:
    t["segments"] = []
s, _ = clone_seg(bgm); s["target_timerange"] = tr(0, TOTAL)
s["source_timerange"] = {"start": bgm["source_timerange"]["start"], "duration": int(round(TOTAL * US))}
bgm_track = next(t for t in atracks if True)
bgm_track["segments"].append(s)
for key, at in sorted(sfx, key=lambda x: x[1]):
    proto = SFX[key]
    s, _ = clone_seg(proto); ln = proto["target_timerange"]["duration"] / US
    s["target_timerange"] = tr(at, ln)
    for t in atracks[1:]:
        if all(x["target_timerange"]["start"] + x["target_timerange"]["duration"] <= s["target_timerange"]["start"]
               or s["target_timerange"]["start"] + s["target_timerange"]["duration"] <= x["target_timerange"]["start"]
               for x in t["segments"]):
            t["segments"].append(s); break
    else:
        nt = copy.deepcopy({k: v for k, v in atracks[1].items() if k != "segments"}); nt["id"] = nid()
        nt["segments"] = [s]; T.append(nt); atracks.append(nt)
d["tracks"] = [t for t in T if t["segments"]]

# 4) 안 쓰는 소재 정리
used = set()
for t in d["tracks"]:
    for s in t["segments"]:
        used.add(s["material_id"]); used.update(s["extra_material_refs"])
for k, v in M.items():
    if isinstance(v, list) and v and isinstance(v[0], dict) and "id" in v[0] and k not in ("placeholders",):
        M[k] = [m for m in v if m["id"] in used]

d["duration"] = int(round(TOTAL * US))
out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") \
        + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
meta = f"{DRAFT}/draft_meta_info.json"
mj = json.load(open(meta)); mj["tm_duration"] = d["duration"]; json.dump(mj, open(meta, "w"), ensure_ascii=False)
print(f"총 {TOTAL:.2f}초, 컷 {len(segs)}, 자막 {len(subs)}, 박스 {len(boxes)}, 효과음 {len(sfx)}")
for i in range(len(CUTS)):
    print(f"  컷{i+1:2d} {starts[i]:6.2f}~{ends[i]:6.2f}  {CUTS[i][1]:.2f}-{CUTS[i][2]:.2f} x{CUTS[i][3]}")
for s in subs + boxes + bigs:
    a = s["target_timerange"]["start"] / US
    print(f"    {a:6.2f}~{a + s['target_timerange']['duration'] / US:6.2f} {text_of(s)}")
