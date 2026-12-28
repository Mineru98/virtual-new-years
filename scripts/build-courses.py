"""조사한 데이트 코스 자료에서 수첩에 필요한 것만 골라 담는다. 사용법: python3 build-courses.py <courses.json> <출력.json>"""
import json, sys

data = json.load(open(sys.argv[1]))
kinds = {}
for element in data['elements']:
    for no in element['courses']: kinds.setdefault(no, []).append(element['kind'])
courses = [dict(no=c['no'], title=c['title'], group=c['group'], region=c['region'], when=c['when'], cost=c['cost_for_two'], tags=c['tags'], steps=c['steps'], note=c.get('note') or '',
                kinds=kinds.get(c['no'], []), sources=[dict(name=s['name'], url=s['url'], status=s['status']) for s in c['sources']]) for c in data['courses']]
json.dump(dict(checked=data['checked'], courses=courses), open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(courses), '개,', sum(1 for c in courses if not c['kinds']), '개는 갈래 없음')
