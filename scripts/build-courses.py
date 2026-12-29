"""조사한 데이트 코스 자료에서 수첩에 필요한 것만 골라 담는다. 사용법: python3 build-courses.py <courses.json> <출력.json>
코스의 순서마다 월드에서 하는 일(stops)은 assets-src/courses/plan.txt에서 읽는다."""
import json, os, sys

plan = {}
for line in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets-src/courses/plan.txt')):
    if line.strip() and not line.startswith('#'):
        no, stops = line.split(':', 1)
        plan[int(no)] = [[] if stop == '-' else stop.split('+') for stop in stops.split()]

data = json.load(open(sys.argv[1]))
kinds = {}
for element in data['elements']:
    for no in element['courses']: kinds.setdefault(no, []).append(element['kind'])
courses = [dict(no=c['no'], title=c['title'], group=c['group'], region=c['region'], when=c['when'], cost=c['cost_for_two'], tags=c['tags'], steps=c['steps'], stops=plan[c['no']], note=c.get('note') or '',
                kinds=kinds.get(c['no'], []), sources=[dict(name=s['name'], url=s['url'], status=s['status']) for s in c['sources']]) for c in data['courses']]
json.dump(dict(checked=data['checked'], courses=courses), open(sys.argv[2], 'w'), ensure_ascii=False, separators=(',', ':'))
print(len(courses), '개,', sum(1 for c in courses if not c['kinds']), '개는 갈래 없음')
