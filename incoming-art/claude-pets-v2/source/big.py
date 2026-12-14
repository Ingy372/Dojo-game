"""Close-up check sheet for one pet: python big.py red-panda  ->  preview/_check/<pet>-big.png"""
import sys, os
from PIL import Image
pet = sys.argv[1]; S = 288; H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
cells = [('idle', 0, 4), ('idle', 0, 5), ('idle', 0, 2), ('idle', 0, 0), ('sit', 0, 4), ('sit', 0, 5), ('walk', 3, 5),
         ('happy', 8, 5), ('trick', 6, 5), ('trick', 11, 5), ('trick', 15, 5), ('trick', 19, 5), ('trick', 15, 4), ('trick', 24, 5)]
o = Image.new('RGB', (S * 7, S * 2), (112, 150, 96))
for i, (a, f, d) in enumerate(cells):
    im = Image.open(os.path.join(H, 'sprites', pet, f'pet-{pet}_pet_{a}.png')).convert('RGBA'); c = im.crop((f * S, d * S, f * S + S, d * S + S))
    o.paste(c, ((i % 7) * S, (i // 7) * S), c)
os.makedirs(os.path.join(H, 'preview', '_check'), exist_ok=True)
o.crop((0, 0, S * 7, S * 2)).save(os.path.join(H, 'preview', '_check', f'{pet}-big.png'))
