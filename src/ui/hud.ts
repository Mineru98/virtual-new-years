import type { StickView } from '../player/input';
import type { Prompt, Tool } from '../game/activity';
import { Dash } from './dash';
import { h, icon, pressable, type IconName } from './dom';
import { Minimap } from './minimap';
import { drawSplat } from './splat';

export interface HudActions {
  onPartner: () => void;
  onBook: () => void;
  onMap: () => void;
  onPhoto: () => void;
  onLetter: () => void;
  onTime: () => void;
  onMute: (muted: boolean) => void;
  /** 이어 가고 있는 코스를 펼친다. */
  onCourse: () => void;
}

export interface PartnerView {
  name: string;
  status: string;
  connected: boolean;
}

const QUIET_AFTER_MS = 4000;
const TOAST_MS = 3800;
const ASK_MS = 11000;
/** 걷는 방법을 보여 주는 시간, 처음 걷기 시작한 뒤 다음 안내를 띄울 때까지의 시간, 그 안내를 보여 주는 시간 */
const HINT_MS = 7000;
const TIP_DELAY_MS = 2600;
const TIP_MS = 6500;
const HAS_KEYS = matchMedia('(hover: hover) and (pointer: fine)').matches;
const HOW_TO_WALK = HAS_KEYS ? '방향키나 WASD로 걷고, Shift로 달리고, 스페이스로 점프' : '화면 왼쪽 아래를 끌어서 걷기';
export const HOW_TO_DRIVE = HAS_KEYS ? '방향키로 달리기, R과 F로 기어 바꾸기, 스페이스로 점프' : '왼쪽 아래를 위로 밀면 출발해요';
/** 행동 버튼과 화면 가장자리 사이에 남기는 간격(px) */
const PROMPT_MARGIN = 14;

/** 월드를 돌아다닐 때의 화면. 평소에는 상대 이름표와 시각, 작은 버튼만 보인다. */
export class HudView {
  readonly element: HTMLElement;
  /** 다른 화면에서도 보이도록 HUD 바깥에 따로 붙인다. */
  readonly overlay: HTMLElement;
  private readonly partnerName = h('b');
  private readonly partnerStatus = h('small');
  private readonly partner: HTMLButtonElement;
  private readonly clock: HTMLButtonElement;
  private readonly prompt: HTMLElement;
  private readonly promptMain: HTMLButtonElement;
  private readonly promptOther: HTMLButtonElement;
  private readonly side: HTMLButtonElement;
  private readonly tools = h('div', { class: 'tools' });
  private readonly stick: HTMLElement;
  private readonly knob = h('i');
  private readonly hint = h('p', { class: 'hint' }, HOW_TO_WALK);
  private readonly menuToggle = h('button', { type: 'button', class: 'round', attrs: { 'aria-label': '메뉴', 'aria-expanded': 'false' } }, icon('more'));
  private readonly toast = h('p', { class: 'toast', attrs: { role: 'status', 'data-visible': 'false' } });
  private readonly title = h('p', { class: 'headline', attrs: { 'aria-hidden': 'true' } });
  /** 이어 가고 있는 데이트 코스의 다음 할 일 */
  private readonly course: HTMLButtonElement;
  readonly minimap: Minimap;
  readonly dash = new Dash();
  private act: () => void = () => {};
  private otherAct: () => void = () => {};
  private sideAct: () => void = () => {};
  private walked = false;
  private hintTimer = 0;
  private promptKey = '';
  private promptHalf = 0;
  private toolKey = '';
  private toolActs: (() => void)[] = [];
  private jump: (() => void) | null = null;
  private quietTimer = 0;
  private toastTimer = 0;
  private dismissAsk: () => void = () => {};
  /** 상대의 요청에 답하는 중이면 true */
  asking = false;

