from pathlib import Path
import shutil
root=Path(__file__).resolve().parents[1]
shutil.copyfile(root/'firmware/BinaryLED.ino',root/'sketch.ino')
for name in ['tiny_runtime.cpp','tiny_runtime.h','protocol.h','model_data.h']:
    shutil.copyfile(root/'firmware'/name,root/name)
print('Wokwi root package ready; compilation/simulation must be verified separately.')
