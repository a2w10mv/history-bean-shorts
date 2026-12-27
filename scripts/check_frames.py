"""python check_frames.py <frames_dir> <NF>
Renames unreadable / wrong-size PNGs to .broken (never deletes) so the next render redoes them,
then prints missing frame ranges. Works with OpenCV, Pillow, or pure-Python PNG header check."""
import sys, os, glob, struct

def check_png(path):
    try:
        import cv2
        im = cv2.imread(path)
        return im is not None and im.shape[:2] == (1920, 1080)
    except ImportError:
        pass
    try:
        from PIL import Image
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            return im.size == (1080, 1920)
    except Exception:
        pass
    try:
        with open(path, 'rb') as f:
            hdr = f.read(24)
            if len(hdr) < 24 or hdr[:8] != b'\x89PNG\r\n\x1a\n':
                return False
            w, h = struct.unpack('>II', hdr[16:24])
            f.seek(-12, os.SEEK_END)
            return (w, h) == (1080, 1920) and b'IEND' in f.read(12)
    except Exception:
        return False

D, NF = sys.argv[1], int(sys.argv[2])
bad = []
for p in glob.glob(os.path.join(D, '*.png')):
    if not check_png(p): bad.append(p)
for p in bad: os.replace(p, p+'.broken')
have = {int(os.path.basename(p)[:5]) for p in glob.glob(os.path.join(D, '*.png'))}
miss = [i for i in range(NF) if i not in have]; rs = []
for m in miss:
    if rs and m == rs[-1][1]+1: rs[-1][1] = m
    else: rs.append([m, m])
print(f'broken set aside: {len(bad)}  present: {len(have)}/{NF}  missing: {len(miss)}')
if rs: print('missing ranges:', ', '.join(f'{a}-{b}' for a, b in rs))
