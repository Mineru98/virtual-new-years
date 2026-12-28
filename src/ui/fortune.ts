import type { Wishes } from '../net/messages';
import { h } from './dom';
import { sheet } from './sheets';

/** 뽑은 운세를 펼친다. */
export function fortuneCard([title, text, plan]: [string, string, string], onTie: () => void, onClose: () => void): HTMLElement {
  const body = h('div', { class: 'fortune' }, h('p', { class: 'big' }, title), h('p', {}, text), h('p', { class: 'note' }, h('small', {}, '둘이 해 보기'), plan));
  return sheet({ title: '새해 운세', body, action: { label: '나무 틀에 묶기', run: onTie }, onClose });
}

export interface WishOptions {
  wishes: Wishes;
  onHang: (wish: string) => void;
  onClose: () => void;
}

const WISH_LIMIT = 24;
const COLORS = ['#c8402f', '#2f5fa8', '#c98a1e', '#3d7a55', '#8a4a86'];

/** 둘이 묶어 둔 소원지를 보고 새로 하나를 묶는다. */
export function wishRack({ wishes, onHang, onClose }: WishOptions): HTMLElement {
  const input = h('input', { type: 'text', class: 'handwriting wish', maxLength: WISH_LIMIT, enterKeyHint: 'done', placeholder: '새해 소원을 적어 보세요', attrs: { 'aria-label': '소원', autocomplete: 'off' } });
  const hang = () => {
    const wish = input.value.trim();
    if (wish) onHang(wish);
    else input.focus();
  };
  input.addEventListener('keydown', (event) => {
    if (event.key === 'Enter' && !event.isComposing) hang();
  });
  const papers = Object.values(wishes).map(([wish, color]) => h('li', { attrs: { style: `--string: ${COLORS[color % COLORS.length]}` } }, wish));
  const body = h('div', { class: 'wishes' }, papers.length > 0 ? h('ul', {}, ...papers) : h('p', { class: 'lead' }, '아직 묶어 둔 소원이 없어요. 여기에 묶은 소원은 다음에 와도 그대로 있어요.'), input);
  return sheet({ title: '소원지', body, action: { label: '소원 묶기', run: hang }, onClose });
}
