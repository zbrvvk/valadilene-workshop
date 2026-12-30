import runpy,sys
from pathlib import Path
src = 'street.py' if sys.argv[-1]=='885' else 'bridge4.py'
runpy.run_path(str(Path(__file__).with_name(src)))
