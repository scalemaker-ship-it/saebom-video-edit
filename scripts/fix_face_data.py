"""첫 컷 보정을 복사한 뒤 생긴 검은 화면 대응.
복사된 피부 보정 효과가 첫 컷의 얼굴 인식 데이터 폴더(video/figure_algorithm/<첫 컷 id>)를 그대로 가리키고 있어서,
2번째 컷부터는 경로를 비워 캡컷이 컷마다 얼굴 인식을 새로 하게 한다. 캡컷에서 프로젝트를 닫고 실행."""
import json, glob, os
DRAFT = os.environ.get("DRAFT") or os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 2편 4050시술")
path = f"{DRAFT}/draft_info.json"; d = json.load(open(path))
E = {m["id"]: m for m in d["materials"]["effects"]}
vs = sorted([t for t in d["tracks"] if t["type"] == "video"][0]["segments"], key=lambda s: s["target_timerange"]["start"])
n = 0
for s in vs[1:]:
    for r in s["extra_material_refs"]:
        e = E.get(r)
        if e and e.get("algorithm_artifact_path"):
            e["algorithm_artifact_path"] = ""; n += 1
out = json.dumps(d, ensure_ascii=False)
for p in [path, f"{DRAFT}/draft_info.json.bak"] + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json") + glob.glob(f"{DRAFT}/Timelines/*/draft_info.json.bak") + glob.glob(f"{DRAFT}/Timelines/*/template-2.tmp"):
    open(p, "w").write(out)
print(f"컷 {len(vs)-1}개, 얼굴 데이터 경로 {n}개 비움")
