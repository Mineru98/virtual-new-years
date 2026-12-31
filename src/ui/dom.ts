type Child = Node | string | null | undefined | false;

type Props<T> = Partial<Omit<T, 'style' | 'children'>> & {
  class?: string;
  /** aria-*, data-* 같은 속성 */
  attrs?: Record<string, string>;
};

/** 요소를 만들고 자식을 붙인다. 문자열은 항상 텍스트로만 들어간다. */
export function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Props<HTMLElementTagNameMap[K]> = {}, ...children: Child[]): HTMLElementTagNameMap[K] {
  const element = document.createElement(tag);
  const { class: className, attrs, ...rest } = props;
  if (className) element.className = className;
  for (const [name, value] of Object.entries(attrs ?? {})) element.setAttribute(name, value);
  Object.assign(element, rest);
  element.append(...children.filter((child): child is Node | string => Boolean(child)));
  return element;
}

/**
 * 다른 손가락이 화면을 끌고 있어도 눌리는 버튼으로 만든다. 브라우저의 click은 손가락을 하나만 댔을 때만 온다.
 * now가 true이면 손을 떼기를 기다리지 않고 닿자마자 움직인다.
 */
export function pressable<T extends HTMLElement>(element: T, act: () => void, now = false): T {
  let last = -Infinity;
  const run = () => {
    last = performance.now();
    act();
  };
  element.addEventListener(now ? 'pointerdown' : 'pointerup', (event) => {
    if (event.button !== 0) return;
    const box = element.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) return;
    run();
  });
  // 길게 눌렀다가 떼도 뒤따르는 click을 한 번 더 누른 것으로 세지 않는다.
  element.addEventListener('pointerup', () => (last = performance.now()));
  // 키보드와 화면 읽기 프로그램은 click만 보낸다.
  element.addEventListener('click', () => {
    if (performance.now() - last > 500) run();
  });
  return element;
}

/** 기기에서 동작 줄이기를 켰는지 확인한다. */
export const prefersReducedMotion = (): boolean => matchMedia('(prefers-reduced-motion: reduce)').matches;

const paths = {
  back: '<path d="M14.5 5.5 8 12l6.5 6.5"/>',
  next: '<path d="M9.5 5.5 16 12l-6.5 6.5"/>',
  camera: '<path d="M4 8h3.5L9 5.5h6L16.5 8H20v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
  letter: '<path d="M3.5 6.5h17v11h-17z"/><path d="m3.5 7 8.5 6.5L20.5 7"/>',
  sound: '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a8 8 0 0 1 0 11"/>',
  mute: '<path d="M4 9.5v5h3.5l4.5 4v-13l-4.5 4z"/><path d="m16 9.5 5 5m0-5-5 5"/>',
  more: '<circle cx="5.5" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="18.5" cy="12" r="1.2"/>',
  close: '<path d="m6.5 6.5 11 11m0-11-11 11"/>',
  horn: '<path d="M4 10v4h3l8 4.5v-13L7 10z"/><path d="M18 9.5a3.5 3.5 0 0 1 0 5"/>',
  route: '<circle cx="6" cy="18" r="2"/><circle cx="18" cy="6" r="2"/><path d="M8 18h7a3 3 0 0 0 0-6H9a3 3 0 0 1 0-6h7"/>',
  book: '<path d="M5 4.5h11.5a2 2 0 0 1 2 2v13H7a2 2 0 0 1-2-2z"/><path d="M5 17.5a2 2 0 0 1 2-2h11.5M9 8.5h5.5"/>',
  map: '<path d="m4 6.5 5-2 6 2 5-2v13l-5 2-6-2-5 2z"/><path d="M9 4.5v13M15 6.5v13"/>',
  clock: '<circle cx="12" cy="12" r="8"/><path d="M12 7.5V12l3 2"/>',
  sun: '<circle cx="12" cy="13" r="4"/><path d="M12 5V3M5.6 7.6 4.2 6.2M18.4 7.6l1.4-1.4M3 19h18"/>',
  car: '<path d="M4 16v-3.5l2-5h12l2 5V16z"/><path d="M4 12.5h16M6.5 16v2M17.5 16v2"/><circle cx="7.5" cy="14.3" r=".6"/><circle cx="16.5" cy="14.3" r=".6"/>',
  firework: '<path d="M12 12V6M12 12l4.2-4.2M12 12h6M12 12l4.2 4.2M12 12v6M12 12l-4.2 4.2M12 12H6M12 12 7.8 7.8"/>',
  bowl: '<path d="M4 12h16a8 8 0 0 1-5 7.400H9A8 8 0 0 1 4 12z"/><path d="M9 8.500c-1-1.200 1-2.200 0-3.500M13 8.500c-1-1.200 1-2.200 0-3.500"/>',
  eye: '<path d="M3 12s3.500-6 9-6 9 6 9 6-3.500 6-9 6-9-6-9-6z"/><circle cx="12" cy="12" r="2.600"/>',
  music: '<path d="M9 17.500V6l9-2v11.500"/><circle cx="6.500" cy="17.500" r="2.500"/><circle cx="15.500" cy="15.500" r="2.500"/>',
  dice: '<path d="m6 18 3-13M11 19l2-13M16 18.500 18 6"/>',
  marshmallow: '<path d="M4 20 13 11"/><rect x="12" y="4" width="8" height="8" rx="2.500"/>',
  up: '<path d="M12 19V6M6.5 11 12 5.5 17.5 11"/>',
  down: '<path d="M12 5v13M6.5 13l5.5 5.5 5.5-5.5"/>',
  hand: '<path d="M8 12.5V6.8a1.4 1.4 0 0 1 2.8 0V11m0-5.4a1.4 1.4 0 0 1 2.8 0V11m0-4.200a1.400 1.400 0 0 1 2.800 0V14a6 6 0 0 1-6 6h-.6a6 6 0 0 1-4.800-2.400L4.200 14.200a1.400 1.400 0 0 1 2.100-1.800L8 14"/>',
  check: '<path d="m5.5 12.5 4.500 4.500 8.500-10"/>',
  link: '<path d="M10 14a4 4 0 0 0 5.700 0l3-3a4 4 0 0 0-5.700-5.700l-1 1M14 10a4 4 0 0 0-5.700 0l-3 3a4 4 0 0 0 5.700 5.700l1-1"/>',
  snowball: '<circle cx="12" cy="12.5" r="7.5"/><path d="M9 10h.01M13.4 9h.01M15 13h.01M10.6 15.4h.01"/>',
  flip: '<path d="M4.5 12a7.5 7.5 0 0 1 13-5.1L20 9.5M20 4.5v5h-5M19.5 12a7.5 7.5 0 0 1-13 5.1L4 14.5M4 19.5v-5h5"/>',
  jump: '<path d="m6.500 11 5.500-5.500 5.500 5.500M12 5.500V15"/><path d="M5 19.500c2-1.700 4.300-2.500 7-2.500s5 .8 7 2.500"/>',
  plus: '<path d="M12 6v12M6 12h12"/>',
  minus: '<path d="M6 12h12"/>',
  save: '<path d="M12 4v11M7.5 11l4.5 4.5 4.5-4.5M5 19.5h14"/>',
} as const;

export type IconName = keyof typeof paths;

export function icon(name: IconName): SVGSVGElement {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('aria-hidden', 'true');
  svg.classList.add('icon');
  svg.innerHTML = paths[name];
  return svg;
}
