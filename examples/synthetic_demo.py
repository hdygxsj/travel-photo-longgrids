#!/usr/bin/env python3
"""Generate a nine-image demonstration using only procedural shapes, never photos."""
import argparse
import importlib.util
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    'center_cover', ROOT/'skills/travel-photo-longgrids/scripts/center_cover.py')
center_cover = importlib.util.module_from_spec(spec)
spec.loader.exec_module(center_cover)


def build(output, width=320):
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    tiles = output/'tiles'
    images = output/'long-images'
    tiles.mkdir(exist_ok=True)
    images.mkdir(exist_ok=True)
    palette = [(37, 103, 95), (77, 123, 98), (139, 157, 117),
               (54, 127, 139), (198, 163, 93), (111, 148, 160),
               (74, 102, 79), (130, 156, 143), (185, 156, 111)]
    cover = Image.new('RGB', (3*width, 3*width))
    draw = ImageDraw.Draw(cover)
    for i, color in enumerate(palette):
        x, y = (i % 3)*width, (i//3)*width
        draw.rectangle((x, y, x+width-1, y+width-1), fill=color)
        draw.text((x+width//2, y+width//2), str(i+1), fill='white', anchor='mm')
    # The diagonal connects all tiles, making ordering and misalignment visible.
    draw.line((0, 3*width-1, 3*width-1, 0), fill=(237, 230, 204), width=max(4, width//12))
    entries = []
    layouts = []
    for i in range(9):
        tile = cover.crop(((i % 3)*width, (i//3)*width,
                           (i % 3+1)*width, (i//3+1)*width))
        tile_path = tiles/f'{i+1:02}.png'
        tile.save(tile_path)
        heights = [width*(6+(j+i) % 4)//10 for j in range(6)]
        layout = center_cover.plan(width, heights, closing_count=2,
                                   header=30, footer=12, gap=4)
        canvas = Image.new('RGB', (width, layout['height']), (247, 244, 235))
        draw = ImageDraw.Draw(canvas)
        draw.text((8, 9), f'CHAPTER {i+1:02}', fill=(40, 70, 60))
        for j, (y, h) in enumerate(zip(layout['band_y'], heights)):
            color = tuple(min(235, v+35+j*7) for v in palette[i])
            draw.rectangle((0, y, width-1, y+h-1), fill=color)
            draw.text((12, y+12), f'SYNTHETIC BAND {j+1}', fill=(20, 40, 35))
            draw.line((0, y+h-1, width-1, y), fill=(247, 244, 235), width=3)
        canvas.paste(tile, (0, layout['core_y']))
        image_path = images/f'{i+1:02}.jpg'
        canvas.save(image_path, quality=97, subsampling=0)
        entries.append({'image': str(image_path.relative_to(output)),
                        'tile': str(tile_path.relative_to(output))})
        layouts.append(layout)
    manifest = output/'manifest.json'
    manifest.write_text(json.dumps(entries, indent=2)+'\n')
    (output/'layout.json').write_text(json.dumps(layouts, indent=2)+'\n')
    report = center_cover.verify(manifest, output/'actual-center-grid.jpg')
    if not report['passed']:
        raise RuntimeError('Synthetic exported JPEGs did not pass cover verification.')
    return manifest


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', default='outputs/demo')
    args = parser.parse_args()
    print(build(args.output))
