import { dates, placeNames, type DatePlan } from '../game/dates';
import { areas, isAreaId } from '../areas/catalog';
import { courseStamp, loadBook, nextStop, stopsOf, type Book, type Course, type CourseRun } from '../game/course-book';
import { h, icon } from './dom';
import { sheet } from './sheets';

const nameOf = (place: DatePlan['place']): string => (isAreaId(place) ? areas[place].name : placeNames[place]);

const statusNote: Record<Course['sources'][number]['status'], string> = { confirmed: '', prev: ' (지난 회차 기준)', unconfirmed: ' (확인하지 못함)' };

export interface NotebookOptions {
  done: ReadonlySet<string>;
  /** 지금 따라가고 있는 코스 */
  run: CourseRun | null;
  /** 열자마자 지금 따라가는 코스를 펼친다. */
  toRun?: boolean;
  onGo: (date: DatePlan) => void;
  onStart: (course: Course) => void;
  onQuit: () => void;
  onClose: () => void;
}

const dateOf = new Map(dates.map((date) => [date.id, date]));

/** 데이트 수첩. 월드에서 해 볼 것과, 실제로 가 볼 만하고 월드에서도 차례로 따라 할 수 있는 데이트 코스를 함께 담는다. */
export function notebook({ done, run, toRun, onGo, onStart, onQuit, onClose }: NotebookOptions): HTMLElement {
  const page = h('div', { class: 'page' });
  const tab = (label: string, show: () => void) => h('button', { type: 'button', onclick: show, attrs: { role: 'tab', 'aria-selected': 'false' } }, label);
  const select = (chosen: HTMLElement) => {
    for (const button of [here, real]) button.setAttribute('aria-selected', String(button === chosen));
    page.scrollTop = 0;
  };

  const showHere = () => {
    select(here);
    const count = dates.filter(({ id }) => done.has(id)).length;
    page.replaceChildren(
      h('p', { class: 'lead' }, `${dates.length}가지 가운데 ${count}가지를 함께 했어요.`),
      h(
        'ul',
        { class: 'dates' },
        ...dates.map((date) =>
          h(
            'li',
            { class: done.has(date.id) ? 'done' : '' },
            h('span', { class: 'stamp', attrs: { 'aria-label': done.has(date.id) ? '해 봤어요' : '아직이에요' } }, done.has(date.id) && icon('check')),
            h('div', {}, h('b', {}, date.title), h('p', {}, date.how)),
            h('button', { type: 'button', class: 'go', onclick: () => onGo(date), attrs: { 'aria-label': `${date.title}, ${nameOf(date.place)}(으)로 가기` } }, nameOf(date.place)),
          ),
        ),
      ),
    );
  };

  const showCourse = (book: Book, course: Course, back: () => void) => {
    page.scrollTop = 0;
    const stops = stopsOf(course);
    const mine = run?.no === course.no ? run : null;
    const next = mine ? nextStop(mine, stops) : -1;
    const nextDate = dateOf.get(stops[next] ?? '');
    // 코스의 순서마다 월드에서 하는 일을 바로 아래에 이어 보여 준다.
    let count = 0;
    let last = '';
    const rows = course.steps.map((step, i) => {
      const chips = (course.stops[i] ?? []).flatMap((id) => {
        const date = dateOf.get(id);
        if (id !== last) count++;
        last = id;
        const at = count - 1;
        const finished = mine ? mine.did.includes(at) : false;
        return date ? [h('button', { type: 'button', class: `stop${finished ? ' done' : ''}${mine && at === next ? ' next' : ''}`, onclick: () => onGo(date), attrs: { 'aria-label': `${date.title}, ${nameOf(date.place)}(으)로 가기` } }, finished && icon('check'), date.title, h('small', {}, nameOf(date.place)))] : [];
      });
      return h('li', {}, step, chips.length > 0 && h('div', { class: 'stops' }, ...chips));
    });
    const links = course.sources.filter(({ url }, i, all) => /^https:\/\//.test(url) && all.findIndex((other) => other.url === url) === i);
    page.replaceChildren(
      h('button', { type: 'button', class: 'back', onclick: back }, icon('back'), '목록'),
      h(
        'article',
        { class: 'course' },
        h('h3', {}, course.title),
        h(
          'div',
          { class: 'follow' },
          h('p', {}, mine ? `이 코스를 하는 중이에요. ${stops.length}가지 가운데 ${mine.did.length}가지를 마쳤어요.` : done.has(courseStamp(course.no)) ? '이 월드에서 끝까지 해 본 코스예요.' : `이 월드에서 ${stops.length}가지로 따라 해 볼 수 있어요.`),
          mine && nextDate ? h('button', { type: 'button', class: 'go', onclick: () => onGo(nextDate) }, `${nextDate.title} 하러 가기`) : h('button', { type: 'button', class: 'go', onclick: () => onStart(course) }, '이 코스 시작하기'),
          mine && h('button', { type: 'button', class: 'quit', onclick: onQuit }, '그만하기'),
        ),
        h('dl', {}, h('dt', {}, '어디'), h('dd', {}, course.region), h('dt', {}, '언제'), h('dd', {}, course.when), h('dt', {}, '둘이서'), h('dd', {}, course.cost)),
        h('ol', {}, ...rows),
        course.note && h('p', { class: 'note' }, course.note),
        links.length > 0 &&
          h(
            'details',
            {},
            h('summary', {}, `알아본 곳 ${links.length}곳 (${book.checked} 확인)`),
            h('ul', {}, ...links.map(({ name, url, status }) => h('li', {}, h('a', { href: url, target: '_blank', rel: 'noreferrer noopener' }, name), statusNote[status]))),
          ),
      ),
    );
  };

  const showReal = (group = '') => {
    select(real);
    page.replaceChildren(h('p', { class: 'lead' }, '코스를 불러오고 있어요.'));
    loadBook().then(
      (book) => {
        const groups = [...new Set(book.courses.map((course) => course.group))];
        const picker = h('select', { onchange: () => showReal(picker.value), attrs: { 'aria-label': '갈래' } }, h('option', { value: '' }, `모두 보기 (${book.courses.length})`), ...groups.map((name) => h('option', { value: name, selected: name === group }, `${name} (${book.courses.filter((course) => course.group === name).length})`)));
        const shown = book.courses.filter((course) => !group || course.group === group);
        const surprise = h('button', { type: 'button', class: 'go', onclick: () => showCourse(book, shown[Math.floor(Math.random() * shown.length)], () => showReal(group)) }, '하나 골라 주기');
        page.replaceChildren(
          h('div', { class: 'filter' }, picker, surprise),
          h('ul', { class: 'courses' }, ...shown.map((course) => h('li', {}, h('button', { type: 'button', onclick: () => showCourse(book, course, () => showReal(group)) }, h('b', {}, done.has(courseStamp(course.no)) && icon('check'), course.title), h('span', {}, `${course.region} · ${course.cost}`))))),
        );
      },
      () => page.replaceChildren(h('p', { class: 'lead' }, '코스를 불러오지 못했어요. 인터넷 연결을 확인하고 다시 열어 주세요.')),
    );
  };

  const here = tab('여기서 할 것', showHere);
  const real = tab('데이트 코스', () => showReal());
  showHere();
  if (toRun && run) {
    select(real);
    page.replaceChildren(h('p', { class: 'lead' }, '코스를 불러오고 있어요.'));
    loadBook().then((book) => {
      const course = book.courses.find(({ no }) => no === run.no);
      if (course) showCourse(book, course, () => showReal());
    }, showHere);
  }
  return sheet({ title: '데이트 수첩', wide: true, body: h('div', { class: 'notebook' }, h('div', { class: 'tabs', attrs: { role: 'tablist' } }, here, real), page), onClose });
}
