"""Homeroom review menus. Reuse visible labels in local string comparisons."""
import re

MENUS = {12032: 'GH_HAKU.AQA', 12069: 'GH_OOSA.AQA', 12081: 'GH_SORA.AQA'}
CALL = re.compile(rb'\bselect3?\s*\([^;]*?\)\s*;')
COMPARE = re.compile(rb'\$select_str\s*==\s*"([^"]*)"')
QUOTE = re.compile(rb'"([^"]*)"')


def menus(i, data):
    # Mask comments in place so the original byte positions remain valid.
    code = re.sub(rb'(?m)#[^\r\n]*', lambda m: b' ' * len(m[0]), data)
    calls = list(CALL.finditer(code))
    assert len(calls) == (5 if i == 12081 else 2)
    for m in calls:
        items = [(m.start()+q.start(1), q[1]) for q in QUOTE.finditer(m[0])]
        assert items[0][1] == b'' and all(v for _, v in items[1:])
        yield items[1:]


def compile_choices(i, data, targets, result):
    table = {}
    count = 0
    for call in menus(i, data):
        labels = []
        for pos, old in call:
            key = f'{i}:{pos:06x}'
            label = targets[key].encode('ascii')
            assert label.strip() == label and label and not re.search(rb'[\x00-\x1f"#\\]', label)
            assert table.setdefault(old, label) == label, key
            labels.append(label)
            count += 1
        assert len(set(labels[1:])) == len(labels)-1
    assert count == len(targets) and len(set(table.values())) == len(table)

    def comparison(m):
        if not m[1]:
            return m[0]
        return m[0][:m.start(1)-m.start()] + table[m[1]] + b'"'
    updated, n = COMPARE.subn(comparison, result)
    assert n == (36 if i == 12081 else 14)
    # Shorten decorative comment lines only. Preserve all line numbers.
    updated = re.sub(rb'(?m)^#-{40,}(?=\r?$)', b'#---', updated)
    assert len(updated) <= len(data)
    return updated
