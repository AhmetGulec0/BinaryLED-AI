"""PC-only interactive inference; does not claim to communicate with Pico."""
import argparse
import torch
from train import Engine,ROOT,parse_input
p=argparse.ArgumentParser();p.add_argument('number',nargs='?');a=p.parse_args()
torch.set_num_threads(4);e=Engine(ROOT/'models/deployment.pt')
def run(text):
    n=parse_input(text);p=e.generate([f'D{n}='])[0]
    import re
    if not p['eos'] or not re.fullmatch('[01]{8}',p['raw']):
        print('INVALID MODEL OUTPUT: LEDs must be OFF',p);return
    print(p['raw'])
if a.number is not None:run(a.number)
else:
    while True:
        try:run(input('PC TinyStories / 0..255 (Ctrl-D exits): '))
        except ValueError as ex:print(ex)
        except EOFError:break
