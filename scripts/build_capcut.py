"""새봄 2편(40, 50대 시술) 캡컷 드래프트 조립: 오산 템플릿 스타일.
'새봄 2편 4050시술' 드래프트(오산 템플릿 복제 + 영상 1컷)를 받아 전체 타임라인을 다시 짠다.
실행: python3 build_capcut.py  (캡컷에서 이 프로젝트를 열어 두지 말 것)
"""
import json, copy, uuid, glob, os, subprocess

DRAFT = os.environ.get("DRAFT") or os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술")
BASE = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술/media")
FILES = {"A": f"{BASE}/20261212_152014_1080_soft.mov", "B": f"{BASE}/20261212_151630_1080_soft.mov"}
SPEED = 1.05
US = 1_000_000

# (파일, 원본 시작, 원본 끝, 확대, [(자막, 원본 시작)])
CUTS = [
    ("A", 1.28, 4.75, 1.0, []),  # 질문은 Q 박스로 대신
    ("A", 4.98, 6.15, 1.0, [("제가 지금부터", 4.98), ("정해드릴게요", 5.55)]),
    ("A", 16.85, 18.72, 1.0, [("턱선이 무너지고", 16.85), ("얼굴이 아래로 처진다?", 17.72)]),
    ("A", 18.98, 19.45, 1.15, [("울쎄라", 18.98)]),
    ("A", 28.20, 30.95, 1.0, [("피부가 전체적으로", 28.20), ("탄력이 떨어지고", 29.06), ("잔주름이 늘었다?", 29.94)]),
    ("A", 31.07, 32.40, 1.15, [("세르프 같은", 31.07), ("고주파 시술", 31.62)]),
    ("A", 35.15, 37.28, 1.0, [("이중턱이나", 35.15), ("턱 주변에 지방이 많다?", 35.74)]),
    ("A", 37.28, 38.00, 1.15, [("온다 리프팅", 37.28)]),
    ("B", 77.98, 80.30, 1.0, [("피부가 푸석푸석해지고", 77.98), ("잔주름이 많다", 79.45)]),
    ("B", 80.63, 81.80, 1.15, [("리쥬란 같은 스킨부스터", 80.63)]),
    ("A", 41.15, 46.62, 1.0, [("반대로 얼굴이", 41.15), ("이미 많이 꺼져 있거나", 41.96), ("볼륨이 부족하다고 하면", 43.30),
                              ("강력한 리프팅 시술은", 44.58), ("추천하지 않습니다", 45.78)]),
    ("A", 59.72, 63.98, 1.0, [("볼륨이 부족한 건지", 59.72), ("지방이 많은 건지", 61.00), ("처진 건지는", 62.04), ("구분이 필요합니다", 63.12)]),
    ("A", 64.58, 66.88, 1.0, [("40대, 50대라고", 64.58), ("다 같은 시술을", 65.50), ("받는 건 아닙니다", 66.24)]),
]

TITLE = ("👩🏻40, 50대 시술👩🏻", "딱 골라 드림")
NAME = "오명훈 원장"
QTEXT = "Q. 40, 50대는\n어떤 시술 받아야 할까요?"


def nid():
    return str(uuid.uuid4()).upper()


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def dur(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                         capture_output=True, text=True).stdout
    return float(out)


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


def clone_seg(seg, mat_key):
    """세그먼트와 소재, 부가 소재를 새 id로 복제."""
    s = copy.deepcopy(seg)
    s["id"] = nid()
    m = copy.deepcopy(get(seg["material_id"]))
    m["id"] = nid()
    M[mat_key].append(m)
    where[m["id"]] = mat_key
    s["material_id"] = m["id"]
    refs = []
    for r in seg["extra_material_refs"]:
        k = where.get(r)
        if not k:
            continue
        x = copy.deepcopy(get(r))
        x["id"] = nid()
        M[k].append(x)
        where[x["id"]] = k
        refs.append(x["id"])
    s["extra_material_refs"] = refs
    return s, m


def tr(sec_start, sec_dur):
    a = int(round(sec_start * US)); b = int(round((sec_start + sec_dur) * US))
    return {"start": a, "duration": b - a}


T = d["tracks"]
# 템플릿 견본 세그먼트 (트랙 번호 대신 내용으로 찾음)
def find_seg(pred):
    for ti, t in enumerate(T):
        for s in t["segments"]:
            if pred(t, s):
                return ti, s
    raise KeyError


