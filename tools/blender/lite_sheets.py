"""The phone copy of the texture sheets: assets/lite/sheets.glb, half size, and the two byte counts in js/data/sizes.js. Each sheet is cut to 256 colours, and packed as lossless WebP: a third less to fetch. Run after tiles.py whenever a sheet is added or changed.  python lite_sheets.py"""
import io, json, os, re, struct, cv2, numpy as np
from PIL import Image
R = os.path.dirname(os.path.abspath(__file__)) + '/../../'
def main():
    d = open(R + 'assets/london/sheets.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; F = json.loads(d[20:20 + n])['extras']['files']; b = d[28 + n:]; p = []
    for k in ('atlas', 'mask'):
        o, l = F[k]; im = cv2.imdecode(np.frombuffer(b[o:o + l], np.uint8), -1); im = cv2.resize(im, (im.shape[1] // 2, im.shape[0] // 2), interpolation=cv2.INTER_AREA)
        if k == 'atlas':
            for y in range(0, im.shape[0], 256):
                for x in range(0, im.shape[1], 256): im[y:y + 256, x:x + 256] = np.asarray(Image.fromarray(im[y:y + 256, x:x + 256]).quantize(256, Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB'))
        o = io.BytesIO(); Image.fromarray(im if im.ndim == 2 else im[..., ::-1]).save(o, 'WEBP', lossless=True, quality=60, method=4); p.append(o.getvalue())
    B = p[0] + p[1]; B += b'\0' * (-len(B) % 4); T = json.dumps(dict(asset=dict(version='2.0', generator='lite_sheets.py'), extras=dict(files=dict(atlas=[0, len(p[0])], mask=[len(p[0]), len(p[1])])), buffers=[dict(byteLength=len(B))])).encode(); T += b' ' * (-len(T) % 4)
    out = struct.pack('<4sIIII', b'glTF', 2, 28 + len(T) + len(B), len(T), 0x4E4F534A) + T + struct.pack('<II', len(B), 0x004E4942) + B; open(R + 'assets/lite/sheets.glb', 'wb').write(out)
    f = R + 'js/data/sizes.js'; s = open(f, encoding='utf8').read(); v = iter((len(d), len(out))); s = re.sub(r'"sheets": \d+', lambda m: f'"sheets": {next(v)}', s); open(f, 'w', encoding='utf8', newline='\n').write(s); print('full', len(d), 'phone', len(out))
if __name__ == '__main__': main()