  constructor(actions: HudActions) {
    this.partner = h('button', { type: 'button', class: 'tag', onclick: actions.onPartner }, h('span', { attrs: { style: 'min-width: 0' } }, this.partnerName, this.partnerStatus));
    this.clock = h('button', { type: 'button', class: 'clock', onclick: actions.onTime, attrs: { 'aria-label': '시간 바꾸기' } });
    this.promptMain = h('button', { type: 'button', class: 'main', onclick: () => this.act() });
    this.promptOther = h('button', { type: 'button', class: 'other', onclick: () => this.otherAct() });
    this.prompt = h('div', { class: 'prompt', hidden: true }, this.promptMain, this.promptOther);
    this.side = pressable(h('button', { type: 'button', class: 'side', hidden: true }), () => this.sideAct());
    this.course = h('button', { type: 'button', class: 'next-stop', hidden: true, onclick: actions.onCourse });
    this.minimap = new Minimap(actions.onMap);
    this.stick = h('div', { class: 'stick', hidden: true, attrs: { 'aria-hidden': 'true' } }, this.knob);
    this.element = h('div', { class: 'hud' }, this.partner, this.clock, this.menu(actions), this.course, this.stick, this.hint, this.minimap.element, this.dash.dial, this.dash.shifter, this.tools, this.prompt, this.side);
    this.overlay = h('div', { class: 'overlay' }, this.title, this.toast);
    window.addEventListener('pointerdown', () => this.wake(), { passive: true });
    window.addEventListener('keydown', (event) => this.key(event));
    this.wake();
  }

  /** 컴퓨터에서는 E로 행동 버튼을, Q로 그만두기 버튼을, 스페이스로 점프 버튼을 누른다. */
  private key(event: KeyboardEvent): void {
    if (event.repeat || !this.element.isConnected || event.target instanceof HTMLInputElement || event.target instanceof HTMLTextAreaElement) return;
    if (this.dash.key(event.code)) return;
    if (event.code === 'Space') this.space(event);
    if (event.code === 'KeyE' && !this.prompt.hidden) this.act();
    if (event.code === 'KeyQ' && !this.side.hidden) this.sideAct();
  }

  /** 탭 키로 고른 버튼이 있으면 그 버튼을 누르게 두고, 아니면 뛴다. */
  private space(event: KeyboardEvent): void {
    const focused = document.activeElement;
    if (!this.jump || (focused instanceof HTMLElement && focused !== document.body && focused.matches(':focus-visible'))) return;
    event.preventDefault();
    if (focused instanceof HTMLElement) focused.blur();
    this.jump();
  }

  private menu(actions: HudActions): HTMLElement {
    const items = h('div', { class: 'items', hidden: true });
    const toggle = this.menuToggle;
    let isOpen = false;
    const setOpen = (open: boolean) => {
      isOpen = open;
      items.hidden = !open;
      toggle.setAttribute('aria-expanded', String(open));
      toggle.replaceChildren(icon(open ? 'close' : 'more'));
    };
    toggle.onclick = () => setOpen(!isOpen);
    const item = (name: IconName, text: string, run: () => void) =>
      h(
        'button',
        {
          type: 'button',
          class: 'item',
          onclick: () => {
            setOpen(false);
            run();
          },
        },
        text,
        icon(name),
      );
    let muted = false;
    const sound = item('sound', '소리 끄기', () => {
      muted = !muted;
      sound.replaceChildren(muted ? '소리 켜기' : '소리 끄기', icon(muted ? 'mute' : 'sound'));
      actions.onMute(muted);
    });
    items.append(
      item('map', '지도', actions.onMap),
      item('book', '데이트 수첩', actions.onBook),
      item('camera', '사진 찍기', actions.onPhoto),
      item('letter', '편지', actions.onLetter),
      item('clock', '시간 바꾸기', actions.onTime),
      sound,
    );
    const onkeydown = ({ key }: KeyboardEvent) => {
      if (key !== 'Escape' || !isOpen) return;
      setOpen(false);
      toggle.focus();
    };
    return h('div', { class: 'menu', onkeydown }, toggle, items);
  }

  setPartner({ name, status, connected }: PartnerView): void {
    this.partnerName.textContent = name;
    this.partnerStatus.textContent = status;
    this.partner.dataset.state = connected ? 'connected' : 'waiting';
  }

