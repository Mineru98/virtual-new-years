import { dates, placeNames, tasteOf, type DatePlan } from '../game/dates';
import { areas, isAreaId } from '../areas/catalog';
import { h, icon } from './dom';
import { sheet } from './sheets';

interface Source {
  name: string;
  url: string;
  status: 'confirmed' | 'prev' | 'unconfirmed';
}

export interface Course {
  no: number;
  title: string;
  group: string;
  region: string;
  when: string;
  cost: string;
  tags: string[];
  steps: string[];
  note: string;
  kinds: string[];
  sources: Source[];
}

interface Book {
  checked: string;
  courses: Course[];
}

const nameOf = (place: DatePlan['place']): string => (isAreaId(place) ? areas[place].name : placeNames[place]);

let loading: Promise<Book> | null = null;

/** 데이트 코스 자료는 수첩을 처음 펼칠 때 내려받는다. */
const loadBook = (): Promise<Book> => {
  loading ??= fetch(`${import.meta.env.BASE_URL}data/courses.json`).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json() as Promise<Book>;
  });
  loading.catch(() => (loading = null));
  return loading;
};

const statusNote: Record<Source['status'], string> = { confirmed: '', prev: ' (지난 회차 기준)', unconfirmed: ' (확인하지 못함)' };

export interface NotebookOptions {
  done: ReadonlySet<string>;
  onGo: (date: DatePlan) => void;
  onClose: () => void;
}

/** 데이트 수첩. 월드에서 해 볼 것과, 실제로 가 볼 만한 데이트 코스를 함께 담는다. */
export function notebook({ done, onGo, onClose }: NotebookOptions): HTMLElement {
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
    const taste = course.kinds.map((kind) => dates.find(({ id }) => id === tasteOf[kind])).filter((date, i, all): date is DatePlan => date !== undefined && all.indexOf(date) === i);
    const links = course.sources.filter(({ url }, i, all) => /^https:\/\//.test(url) && all.findIndex((other) => other.url === url) === i);
    page.replaceChildren(
      h('button', { type: 'button', class: 'back', onclick: back }, icon('back'), '목록'),
      h(
        'article',
        { class: 'course' },
        h('h3', {}, course.title),
        h('dl', {}, h('dt', {}, '어디'), h('dd', {}, course.region), h('dt', {}, '언제'), h('dd', {}, course.when), h('dt', {}, '둘이서'), h('dd', {}, course.cost)),
        h('ol', {}, ...course.steps.map((step) => h('li', {}, step))),
        course.note && h('p', { class: 'note' }, course.note),
        taste.length > 0 && h('div', { class: 'taste' }, h('p', {}, '여기서 먼저 해 보기'), ...taste.slice(0, 3).map((date) => h('button', { type: 'button', class: 'go', onclick: () => onGo(date) }, date.title))),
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
          h('ul', { class: 'courses' }, ...shown.map((course) => h('li', {}, h('button', { type: 'button', onclick: () => showCourse(book, course, () => showReal(group)) }, h('b', {}, course.title), h('span', {}, `${course.region} · ${course.cost}`))))),
        );
      },
      () => page.replaceChildren(h('p', { class: 'lead' }, '코스를 불러오지 못했어요. 인터넷 연결을 확인하고 다시 열어 주세요.')),
    );
  };

  const here = tab('여기서 할 것', showHere);
  const real = tab('실제로 갈 곳', () => showReal());
  showHere();
  return sheet({ title: '데이트 수첩', wide: true, body: h('div', { class: 'notebook' }, h('div', { class: 'tabs', attrs: { role: 'tablist' } }, here, real), page), onClose });
}
