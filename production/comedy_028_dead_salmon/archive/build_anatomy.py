"""Reconstruct anatomical slices from Bennett's numerical ANALYZE data."""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import struct
from urllib.request import Request, urlopen
from zipfile import ZipFile
import numpy as np
from PIL import Image

URL = 'https://prefrontal.org/files/data/SalmonMRI.zip'
DIGEST = '760347813ccf087791f9f68e6fd1447cb54c38eeff23103a70942466a0fa30af'
P = Path(__file__).resolve().parent / 'anatomy_slices'


def make(raw):
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Unexpected source archive digest')
    z = ZipFile(BytesIO(raw))
    h = z.read('SalmonMRI/hires.hdr')
    assert struct.unpack_from('<8h', h, 40)[1:5] == (256, 256, 124, 1)
    assert struct.unpack_from('<hh', h, 70) == (4, 16)
    assert np.allclose(struct.unpack_from('<8f', h, 76)[1:4], [.9375, .9375, 1.2])
    a = np.frombuffer(z.read('SalmonMRI/hires.img'), dtype='<i2').reshape(124, 256, 256)
    P.mkdir(exist_ok=True)
    def sprite(data, key):
        # One global display window; no scan-dependent threshold or activity overlays.
        mono = (np.clip((data.astype(np.float32) - 3) / 151, 0, 1)**0.86 * 255).round().astype('uint8')
        Image.fromarray(mono).save(P / (key + '.png'))
    for k in range(48, 55):
        sprite(a[k, 36:245, 49:207], f'long{k}')
    for k in (99, 105, 111, 123, 129, 135, 147, 153, 159):
        sprite(a[25:101, k, 66:197], f'cross{k}')


if __name__ == '__main__':
    parser = ArgumentParser()
    parser.add_argument('--zip', type=Path)
    args = parser.parse_args()
    raw = args.zip.read_bytes() if args.zip else urlopen(Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=25).read()
    make(raw)
