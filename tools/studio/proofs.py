from pathlib import Path
import base64, subprocess
for f in sorted(Path('proofs').glob('*')):
    if f.suffix not in ('.png','.jpg'):
        continue
    preview=subprocess.check_output(['convert',str(f),'-resize','720x540>','-quality','81','jpg:-'])
    print('PLATE',f.stem,base64.b64encode(preview).decode())
