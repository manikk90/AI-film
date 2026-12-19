"""Search the 630 Peter Gostev studies. License in assets/atlas-LICENSE.txt."""
from pathlib import Path
import json,sys,re,os
base=Path(__file__).resolve().parents[1]
rows=json.loads((base/"references/styles.json").read_text())
if len(sys.argv)<3:raise SystemExit("find WORDS | show ID | extract ID NEW_DIRECTORY")
op=sys.argv[1]
if op=="find":
    words=set(re.findall(r"\w+"," ".join(sys.argv[2:]).lower()))
    def score(r):
        tokens=lambda t:set(re.findall(r"\w+",t.lower()))
        return 2*len(words & tokens(r[1]))+len(words & tokens(" ".join(r[2:])))
    for r in sorted(rows,key=score,reverse=True)[:3]:
        if score(r):print(r[0],r[1],r[2])
    sys.exit()
i=int(sys.argv[2])
if not 1<=i<=630:raise SystemExit("Choose 1 through 630")
if op=="show":
    print(*rows[i-1],sep="\n")
    sys.exit()
if op!="extract" or len(sys.argv)!=4:raise SystemExit("extract ID NEW_DIRECTORY")
import zipfile,hashlib,tempfile,subprocess,sys
src=Path(os.environ.get("MOTION_ATLAS","MotionAtlas630.zip"))
if hashlib.sha256(src.read_bytes()).hexdigest()!="84539c8bd2f26031ced55144eb22c4448206febb0004f722aa0c18e9e9d2163d":
    raise SystemExit("Atlas integrity check failed")
with tempfile.TemporaryDirectory() as t:
    with zipfile.ZipFile(src) as z:
        for item in z.infolist():
            if item.filename.startswith(("code-to-video-cpp/library/","code-to-video-cpp/scripts/")):
                dest=Path(z.extract(item,t))
                if item.filename.endswith(".sh"):
                    dest.chmod(0o755)
    sys.exit(subprocess.call([sys.executable,str(Path(t)/"code-to-video-cpp/scripts/styles.py"),*sys.argv[1:]]))
