"""Repack the supplied city exports. Run with the city project's root as argument."""
from pathlib import Path
import gzip,shutil,sys
base=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]/'game'/'realms'
out.mkdir(exist_ok=True)
for name,src in [('gate','希干希纳区_基础色.glb'),('day','续作_墙内一日/墙内一日_动画.glb'),('wheat','扩建_麦风里/麦风里_动画.glb')]:
    with (base/src).open('rb') as f,gzip.GzipFile(str(out/('wall-'+name+'.bin')),'wb',compresslevel=6,mtime=0) as g:
        shutil.copyfileobj(f,g)
shutil.copyfile(base/'UE5发布工作区/CitadelOnline/dist/assets/monuments.bin',out/'wall-outer.bin')