  /** 코스의 다음 할 일을 보여 준다. null이면 숨긴다. */
  setCourse(text: string | null, small = ''): void {
    this.course.hidden = text === null;
    if (text !== null) this.course.replaceChildren(h('small', {}, small), text);
  }

  setClock(text: string): void {
    if (this.clock.textContent !== text) this.clock.textContent = text;
  }

  setStick(stick: StickView): void {
    this.stick.hidden = !stick.active;
    if (!stick.active) return;
    this.stick.style.transform = `translate(${stick.x}px, ${stick.y}px)`;
    this.knob.style.transform = `translate(${stick.dx}px, ${stick.dy}px)`;
  }

  /** 들어온 직후에 걷는 방법을 알려 준다. */
  showHint(text = HOW_TO_WALK): void {
    window.clearTimeout(this.hintTimer);
    this.hint.textContent = text;
    this.hint.hidden = false;
    this.hintTimer = window.setTimeout(() => this.hideHint(), HINT_MS);
  }

  hideHint(): void {
    window.clearTimeout(this.hintTimer);
    this.hint.hidden = true;
  }

  /** 처음 걷기 시작하면 갈 만한 곳을 한 번만 알려 준다. */
  guide(): void {
    if (this.walked) return;
    this.walked = true;
    this.hideHint();
    this.hintTimer = window.setTimeout(() => {
      this.hint.textContent = '반짝이는 곳에 가 보세요. 먼 곳은 지도에서 바로 갈 수 있어요';
      this.hint.hidden = false;
      this.hintTimer = window.setTimeout(() => this.hideHint(), TIP_MS);
    }, TIP_DELAY_MS);
  }

  /** 가까이 있는 대상 옆에 행동 버튼을 띄운다. null이면 숨긴다. */
  setPrompt(prompt: Pick<Prompt, 'label' | 'act' | 'other' | 'fixed'> | null, x = 0, y = 0): void {
    const key = prompt ? `${prompt.label}|${prompt.other?.label ?? ''}` : '';
    if (key !== this.promptKey) {
      this.promptKey = key;
      this.prompt.hidden = !prompt;
      this.promptMain.textContent = prompt?.label ?? '';
      this.promptOther.textContent = prompt?.other?.label ?? '';
      this.promptOther.hidden = !prompt?.other;
      this.promptHalf = this.prompt.offsetWidth / 2;
    }
    if (!prompt) return;
    this.act = prompt.act;
    this.otherAct = prompt.other?.act ?? (() => {});
    const edge = this.promptHalf + PROMPT_MARGIN;
    const inside = Math.max(edge, Math.min(window.innerWidth - edge, x));
    // 단계를 넘기는 버튼은 늘 같은 자리에 있어야 이어서 누르기 쉽다.
    const height = prompt.fixed ? window.innerHeight - (window.innerHeight < 520 ? 118 : 152) : Math.max(150, Math.min(window.innerHeight - 170, y));
    this.prompt.style.transform = `translate(${Math.round(inside)}px, ${Math.round(height)}px) translate(-50%, -50%)`;
  }

  /** 화면 아래 가운데의 보조 버튼. 하던 일을 그만두거나, 놀거리에 밀린 손잡기를 보여 준다. */
  setSide(label: string | null, act: () => void = () => {}): void {
    this.sideAct = act;
    if (label === (this.side.hidden ? null : this.side.textContent)) return;
    this.side.hidden = label === null;
    this.side.textContent = label;
    if (label !== null) this.hideHint();
  }

  /** 오른쪽 아래의 둥근 버튼 */
  setTools(tools: Tool[]): void {
    this.toolActs = tools.map(({ act }) => act);
    this.jump = tools.find(({ icon: name }) => name === 'jump')?.act ?? null;
    const key = tools.map(({ icon, label, on }) => `${icon}${label}${on ? 1 : 0}`).join('|');
    if (key === this.toolKey) return;
    this.toolKey = key;
    this.tools.replaceChildren(
      ...tools.map(({ icon: name, label, on }, i) =>
        pressable(
          h('button', { type: 'button', class: 'tool', attrs: { 'aria-pressed': String(on ?? false) } }, h('span', { class: 'round' }, icon(name)), h('small', {}, label)),
          () => this.toolActs[i]?.(),
          name === 'jump',
        ),
      ),
    );
  }

