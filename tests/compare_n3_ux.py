"""Pair unmasked N3 screenshots; compare diagnostics without claiming WCAG compliance."""
import argparse
import json
import statistics
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops


def compare(root):
    def load(name):
        records = json.loads((root/name/'metrics.json').read_text(encoding='utf-8'))
        indexed = {(r['page'], r['width']):r for r in records}
        assert len(indexed) == len(records), 'Duplicate capture'
        return indexed
    before, after = load('before'), load('after')
    assert before.keys() == after.keys() and len(after) == 98, 'Missing paired captures'
    # Require the two measured residual target families at every tested width.
    # The fixed historical baseline is preserved; these checks apply to the candidate only.
    targets = {'manager-dashboard': ('A', 'Google API 額度'),
               'manager-dashboard-chat': ('A', 'Google API 額度'),
               'manager-resources': ('INPUT', '技能符合的任務')}
    for width in (320,360,390,768,1024,1280,1440):
        for page,(tag,name) in targets.items():
            controls = [c for c in after[page,width]['controls']
                        if c['tag']==tag and name in c['name']]
            assert len(controls)==1, f'Missing or duplicate residual target: {page} {width} {name}'
            assert all(c['width']>=24 and c['height']>=24 for c in controls), (page,width,controls)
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
    def axe_counts(records):
        counts=Counter()
        unique=set()
        for (page,width),r in records.items():
            for v in r['axe']['violations']:
                counts[v['id']]+=len(v['nodes'])
                for node in v['nodes']:
                    unique.add((page,v['id'],json.dumps(node['target'],ensure_ascii=False,sort_keys=True)))
        return {'rule_counts':dict(sorted(counts.items())), 'unique_page_rule_selector':len(unique),
                'incomplete_nodes':sum(v['nodes'] for r in records.values() for v in r['axe']['incomplete']),
                'page_errors':sum(len(r['page_errors']) for r in records.values())}
    report={'before_axe':axe_counts(before),'after_axe':axe_counts(after),'pairs':len(rows),'pixel_exact':sum(r['changed_pixels']==0 for r in rows),
            'geometry_exact':sum(r['geometry_equal'] for r in rows),
            'before_overflow':sum(r['before_overflow'] for r in rows),
            'after_overflow':sum(r['after_overflow'] for r in rows),
            'before_small_targets_diagnostic':sum(r['before_small_targets'] for r in rows),
            'after_small_targets_diagnostic':sum(r['after_small_targets'] for r in rows),
            'before_navigation_median_ms':statistics.median(r['before_navigation_ms'] for r in rows),
            'after_navigation_median_ms':statistics.median(r['after_navigation_ms'] for r in rows),
            'scope':'initial page/overlay captures; axe automated WCAG tags are not full conformance, repeated observations not unique defects; navigation timing is diagnostic',
            'rows':rows}
    (out/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'}))
    if any(r['after_overflow'] and not r['before_overflow'] for r in rows):
        raise SystemExit('N3 introduced new document/main overflow')
    # Accessibility issues remain explicit; new critical/serious rule occurrences are forbidden.
    def severe(r):
        return {v['id'] for v in r['axe']['violations'] if v['impact'] in ('critical','serious')}
    new=[(page,width,sorted(severe(after[page,width])-severe(before[page,width]))) for page,width in after if severe(after[page,width])-severe(before[page,width])]
    if new:
        for page,width,rules in new:
            for v in after[page,width]['axe']['violations']:
                if v['id'] in rules:
                    print(json.dumps({'page':page,'width':width,'rule':v['id'],'examples':v['nodes'][:2]},ensure_ascii=False))
        raise SystemExit('New serious/critical axe rules: '+str(new))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    compare(parser.parse_args().root)