def text_of(s):
    return json.loads(get(s["material_id"])["content"])["text"]


def is_text(t, s, key):
    return t["type"] == "text" and key in text_of(s)


def is_sticker(t, s, key):
    return t["type"] == "sticker" and key in (get(s["material_id"]).get("name") or "")


# 영상 견본: 템플릿의 복합 클립이 아니라 일반 가져오기 영상(1214 프로젝트)을 쓴다
_ref = json.load(open(os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/1214/draft_info.json")))
_rw = {}
for k, v in _ref["materials"].items():
    if isinstance(v, list):
        for m in v:
            if isinstance(m, dict) and "id" in m:
                _rw[m["id"]] = (k, m)
vid_proto = copy.deepcopy(next(t for t in _ref["tracks"] if t["type"] == "video")["segments"][0])
for r in [vid_proto["material_id"]] + vid_proto["extra_material_refs"]:
    if r in _rw and r not in where:
        k, m = _rw[r]
        M.setdefault(k, []).append(copy.deepcopy(m))
        where[r] = k
# 1214(루원)에 걸린 색 보정, 얼굴 보정은 빼고 속도, 캔버스 같은 기본 소재만 남긴다 (색감은 편집용 파일에 입힘)
vid_proto["extra_material_refs"] = [r for r in vid_proto["extra_material_refs"]
                                    if r in where and where[r] not in ("effects", "hsl")]
_osan = json.load(open(os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/오산 템플릿/draft_info.json")))
_ow = {}
for k, v in _osan["materials"].items():
    if isinstance(v, list):
        for m in v:
            if isinstance(m, dict) and "id" in m:
                _ow[m["id"]] = (k, m)
_oseg = next(t for t in _osan["tracks"] if t["type"] == "video")["segments"][0]
for r in _oseg["extra_material_refs"]:
    k, m = _ow.get(r, (None, None))
    if k == "effects" and m.get("type") in ("figure", "makeup_root"):
        if r not in where:
            M["effects"].append(copy.deepcopy(m))
            where[r] = "effects"
        vid_proto["extra_material_refs"].append(r)
print("얼굴 보정:", [(_ow[r][1].get("name"), _ow[r][1].get("value")) for r in _oseg["extra_material_refs"]
                 if _ow.get(r, ("",))[0] == "effects" and _ow[r][1].get("type") == "figure"])
for k in ("enable_adjust", "enable_lut", "enable_smart_color_adjust", "enable_hsl", "enable_color_wheels",
          "enable_color_curves", "enable_hsl_curves", "enable_color_match_adjust", "enable_color_correct_adjust",
          "enable_color_adjust_pro"):
    if k in vid_proto:
        vid_proto[k] = False
TI_TITLE, title_proto = find_seg(lambda t, s: is_text(t, s, "치과의사 아빠의"))
TI_TAG, q_proto = find_seg(lambda t, s: is_text(t, s, "Q. 자녀를"))
_, tag_proto = find_seg(lambda t, s: is_text(t, s, "꿀팁 저장"))
TI_NAME, name_proto = find_seg(lambda t, s: text_of(s) == "치과의사 아빠" if t["type"] == "text" else False)
TI_SPIRAL, spiral_proto = find_seg(lambda t, s: is_sticker(t, s, "Spiral"))
TI_SUB, sub_proto = find_seg(lambda t, s: is_text(t, s, "오산에서 치과"))
TI_N1, n1 = find_seg(lambda t, s: is_sticker(t, s, "Number 1"))
_, n2 = find_seg(lambda t, s: is_sticker(t, s, "Number 2"))
TI_N3, n3 = find_seg(lambda t, s: is_sticker(t, s, "Number 3"))
_, cats_proto = find_seg(lambda t, s: is_sticker(t, s, "cats"))
num_proto = {1: n1, 2: n2, 3: n3}
aud = {}
for t in T:
    if t["type"] == "audio":
        for s in t["segments"]:
            n = get(s["material_id"]).get("name", "")
            aud.setdefault(n.split("(")[0].strip(), s)
SFX_TYPE, SFX_POP, SFX_PICO, SFX_DING, SFX_CLICK = (aud["PC typing keyboard Kacha"], aud["pop!"],
                                                    aud["Picorin ↑ 1"], aud["门铃声叮咚15"], aud["Mouse click sound"])

# 1) 영상
real = {k: dur(v) for k, v in FILES.items()}
segs, t0, starts = [], 0.0, []
for f, a, b, sc, _ in CUTS:
    s, m = clone_seg(vid_proto, "videos")
    m.update(path=FILES[f], material_name=os.path.basename(FILES[f]), width=1080, height=1920,
             duration=int(real[f] * US), local_material_id=str(uuid.uuid4()),
             unique_id=uuid.uuid4().hex, category_name="local", extra_type_option=0)
    tl = round((b - a) / SPEED * US) / US
    s["source_timerange"] = {"start": int(round(a * US)), "duration": int(round(tl * SPEED * US))}
    s["target_timerange"] = tr(t0, tl)
    s["speed"] = SPEED
    for r in s["extra_material_refs"]:
        if where[r] == "speeds":
            get(r)["speed"] = SPEED
    s["clip"]["scale"] = {"x": sc, "y": sc}
    s["volume"] = 1.0
    starts.append(t0)
    segs.append(s)
    t0 = (s["target_timerange"]["start"] + s["target_timerange"]["duration"]) / US
TOTAL = t0
T[0]["segments"] = segs
ends = starts[1:] + [TOTAL]


def tl_of(i, src):
    f, a, b, _, _ = CUTS[i]
    return starts[i] + (src - a) / SPEED


# 2) 텍스트 도우미
ri = [15000]


def text_seg(proto, text, at, length, styles_fn=None):
    s, m = clone_seg(proto, "texts")
    c = json.loads(m["content"])
    st0 = c["styles"]
    if styles_fn:
        c["styles"] = styles_fn(st0)
    else:
        st = copy.deepcopy(st0[0])
        st["range"] = [0, u16(text)]
        c["styles"] = [st]
    c["text"] = text
    m["content"] = json.dumps(c, ensure_ascii=False)
    if "words" in m:
        m["words"] = {"start_time": [], "end_time": [], "text": []}
    s["target_timerange"] = tr(at, length)
    s["render_index"] = ri[0]
    ri[0] += 1
    return s


def title_styles(st0):
    l1, l2 = TITLE
    a = copy.deepcopy(st0[0]); a["range"] = [0, u16(l1)]
    nl = copy.deepcopy(st0[1]); nl["range"] = [u16(l1), u16(l1) + 1]
    b = copy.deepcopy(st0[2]); b["range"] = [u16(l1) + 1, u16(l1) + 1 + u16(l2)]
    return [a, nl, b]


_title = text_seg(title_proto, TITLE[0] + "\n" + TITLE[1], 0, TOTAL, title_styles)
# 제목은 캡컷에서 직접 바꾼 설정(부크크 명조 Bold 20, 둘째 줄 #6AFFFA)을 그대로 쓴다
_user_title = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "title_material_user.json")))
_tm = get(_title["material_id"])
_keep_id = _tm["id"]
_tm.clear(); _tm.update(copy.deepcopy(_user_title)); _tm["id"] = _keep_id
T[TI_TITLE]["segments"] = [_title]

# Q 박스 + 강조 박스 (같은 트랙)
tags = [text_seg(q_proto, QTEXT, 0, ends[0])]
TAGS = [  # (문구, 시작 컷, 끝 컷(포함), 효과음)
    ("(꿀팁 저장 저장!!)", 1, 1, SFX_PICO),
    ("(하나 더!)", 8, 9, SFX_PICO),
    ("(꺼진 얼굴엔 강한 리프팅 X)", 10, 10, SFX_CLICK),
    ("(나이보다 피부 상태가 먼저!)", 12, 12, SFX_CLICK),
]
sfx = [(SFX_TYPE, 0.0)]
for text, i, j, fx in TAGS:
    tags.append(text_seg(tag_proto, text, starts[i], ends[j] - starts[i]))
    sfx.append((fx, starts[i]))
T[TI_TAG]["segments"] = tags

# 이름표 + 나선 화살표
NAME_LEN = min(2.6333, ends[0])
T[TI_NAME]["segments"] = [text_seg(name_proto, NAME, 0, NAME_LEN)]


def sticker(proto, at, length):
    s, _ = clone_seg(proto, "stickers")
    s["target_timerange"] = tr(at, length)
    s["render_index"] = ri[0]
    ri[0] += 1
    return s


T[TI_SPIRAL]["segments"] = [sticker(spiral_proto, 0, NAME_LEN)]

# 자막 (경계는 받아쓰기 시간 ±0.25초 안에서 음성이 가장 작은 지점으로 보정)
import sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from onset import env
WAV = {"A": "152014", "B": "151630"}
_here = os.path.dirname(os.path.abspath(__file__))


def snap(f, t, a, b):
    cwd = os.getcwd(); os.chdir(_here)
    e = env(WAV[f]); os.chdir(cwd)
    lo, hi = max(int((t - 0.25) * 100), int(a * 100)), min(int((t + 0.25) * 100), int(b * 100) - 10)
    if hi <= lo:
        return t
    i = lo + int(np.argmin(e[lo:hi]))
    return i / 100


for k, c in enumerate(CUTS):
    f, a, b, sc, lines = c
    CUTS[k] = (f, a, b, sc, [(txt, src if j == 0 else snap(f, src, a, b)) for j, (txt, src) in enumerate(lines)])
subs = []
for i, (f, a, b, sc, lines) in enumerate(CUTS):
    for k, (txt, src) in enumerate(lines):
        st = tl_of(i, max(src, a))
        en = tl_of(i, lines[k + 1][1]) if k + 1 < len(lines) else ends[i]
        subs.append(text_seg(sub_proto, txt, st, en - st))
T[TI_SUB]["segments"] = subs

# 숫자 스티커 1, 2, 3 (울쎄라, 세르프, 온다) + 딩동
NUMS = [(1, 2, 3), (2, 4, 5), (3, 6, 7)]
nseg = []
for n, i, j in NUMS:
    nseg.append(sticker(num_proto[n], starts[i], ends[j] - starts[i]))
    sfx.append((SFX_DING, starts[i]))
T[TI_N1]["segments"] = nseg[:2]
T[TI_N3]["segments"] = [sticker(cats_proto, starts[1], ends[1] - starts[1]), nseg[2]]

# 장비명 확대 컷에 팝
for i, c in enumerate(CUTS):
    if c[3] > 1.0:
        sfx.append((SFX_POP, starts[i]))

# 3) 효과음 트랙 배치 (겹치지 않게)
atracks = [t for t in T if t["type"] == "audio"]
for t in atracks:
    t["segments"] = []
for proto, at in sorted(sfx, key=lambda x: x[1]):
    s, m = clone_seg(proto, "audios")
    ln = proto["target_timerange"]["duration"] / US
    s["target_timerange"] = tr(at, ln)
    for t in atracks:
        if all(x["target_timerange"]["start"] + x["target_timerange"]["duration"] <= s["target_timerange"]["start"]
               or s["target_timerange"]["start"] + ln * US <= x["target_timerange"]["start"] for x in t["segments"]):
            t["segments"].append(s)
            break
d["tracks"] = [t for t in T if t["segments"]]

# 4) 쓰지 않는 소재 정리 (스크린샷, 원본 사운드, 옛 컴파운드)
used = set()
for t in d["tracks"]:
    for s in t["segments"]:
        used.add(s["material_id"]); used.update(s["extra_material_refs"])
for k in ["videos", "texts", "stickers", "audios", "material_animations", "speeds", "drafts", "canvases",
          "placeholder_infos", "sound_channel_mappings", "vocal_separations", "beats", "material_colors", "effects", "hsl", "loudnesses"]:
    M[k] = [m for m in M[k] if m["id"] in used]

d["duration"] = int(round(TOTAL * US))
out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") \
        + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
meta = f"{DRAFT}/draft_meta_info.json"
mj = json.load(open(meta)); mj["tm_duration"] = d["duration"]; json.dump(mj, open(meta, "w"), ensure_ascii=False)
print(f"총 {TOTAL:.2f}초, 컷 {len(segs)}, 자막 {len(subs)}, 효과음 {len(sfx)}")
for i, s in enumerate(starts):
    print(f"  컷{i+1:2d} {s:6.2f}~{ends[i]:6.2f}  {CUTS[i][0]} {CUTS[i][1]:.2f}-{CUTS[i][2]:.2f}  x{CUTS[i][3]}")
