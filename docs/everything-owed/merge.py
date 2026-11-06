import json, collections
frags = {}
for name in ['videos','models','landings']:
    frags[name] = json.load(open(f'fragments/{name}.json'))
    print(name, len(frags[name]))

# Normalize owner_job: collapse UNOWNED variants to UNOWNED for counting, keep raw
def norm_owner(o):
    if o is None: return 'UNOWNED'
    if o.startswith('UNOWNED'): return 'UNOWNED'
    return o

all_items = []
seen = {}
dups = []
for name, items in frags.items():
    for it in items:
        key = (it.get('category'), it.get('id') or it.get('reel_id') or it.get('title'))
        if key in seen:
            dups.append((key, name, it.get('title')))
            continue
        seen[key] = True
        it['_slice'] = name
        it['owner_job_norm'] = norm_owner(it.get('owner_job'))
        all_items.append(it)
print('merged:', len(all_items), 'dupes skipped:', len(dups))
for d in dups[:20]: print('  DUP:', d)

# cross-fragment reel overlap check (video item vs decision mentioning same reel)
from collections import Counter
print('by category:', Counter([i.get('category') for i in all_items]))
print('needs_jay:', Counter([i.get('needs_jay') for i in all_items]))
print('owner norm:', Counter([i['owner_job_norm'] for i in all_items]).most_common(12))
json.dump(all_items, open('MASTER-OWED.json','w'), indent=1)
print('wrote MASTER-OWED.json')
