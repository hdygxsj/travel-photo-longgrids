import importlib.util
import json
from pathlib import Path
import random
import tempfile
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


center = module('center', ROOT/'skills/travel-photo-longgrids/scripts/center_cover.py')
demo = module('demo', ROOT/'examples/synthetic_demo.py')


class GeometryTests(unittest.TestCase):
    def test_varied_layouts_keep_integer_center_and_closing_block(self):
        rng = random.Random(42)
        for _ in range(200):
            w = rng.randint(100, 1200)
            heights = [rng.randint(100, 900) for _ in range(rng.randint(1, 15))]
            closing = rng.randint(0, len(heights))
            p = center.plan(w, heights, closing_count=closing)
            self.assertEqual(2*p['core_y']+w, p['height'])
            self.assertGreaterEqual(p['core_y']-p['cover_y'], p['guard'])
            self.assertGreaterEqual(p['cover_y']+p['cover_height']-p['core_y']-w, p['guard'])
            if closing:
                self.assertGreaterEqual(p['band_y'][-closing], p['cover_y']+p['cover_height'])
            for i in range(1, len(heights)):
                self.assertGreaterEqual(p['band_y'][i], p['band_y'][i-1]+heights[i-1])

    def test_deletion_recalculates_center(self):
        heights = [200, 210, 230, 240, 250, 260]
        before = center.plan(320, heights, closing_count=2)
        after = center.plan(320, heights[1:], closing_count=2)
        self.assertNotEqual(before['height'], after['height'])
        self.assertNotEqual(before['core_y'], after['core_y'])
        self.assertEqual(after['core_y'], (after['height']-320)//2)

    def test_invalid_inputs(self):
        for values in [(0, [200], 0), (320, [], 0), (320, [-1], 0), (320, [200], 2)]:
            with self.assertRaises(ValueError):
                center.plan(*values)


class ExportTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.manifest = demo.build(self.root, width=160)

    def test_actual_jpeg_crops_and_preview(self):
        preview = self.root/'verified.jpg'
        report = center.verify(self.manifest, preview, preview_cell=120)
        self.assertTrue(report['passed'])
        with Image.open(preview) as im:
            self.assertEqual(im.size, (360, 360))
        self.assertEqual(len(report['results']), 9)

    def test_wrong_tile_rejected(self):
        entries = json.loads(self.manifest.read_text())
        entries[0]['tile'] = entries[4]['tile']
        self.manifest.write_text(json.dumps(entries))
        self.assertFalse(center.verify(self.manifest)['passed'])

    def test_half_pixel_center_rejected(self):
        entries = json.loads(self.manifest.read_text())
        image = self.root/entries[0]['image']
        with Image.open(image) as im:
            modified = Image.new('RGB', (im.width, im.height+1))
            modified.paste(im, (0, 0))
        modified.save(image, quality=97)
        with self.assertRaisesRegex(ValueError, 'Half-pixel'):
            center.verify(self.manifest)

    def test_incomplete_grid_rejected(self):
        self.manifest.write_text('[]')
        with self.assertRaisesRegex(ValueError, 'exactly nine'):
            center.verify(self.manifest)


if __name__ == '__main__':
    unittest.main()
