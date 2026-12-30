from PIL import Image
from pathlib import Path
import base64, io
for path in sorted(Path('proofs').glob('*')):
    if path.suffix not in ('.jpg','.png'):continue
    picture=Image.open(path)
    picture.thumbnail((720,540))
    f=io.BytesIO()
    picture.convert('RGB').save(f,'JPEG',quality=84)
    data=base64.b64encode(f.getvalue()).decode()
    for i in range(0,len(data),4096):
        print('PLATE',path.stem,data[i:i+4096])
