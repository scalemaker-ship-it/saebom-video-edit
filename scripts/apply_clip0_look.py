"""첫 번째 영상 컷의 색 보정(조정, HSL, 자동 보정, 색 보정)과 피부 보정을 나머지 영상 컷 전부에 복사한다.
캡컷이 저장한 현재 파일을 그대로 고치므로 캡컷에서 직접 바꾼 자막, 제목은 유지된다.
실행: DRAFT=<드래프트 폴더> python3 apply_clip0_look.py  (캡컷에서 이 프로젝트를 닫은 상태로)
"""
import json, copy, uuid, glob, os

DRAFT = os.environ.get("DRAFT") or os.path.expanduser(
    "~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술")
LOOK = ("effects", "hsl")
FLAGS = [k for k in ("enable_lut", "enable_adjust", "enable_hsl", "enable_color_curves", "enable_hsl_curves",
                     "enable_color_wheels", "enable_smart_color_adjust", "enable_color_match_adjust",
                     "enable_color_correct_adjust", "enable_adjust_mask", "enable_color_adjust_pro")]

path = f"{DRAFT}/draft_info.json"
d = json.load(open(path))
M = d["materials"]
where = {}
for k, v in M.items():
    if isinstance(v, list):
        for m in v:
            if isinstance(m, dict) and "id" in m:
                where[m["id"]] = k
byid = {m["id"]: m for k in LOOK for m in M[k]}

vsegs = sorted(next(t for t in d["tracks"] if t["type"] == "video")["segments"],
               key=lambda s: s["target_timerange"]["start"])
src = vsegs[0]
look_refs = [r for r in src["extra_material_refs"] if where.get(r) in LOOK]

for s in vsegs[1:]:
    keep = [r for r in s["extra_material_refs"] if where.get(r) not in LOOK]
    new = []
    for r in look_refs:
        m = copy.deepcopy(byid[r])
        m["id"] = str(uuid.uuid4()).upper()
        M[where[r]].append(m)
        new.append(m["id"])
    s["extra_material_refs"] = keep + new
    for k in FLAGS:
        if k in src:
            s[k] = src[k]

used = set()
for t in d["tracks"]:
    for s in t["segments"]:
        used.add(s["material_id"]); used.update(s["extra_material_refs"])
for k in LOOK:
    M[k] = [m for m in M[k] if m["id"] in used]

out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") \
        + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)


def desc(m):
    v = m.get("value")
    ap = m.get("adjust_params") or []
    if ap:
        v = ap[0].get("value")
    return f"{m.get('name') or m.get('type')}={round(v, 3) if isinstance(v, float) else v}"


print(f"컷 {len(vsegs)}개에 첫 컷 보정 {len(look_refs)}개 복사:", ", ".join(desc(byid[r]) for r in look_refs))
