import json,glob,os,shutil,time
D=os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft/새봄 3편 보톡스OX")
src=os.path.join(D,"draft_info.json")
shutil.copy(src,f"draft_info_before_fit916_{time.strftime('%H%M')}.json")
d=json.load(open(src))
BASE,ZOOM=1.0,1.15
out=[]
for t in d["tracks"]:
    if t["type"]!="video": continue
    for s in t["segments"]:
        z=ZOOM if s["clip"]["scale"]["x"]>1.4 else BASE
        s["clip"]["scale"]={"x":z,"y":z}; s["clip"]["transform"]={"x":0.0,"y":0.0}
        out.append(z)
txt=json.dumps(d,ensure_ascii=False)
targets=[src,src+".bak"]+glob.glob(os.path.join(D,"Timelines/*/draft_info.json"))+glob.glob(os.path.join(D,"Timelines/*/draft_info.json.bak"))+glob.glob(os.path.join(D,"Timelines/*/template-2.tmp"))
for p in targets:
    if os.path.exists(p): open(p,"w").write(txt)
print(out,len(targets))
