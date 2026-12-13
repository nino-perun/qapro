"""Quick checker of the books in library/ (interim, Phase 0 slice 0.2).

Checks the rules that the wave 1 books needed: the case parts, known test
objects (FMT-061: at least one that is not cross-cutting), priorities, Uses,
placeholders with a source, step numbering and step rows of three cells.

Usage: python3 -I tools/check_library.py [library-folder]
Exit code 0 when there are no faults. Portal slice 2 replaces this script with
the portal's own parser, so that the import and the check share one set of rules.
"""
import re,sys,pathlib
lib=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(__file__).resolve().parent.parent/'library'
tos=set(re.findall(r'^\| (TO-\d\d) \|',(lib/'test-objects.md').read_text(),re.M))
cross=set(re.findall(r'^\| (TO-\d\d) \|[^|]*\| cross-cutting',(lib/'test-objects.md').read_text(),re.M))
sps=set(re.findall(r'^## (SP-\d\d) ',(lib/'shared-procedures.md').read_text(),re.M))
accs=set(re.findall(r'^\| `([A-Z][A-Z0-9-]*)` \|',(lib/'test-data.md').read_text(),re.M))
faults=0
def f(m):
    global faults; faults+=1; print(m)
for book in sorted(lib.glob('*/TB-*.md')):
    t=book.read_text()
    t=re.sub(r'```.*?```','',t,flags=re.S)
    parts=re.split(r'^## (?=TC-)',t,flags=re.M)[1:]
    keys=[]
    for c in parts:
        c=re.split(r'^## ',c,flags=re.M)[0]
        key=c.split()[0]; keys.append(key)
        for m in ['**Verifies**','**Test objects.**','**Priority.**','**Uses.**','**Preconditions.**','**Steps.**','**Postconditions.**']:
            n=c.count(m)
            if n!=1: f(f'{book.name} {key}: {m} x{n}')
        to=re.search(r'\*\*Test objects\.\*\* (.*)',c).group(1).split(', ')
        for x in to:
            if x not in tos: f(f'{key}: unknown {x}')
        if all(x in cross for x in to): f(f'{key}: only cross-cutting')
        pr=re.search(r'\*\*Priority\.\*\* (\w+)',c).group(1)
        if pr not in ('Critical','High','Normal','Low'): f(f'{key}: priority {pr}')
        uses=re.search(r'\*\*Uses\.\*\* (.*)',c).group(1).strip()
        items=[] if uses=='None.' else [u.strip('` ') for u in uses.split(',')]
        for u in items:
            if u not in sps|accs: f(f'{key}: Uses {u} unknown')
        if len(items)!=len(set(items)): f(f'{key}: Uses twice')
        td=set()
        m=re.search(r'\*\*Test data\.\*\*(.*?)(\n\*\*|\Z)',c,re.S)
        if m: td=set(re.findall(r'^\| `([^`]+)` \|',m.group(1),re.M))
        body=re.sub(r'\*\*Source evidence\.\*\*.*','',c,flags=re.S)
        body=re.sub(r'\*\*Test data\.\*\*.*?(?=\n\*\*Steps)','',body,flags=re.S)
        for ph in set(re.findall(r'\{([A-Za-z][A-Za-z0-9_.-]*)\}',body)):
            base=ph.split('.')[0]
            if ph not in td and base not in items: f(f'{key}: placeholder {{{ph}}} has no source')
        for name in td:
            if name not in body: print(f'warn {key}: test data {name} unused')
        sm=re.search(r'\*\*Steps\.\*\*(.*?)(\n\*\*|\Z)',c,re.S).group(1)
        rows=[r for r in sm.splitlines() if re.match(r'^\| \d+ \|',r)]
        nums=[int(r.split('|')[1]) for r in rows]
        if nums!=list(range(1,len(nums)+1)): f(f'{key}: steps {nums}')
        for r in rows:
            cells=[x.strip() for x in re.split(r'(?<!\\)\|',r)[1:-1]]
            if len(cells)!=3 or not cells[2]: f(f'{key}: bad step row {cells[0]}')
    if len(keys)!=len(set(keys)): f(f'{book.name}: duplicate case key')
    print(f'{book.name}: {len(keys)} cases')
print('faults',faults); sys.exit(1 if faults else 0)
