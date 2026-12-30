from pathlib import Path
import base64, subprocess
for f in sorted(Path('proofs').rglob('*')):
    if f.suffix not in ('.png','.jpg'):
        continue
    preview=subprocess.check_output(['convert',str(f),'-resize','720x540>','-quality','83','jpg:-'])
    data=base64.b64encode(preview).decode()
    for i in range(0,len(data),4096):
        print('PLATE',f.stem, data[i:i+4096])
