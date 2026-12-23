"""Export only reviewed ID-to-target dictionaries. Keep the bilingual source local."""
from build import *
def export(write=False):
    for sheet in ('sprites','lesson','signs','repairs'):
        ui=TR/'ui'/(sheet+'.json')
        if not ui.exists():continue
        labels=load(ui)
        layouts=load(WORK/'ui'/(sheet+'.json'))
        assert labels.keys()==layouts.keys()
        for k,values in labels.items():
            assert len(values)==len(layouts[k]['boxes'])
            assert all(re.fullmatch(r'[ -~]*',s) for s in values)
        print(sheet+'.en.json',sum(bool(s) for v in labels.values() for s in v),'labels',next(iter(labels.values())))
        if write:dump(ui.with_suffix('.en.json'),labels)
    ids=translations()
    source={r['id']:r for r in load(SRC/'rows.json') if r['id'] in ids}
    assert source.keys()==ids.keys()
    for path in TR.glob('*.json'):
        if path.name.endswith('.en.json'):continue
        en={}
        for k,s in load(path).items():
            assert re.fullmatch(r'(ee|free|btl|\d{5}):[0-9a-f]{6,}',k)
            assert isinstance(s,str) and s and not re.search(r'[\u3040-\u30ff\u3400-\u9fff\uff61-\uff9f]',s),k
            assert TOKEN.findall(source[k]['jp'])==TOKEN.findall(s),k
            en[k]=s
        target=path.with_suffix('.en.json')
        print(target.name,len(en),ascii(next(iter(en.items()))))
        if write:dump(target,en)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write',action='store_true')
    export(p.parse_args().write)