  say(text: string): void {
    this.toast.textContent = text;
    this.toast.dataset.visible = 'true';
    window.clearTimeout(this.toastTimer);
    this.toastTimer = window.setTimeout(() => (this.toast.dataset.visible = 'false'), TOAST_MS);
  }

  /** 화면 가운데에 크게 띄우는 말. 도착한 곳의 이름이나 카운트다운에 쓴다. */
  announce(text: string, small = ''): void {
    this.title.replaceChildren(text, ...(small ? [h('small', {}, small)] : []));
    this.title.classList.remove('on');
    void this.title.offsetWidth;
    this.title.classList.add('on');
  }

  /** 상대의 요청에 답한다. 답하지 않으면 거절로 처리한다. */
  ask(text: string, yes: string, no: string, answer: (accepted: boolean) => void): void {
    this.dismissAsk();
    let timer = 0;
    this.asking = true;
    const finish = (accepted: boolean) => {
      this.asking = false;
      window.clearTimeout(timer);
      card.remove();
      this.dismissAsk = () => {};
      answer(accepted);
    };
    const card = h(
      'div',
      { class: 'ask', tabIndex: -1, attrs: { role: 'alertdialog', 'aria-label': text } },
      h('p', {}, text),
      h('button', { type: 'button', class: 'secondary', onclick: () => finish(false) }, no),
      h('button', { type: 'button', class: 'primary', onclick: () => finish(true) }, yes),
    );
    timer = window.setTimeout(() => finish(false), ASK_MS);
    this.dismissAsk = () => finish(false);
    this.overlay.append(card);
    card.focus({ preventScroll: true });
  }

  /** 창을 닫은 뒤 초점을 창을 열었던 버튼으로 돌려준다. 그 버튼이 사라졌으면 메뉴로 옮긴다. */
  restoreFocus(opener: Element | null): void {
    const visible = opener instanceof HTMLElement && this.element.contains(opener) && opener.offsetParent !== null;
    if (HAS_KEYS && !visible) return;
    (visible ? opener : this.menuToggle).focus({ preventScroll: true });
  }

  /** 다른 곳을 내려받는 동안 화면을 가린다. 돌려받은 함수를 부르면 다시 보인다. */
  async cover(text: string): Promise<() => void> {
    const veil = h('div', { class: 'veil hold', attrs: { role: 'status' } }, h('p', {}, text));
    this.overlay.append(veil);
    await new Promise((resolve) => window.setTimeout(resolve, 380));
    return () => {
      veil.classList.add('lift');
      window.setTimeout(() => veil.remove(), 620);
    };
  }

  /** 다른 곳으로 옮겨 가는 동안 화면을 잠깐 가린다. */
  curtain(change: () => void): void {
    const veil = h('div', { class: 'veil', attrs: { 'aria-hidden': 'true' } });
    this.overlay.append(veil);
    window.setTimeout(change, 420);
    window.setTimeout(() => veil.remove(), 1200);
  }

  /** 눈덩이에 맞았을 때 화면에 눈이 묻었다가 흘러내린다. */
  splat(): void {
    navigator.vibrate?.(60);
    const element = drawSplat();
    element.className = 'splat';
    element.setAttribute('aria-hidden', 'true');
    element.style.left = `${38 + Math.random() * 24}%`;
    element.style.top = `${32 + Math.random() * 18}%`;
    this.overlay.append(element);
    window.setTimeout(() => element.remove(), 2600);
  }

  private wake(): void {
    this.element.dataset.quiet = 'false';
    window.clearTimeout(this.quietTimer);
    this.quietTimer = window.setTimeout(() => (this.element.dataset.quiet = 'true'), QUIET_AFTER_MS);
  }
}
