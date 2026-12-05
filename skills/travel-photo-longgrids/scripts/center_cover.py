#!/usr/bin/env python3
"""Plan centered long-image covers and verify exported JPEG center crops."""
import argparse
import json
from pathlib import Path


def plan(width, heights, closing_count=0, header=130, footer=36, gap=14,
         min_cover_ratio=1.75, guard_ratio=0.25):
    if width <= 0 or not heights or any(h <= 0 for h in heights):
        raise ValueError('Width and frame heights must be positive.')
    if not 0 <= closing_count <= len(heights):
        raise ValueError('closing-count must be between zero and frame count.')
    if min(header, footer, gap, guard_ratio) < 0 or min_cover_ratio < 1:
        raise ValueError('Margins must be nonnegative; min-cover-ratio must be >=1.')
    n = len(heights)

    def wings(k):
        top = header + sum(heights[:k]) + gap * k
        bottom = sum(heights[k:]) + gap * max(0, n-k-1) + footer
        return top, bottom

    # A closing group block must stay entirely below the cover.
    split = min(range(n-closing_count+1), key=lambda k: abs(wings(k)[0]-wings(k)[1]))
    top, bottom = wings(split)
    guard = round(width * guard_ratio)
    cover_h = max(round(width * min_cover_ratio), width + abs(top-bottom) + 2*guard)
    height = top + cover_h + bottom
    if (height-width) % 2:
        cover_h += 1
        height += 1
    core_y = (height-width)//2
    assert core_y-top >= guard
    assert top+cover_h-core_y-width >= guard
    positions = []
    y = header
    for h in heights[:split]:
        positions.append(y)
        y += h+gap
    assert y == top
    y = top+cover_h
    for h in heights[split:]:
        positions.append(y)
        y += h+gap
    return dict(width=width, height=height, split_after_band=split,
                cover_y=top, cover_height=cover_h, core_y=core_y,
                core_size=width, core_y_in_panel=core_y-top,
                guard=guard, band_y=positions)


def verify(manifest, preview=None, max_mae=2.5, preview_cell=600):
    from PIL import Image, ImageChops, ImageOps, ImageStat
    manifest = Path(manifest).resolve()
    entries = json.loads(manifest.read_text())
    if not isinstance(entries, list) or len(entries) != 9:
        raise ValueError('Manifest must contain exactly nine image/tile pairs in row-major order.')
    if max_mae < 0 or preview_cell <= 0:
        raise ValueError('max-mae must be nonnegative; preview-cell must be positive.')
    mosaic = Image.new('RGB', (preview_cell*3, preview_cell*3))
    results = []
    for i, entry in enumerate(entries):
        image_path = (manifest.parent / entry['image']).resolve()
        tile_path = (manifest.parent / entry['tile']).resolve()
        with Image.open(image_path) as original:
            im = ImageOps.exif_transpose(original).convert('RGB')
        with Image.open(tile_path) as original:
            tile = ImageOps.exif_transpose(original).convert('RGB')
        if im.height < im.width:
            raise ValueError(f'Expected portrait long image: {image_path}')
        if tile.width != tile.height:
            raise ValueError(f'Cover tile is not square: {tile_path}')
        if (im.height-im.width) % 2:
            raise ValueError(f'Half-pixel center: {image_path}')
        tile = tile.resize((im.width, im.width), Image.Resampling.LANCZOS)
        y = (im.height-im.width)//2
        actual = im.crop((0, y, im.width, y+im.width))
        mae = sum(ImageStat.Stat(ImageChops.difference(actual, tile)).mean)/3
        results.append(dict(image=str(image_path), core_y=y, mae=round(mae, 6),
                            passed=mae <= max_mae))
        mosaic.paste(actual.resize((preview_cell, preview_cell), Image.Resampling.LANCZOS),
                     ((i % 3)*preview_cell, (i//3)*preview_cell))
    if preview:
        dest = Path(preview).resolve()
        dest.parent.mkdir(parents=True, exist_ok=True)
        mosaic.save(dest, quality=97)
    return dict(passed=all(x['passed'] for x in results), max_mae=max_mae, results=results)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    p = sub.add_parser('plan', help='Calculate exact cover and photo-band positions.')
    p.add_argument('--width', type=int, required=True)
    p.add_argument('--heights', type=int, nargs='+', required=True)
    p.add_argument('--closing-count', type=int, default=0)
    p.add_argument('--header', type=int, default=130)
    p.add_argument('--footer', type=int, default=36)
    p.add_argument('--gap', type=int, default=14)
    p.add_argument('--min-cover-ratio', type=float, default=1.75)
    p.add_argument('--guard-ratio', type=float, default=0.25)
    p = sub.add_parser('verify', help='Compare actual center crops with approved cover tiles.')
    p.add_argument('--manifest', required=True)
    p.add_argument('--preview')
    p.add_argument('--max-mae', type=float, default=2.5)
    p.add_argument('--preview-cell', type=int, default=600)
    args = vars(parser.parse_args())
    command = args.pop('command')
    try:
        result = plan(**args) if command == 'plan' else verify(**args)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if command == 'verify' and not result['passed']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
