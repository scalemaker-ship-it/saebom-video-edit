"""시술명이 나오는 컷에 '하늘색 박스 설명 + 아래 큰 시술명'을 넣는다 (레퍼런스: 분홍 박스 1만원 / 염증주사).
캡컷이 저장한 현재 파일을 고친다. 실행: python3 add_device_callouts.py (캡컷에서 프로젝트를 닫은 상태로)
"""
import json, copy, uuid, glob, os

DRAFT = os.environ.get("DRAFT") or os.path.expanduser(
    "~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술")
US = 1_000_000
BOX_COLOR = "#8EDDF7"      # 하늘색
NAME_SIZE = 14             # 말자막 9보다 크게
BOX_SIZE = 6              # 캡컷에서 울쎄라 박스로 맞춘 값
MIN_LEN = 1.0              # 너무 짧은 컷은 이 길이까지 보이게
Y_BOX, Y_NAME = -0.14527, -0.236   # 말자막 자리에 시술명, 그 위에 박스 (캡컷에서 맞춘 값)
STICKER_X = -0.62

# (자막에서 찾을 시술명 줄, 박스 설명, 큰 시술명)
DEVICES = [
    (["울쎄라"], "턱선, 얼굴 처짐", "울쎄라"),
    (["세르프 같은", "고주파 시술"], "탄력 저하, 잔주름", "세르프"),
    (["온다 리프팅"], "이중턱, 턱 주변 지방", "온다 리프팅"),
    (["리쥬란 같은 스킨부스터"], "푸석함, 잔주름", "리쥬란"),
]

path = f"{DRAFT}/draft_info.json"
d = json.load(open(path))
M = d["materials"]
texts = {t["id"]: t for t in M["texts"]}
anims = {m["id"]: m for m in M["material_animations"]}


def u16(s):
    return len(s.encode("utf-16-le")) // 2


def text_of(seg):
    return json.loads(texts[seg["material_id"]]["content"])["text"]


def nid():
    return str(uuid.uuid4()).upper()


sub_track = max((t for t in d["tracks"] if t["type"] == "text"), key=lambda t: len(t["segments"]))
subs = sorted(sub_track["segments"], key=lambda s: s["target_timerange"]["start"])
tag_seg = next(s for t in d["tracks"] if t["type"] == "text" for s in t["segments"] if text_of(s).startswith("(꿀팁"))
sub_font = json.loads(texts[subs[0]["material_id"]]["content"])["styles"][0]["font"]


def end(s):
    return s["target_timerange"]["start"] + s["target_timerange"]["duration"]


def make(proto, text, start, length, y, size, color, box):
    s = copy.deepcopy(proto); s["id"] = nid()
    m = copy.deepcopy(texts[proto["material_id"]]); m["id"] = nid()
    c = json.loads(m["content"])
    st = copy.deepcopy(c["styles"][0])
    st["range"] = [0, u16(text)]; st["size"] = size; st["font"] = copy.deepcopy(sub_font)
    st["fill"]["content"]["solid"]["color"] = color
    st.pop("italic", None)
    if box:
        st.pop("strokes", None); st.pop("shadows", None)
    c["styles"] = [st]; c["text"] = text
    m["content"] = json.dumps(c, ensure_ascii=False)
    m["font_size"] = float(size)
    if box:
        m.update(background_color=BOX_COLOR, background_alpha=1.0, background_style=2,
                 background_round_radius=0.0, has_shadow=False, border_width=0.0)
    if "words" in m:
        m["words"] = {"start_time": [], "end_time": [], "text": []}
    M["texts"].append(m); texts[m["id"]] = m
    refs = []
    for r in s["extra_material_refs"]:
        if r in anims:
            a = copy.deepcopy(anims[r]); a["id"] = nid(); M["material_animations"].append(a); refs.append(a["id"])
    s["extra_material_refs"] = refs
    s["material_id"] = m["id"]
    s["target_timerange"] = {"start": start, "duration": length}
    s["clip"]["transform"] = {"x": 0.0, "y": y}
    s["clip"]["scale"] = {"x": 1.0, "y": 1.0}
    return s


box_track = {k: copy.deepcopy(v) for k, v in sub_track.items() if k != "segments"}
box_track.update(id=nid(), segments=[])
name_track = {k: copy.deepcopy(v) for k, v in sub_track.items() if k != "segments"}
name_track.update(id=nid(), segments=[])

ri = max(s["render_index"] for t in d["tracks"] for s in t["segments"]) + 1
log = []
for lines, desc, name in DEVICES:
    hit = [s for s in subs if text_of(s) in lines]
    if not hit:
        log.append(f"못 찾음: {lines}"); continue
    a, b = hit[0]["target_timerange"]["start"], end(hit[-1])
    b = max(b, a + int(MIN_LEN * US))
    for s in hit:                       # 시술명 말자막은 큰 시술명으로 대체
        sub_track["segments"].remove(s); subs.remove(s)
    for s in subs:                      # 늘어난 구간과 겹치는 다음 자막은 시작을 늦춤
        st, en = s["target_timerange"]["start"], end(s)
        if st < b and en > a:
            if en <= b:
                sub_track["segments"].remove(s)
            elif en - b < int(0.5 * US):   # 너무 짧아지면 다음 자막과 한 줄로 합친다
                nxt = subs[subs.index(s) + 1]
                tm = texts[nxt["material_id"]]; c = json.loads(tm["content"])
                c["text"] = text_of(s) + " " + c["text"]
                c["styles"][0]["range"] = [0, u16(c["text"])]
                tm["content"] = json.dumps(c, ensure_ascii=False)
                nxt["target_timerange"] = {"start": b, "duration": end(nxt) - b}
                sub_track["segments"].remove(s)
            else:
                s["target_timerange"] = {"start": b, "duration": en - b}
    bx = make(tag_seg, desc, a, b - a, Y_BOX, BOX_SIZE, [0, 0, 0], True); bx["render_index"] = ri; ri += 1
    nm = make(subs[0], name, a, b - a, Y_NAME, NAME_SIZE, [1, 1, 1], False); nm["render_index"] = ri; ri += 1
    box_track["segments"].append(bx); name_track["segments"].append(nm)
    log.append(f"{name}: {a / US:.2f}~{b / US:.2f}초  박스 '{desc}'")

d["tracks"] += [box_track, name_track]

# 숫자 스티커는 박스와 겹치지 않게 왼쪽으로
stickers = {m["id"]: m for m in M["stickers"]}
for t in d["tracks"]:
    if t["type"] == "sticker":
        for s in t["segments"]:
            if "Number" in (stickers.get(s["material_id"], {}).get("name") or ""):
                s["clip"]["transform"]["x"] = STICKER_X

# '(하나 더!)'가 리쥬란 시술명과 겹치면 리쥬란 앞에서 끊는다
for t in d["tracks"]:
    for s in t["segments"]:
        if t["type"] == "text" and text_of(s) == "(하나 더!)":
            for nm in name_track["segments"]:
                if s["target_timerange"]["start"] < nm["target_timerange"]["start"] < end(s):
                    s["target_timerange"]["duration"] = nm["target_timerange"]["start"] - s["target_timerange"]["start"]

out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") \
        + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print("\n".join(log))
