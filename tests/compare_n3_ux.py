"""Pair unmasked N3 screenshots; compare diagnostics without claiming WCAG compliance."""
import argparse
import json
import statistics
from pathlib import Path
from PIL import Image, ImageChops


def compare(root):
    def load(name):
        records = json.loads((root/name/'metrics.json').read_text(encoding='utf-8'))
        indexed = {(r['page'], r['width']):r for r in records}
        assert len(indexed) == len(records), 'Duplicate capture'
        return indexed
    before, after = load('before'), load('after')
    assert before.keys() == after.keys() and len(after) == 78, 'Missing paired captures'
    out = root/'diff'
    out.mkdir(exist_ok=True)
    rows = []
    for page, width in sorted(after):
        a,b = before[page,width],after[page,width]
        name=f'{page}-{width}.png'
        with Image.open(root/'before'/name) as old, Image.open(root/'after'/name) as new:
            assert old.size == new.size
            diff=ImageChops.difference(old.convert('RGB'),new.convert('RGB'))
            diff.save(out/name)
            maximum=ImageChops.lighter(ImageChops.lighter(*diff.split()[:2]),diff.split()[2])
            changed=sum(maximum.histogram()[1:])
        rows.append({'page':page,'width':width,'changed_pixels':changed,
                     'geometry_equal':a['geometry']==b['geometry'],
                     'before_small_targets':a['smallTargets'],'after_small_targets':b['smallTargets'],
                     'before_navigation_ms':a['navigation_ms'],'after_navigation_ms':b['navigation_ms'],
                     'before_overflow':a['documentWidth']>a['viewport'] or a['mainScrollWidth']>a['mainWidth'],
                     'after_overflow':b['documentWidth']>b['viewport'] or b['mainScrollWidth']>b['mainWidth']})
    report={'pairs':len(rows),'pixel_exact':sum(r['changed_pixels']==0 for r in rows),
            'geometry_exact':sum(r['geometry_equal'] for r in rows),
            'before_overflow':sum(r['before_overflow'] for r in rows),
            'after_overflow':sum(r['after_overflow'] for r in rows),
            'before_small_targets_diagnostic':sum(r['before_small_targets'] for r in rows),
            'after_small_targets_diagnostic':sum(r['after_small_targets'] for r in rows),
            'before_navigation_median_ms':statistics.median(r['before_navigation_ms'] for r in rows),
            'after_navigation_median_ms':statistics.median(r['after_navigation_ms'] for r in rows),
            'scope':'initial page/overlay captures only; size diagnostic does not account for WCAG exceptions; navigation timings not a performance benchmark',
            'rows':rows}
    (out/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
    if any(r['after_overflow'] and not r['before_overflow'] for r in rows):
        raise SystemExit('N3 introduced new document/main overflow')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    compare(parser.parse_args().root)
