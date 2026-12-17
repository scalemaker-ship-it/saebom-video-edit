"""시술명 위 하늘색 박스를 '울쎄라' 박스(캡컷에서 직접 맞춘 것)와 같은 글자 크기, 위치로 맞춘다."""
import json, glob, os
DRAFT = os.environ.get("DRAFT") or os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술")
REF, OTHERS = "턱선, 얼굴 처짐", ["탄력 저하, 잔주름", "이중턱, 턱 주변 지방", "푸석함, 잔주름"]
path = f"{DRAFT}/draft_info.json"; d = json.load(open(path))
tx = {t["id"]: t for t in d["materials"]["texts"]}
seg = {json.loads(tx[s["material_id"]]["content"])["text"]: s for t in d["tracks"] for s in t["segments"] if s["material_id"] in tx}
ref = seg[REF]; rm = tx[ref["material_id"]]; size = json.loads(rm["content"])["styles"][0]["size"]
for name in OTHERS:
    s = seg[name]; m = tx[s["material_id"]]; c = json.loads(m["content"])
    for st in c["styles"]:
        st["size"] = size
    m["content"] = json.dumps(c, ensure_ascii=False); m["font_size"] = rm["font_size"]
    s["clip"]["transform"] = dict(ref["clip"]["transform"])
    print(f"{name}: 크기 {size}, y {ref['clip']['transform']['y']:.4f}")
out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
