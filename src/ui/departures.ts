import type { AreaId } from '../areas/catalog';
import type { LandInfo, Vehicle } from '../areas/lands';
import { h } from './dom';
import { sheet } from './sheets';

export interface Departure {
  id: AreaId | 'island';
  name: string;
  info: Pick<LandInfo, 'hours' | 'note'>;
  /** 그곳에서 해 본 것과 할 수 있는 것의 수 */
  done: number;
  all: number;
}

/** 공항과 항구의 출발 안내판. 갈 곳을 고른다. */
export function departures(by: Vehicle, list: Departure[], onPick: (id: Departure['id']) => void, onClose: () => void): HTMLElement {
  const row = ({ id, name, info, done, all }: Departure) =>
    h(
      'li',
      {},
      h(
        'button',
        { type: 'button', onclick: () => onPick(id) },
        h('b', {}, name),
        h('span', { class: 'when' }, info.hours),
        h('span', { class: 'what' }, info.note),
        all > 0 ? h('span', { class: 'count' }, done > 0 ? `${all}가지 가운데 ${done}가지를 해 봤어요` : `함께 할 것 ${all}가지`) : false,
      ),
    );
  return sheet({ title: by === 'plane' ? '어디로 날아갈까요?' : '어디로 떠날까요?', wide: true, onClose, body: h('ul', { class: 'departures' }, ...list.map(row)) });
}
