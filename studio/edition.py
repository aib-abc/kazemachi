"""A companion film with a separate output namespace. Editions share only assets."""
from pathlib import Path
import os
root=Path(__file__).resolve().parent
entry=os.getenv('TIDE_ENTRY','0')=='1'
renderDir=Path('renders')/('entry' if entry else '')
workDir=Path('work')/('entry' if entry else '')
edition='入画版' if entry else '穿越版'
home=root.parent/('06_入画版' if entry else '')
bookPath=root/('landbook.json' if entry else 'flightbook.json')
for p in [renderDir,workDir,home]:
    p.mkdir(exist_ok=True,parents=True)
