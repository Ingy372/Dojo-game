"""Check sheet of one pet's trick, front-left view, 12 frames spread over it: python big.py red-panda -> preview/_check/<pet>-trick.png"""
import sys, os, json
from PIL import Image
pet = sys.argv[1]; S = 288; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
n = json.load(open(os.path.join(H, 'sprites', pet, f'pet-{pet}.json')))['animations']['trick']['frames']
im = Image.open(os.path.join(H, 'sprites', pet, f'pet-{pet}_pet_trick.png')).convert('RGBA')
o = Image.new('RGB', (S * 6, S * 2), (112, 150, 96))
for i in range(12):
    f = round(i * (n - 1) / 11); c = im.crop((f * S, 5 * S, f * S + S, 6 * S)); o.paste(c, ((i % 6) * S, (i // 6) * S), c)
os.makedirs(os.path.join(H, 'preview', '_check'), exist_ok=True)
o.resize((S * 3, S), Image.LANCZOS).save(os.path.join(H, 'preview', '_check', f'{pet}-trick.png'))
