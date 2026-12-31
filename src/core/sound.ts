import { auldLangSyne, firstLight, frequency, gazeboWaltz, seasideRoad, type Song } from './songs';

type Surface = 'snow' | 'sand' | 'stone';

const LOOKAHEAD = 0.6;
const PAUSE_BETWEEN_SONGS = 9;
/** 모든 소리가 겹쳐도 최댓값이 1을 넘지 않는 음량 */
const VOLUME = 1.3;

export interface EngineState {
  /** 빠르기(m/s) */
  speed: number;
  /** 회전수. 1이 한계이다. */
  rpm: number;
  /** 가속 페달을 밟은 정도 */
  load: number;
}

/** 모든 소리를 WebAudio로 합성한다. 음원 파일을 내려받지 않는다. */
export class Sound {
  private context: AudioContext | null = null;
  private master!: GainNode;
  private music!: GainNode;
  private room!: GainNode;
  private noise!: AudioBuffer;
  private fireGain!: GainNode;
  private timer = 0;
  private isMuted = false;
  private wanted: Song | null = null;
  private changed = false;
  private skateGain!: GainNode;
  private jet!: { gain: GainNode; filter: BiquadFilterNode };
  private waves!: { gain: GainNode; filter: BiquadFilterNode };
  private engine!: ReturnType<Sound['startEngine']>;

  /** 모바일 브라우저는 사용자가 화면을 누른 뒤에만 소리를 허용한다. */
  unlock(): void {
    if (this.context) {
      void this.context.resume();
      return;
    }
    const context = new AudioContext({ latencyHint: 'interactive' });
    this.context = context;
    this.master = this.gain(this.isMuted ? 0 : VOLUME, context.destination);

    const reverb = context.createConvolver();
    reverb.buffer = this.impulse(2.6);
    reverb.connect(this.gain(0.5, this.master));
    this.room = this.gain(1, reverb);
    this.music = this.gain(0.6, this.master);
    this.music.connect(this.gain(0.7, this.room));

    this.noise = this.whiteNoise(2);
    this.startWind();
    this.fireGain = this.startFire();
    this.skateGain = this.startSkate();
    this.jet = this.loop('lowpass', 420, 0);
    this.waves = this.startWaves();
    this.engine = this.startEngine();
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) void context.suspend();
      else void context.resume();
    });
    this.playSongs();
  }

  get muted(): boolean {
    return this.isMuted;
  }

  set muted(value: boolean) {
    this.isMuted = value;
    if (this.context) this.master.gain.setTargetAtTime(value ? 0 : VOLUME, this.context.currentTime, 0.08);
  }

  footstep(surface: Surface, strength: number): void {
    const { context } = this;
    if (!context) return;
    const now = context.currentTime;
    if (surface === 'stone') {
      this.burst(now, 0.045, 620 + Math.random() * 160, 1.6, 0.16 * strength);
      return;
    }
    // 눈이나 모래가 눌리는 소리: 짧은 잡음 두 번
    const [low, level] = surface === 'snow' ? [1500, 0.1] : [820, 0.085];
    for (const [delay, part] of [[0, 1], [0.055, 0.6]] as const) this.burst(now + delay, 0.08, low + Math.random() * 700, 0.9, level * strength * part);
  }

  /** 바다에 가까울수록 파도 소리가 커진다. */
  setWaves(closeness: number): void {
    if (this.context) this.waves.gain.gain.setTargetAtTime(closeness * 0.2, this.context.currentTime, 0.5);
  }

  /** 자동차 엔진과 바퀴, 바람 소리. null이면 끈다. near는 가까운 정도이다. */
  setEngine(state: EngineState | null, near = 1): void {
    const { context } = this;
    if (!context) return;
    const { low, high, sub, gain, filter, road, wind } = this.engine;
    const now = context.currentTime;
    const { speed, rpm, load } = state ?? { speed: 0, rpm: 0, load: 0 };
    // 소리의 높이는 회전수를 그대로 따라간다. 기어를 올리면 뚝 떨어졌다가 다시 올라간다.
    const pitch = 34 + rpm * 104;
    low.frequency.setTargetAtTime(pitch, now, 0.025);
    high.frequency.setTargetAtTime(pitch * 2.01, now, 0.025);
    sub.frequency.setTargetAtTime(pitch * 0.5, now, 0.025);
    filter.frequency.setTargetAtTime(230 + rpm * 420 + load * 430, now, 0.05);
    gain.gain.setTargetAtTime(state ? (0.035 + rpm * 0.05 + load * 0.05) * near : 0, now, 0.045);
    road.gain.setTargetAtTime(state ? Math.min(0.13, speed * 0.0062) * near : 0, now, 0.15);
    wind.gain.gain.setTargetAtTime(state ? Math.min(0.2, (speed / 33) ** 2 * 0.2) * near : 0, now, 0.2);
    wind.filter.frequency.setTargetAtTime(500 + speed * 34, now, 0.2);
  }

  /** 기어를 바꾸는 소리. 올릴 때는 바람 빠지는 소리가, 내릴 때는 엔진이 확 도는 소리가 뒤따른다. */
  shift(up: boolean, near = 1): void {
    if (!this.context) return;
    const now = this.context.currentTime;
    this.burst(now, 0.035, 1500, 3, 0.3 * near);
    this.burst(now + 0.03, 0.06, 260, 1.4, 0.5 * near);
    if (up) this.burst(now + 0.07, 0.17, 3400, 0.9, 0.085 * near);
    else this.burst(now + 0.08, 0.12, 700, 1.6, 0.16 * near);
    this.burst(now + 0.24, 0.07, 170, 1.1, 0.5 * near);
  }

  /** 한계 회전수에서 털털거리는 소리 */
  limiter(near = 1): void {
    if (this.context) this.burst(this.context.currentTime, 0.045, 420, 1.8, 0.4 * near);
  }

  /** 가볍고 말랑한 것에 부딪히는 소리 */
  knock(level: number): void {
    if (this.context) this.burst(this.context.currentTime, 0.08, 480, 2.2, 0.55 * level);
  }

  /** 뛰어오를 때의 소리 */
  leap(): void {
    if (this.context) this.burst(this.context.currentTime, 0.16, 760, 0.8, 0.11);
  }

  horn(): void {
    for (const [pitch, level] of [[392, 0.16], [494, 0.14]] as const) this.tone(pitch, level, 0.34, 'square', 900);
  }

  door(): void {
    if (!this.context) return;
    this.burst(this.context.currentTime, 0.07, 240, 1.2, 0.5);
    this.burst(this.context.currentTime + 0.05, 0.05, 900, 2, 0.16);
  }

  thud(strength: number): void {
    if (this.context) this.burst(this.context.currentTime, 0.18, 150, 0.8, 0.7 * strength);
  }

  setSkating(speed: number): void {
    if (this.context) this.skateGain.gain.setTargetAtTime(Math.min(0.09, speed * 0.02), this.context.currentTime, 0.12);
  }

  /** 비행기나 배의 낮고 넓은 소리. 0에서 1 사이이다. */
  setJet(level: number): void {
    if (!this.context) return;
    this.jet.gain.gain.setTargetAtTime(level * 0.26, this.context.currentTime, 0.4);
    this.jet.filter.frequency.setTargetAtTime(260 + level * 520, this.context.currentTime, 0.4);
  }

  setFire(closeness: number): void {
    if (this.context) this.fireGain.gain.setTargetAtTime(closeness * 0.5, this.context.currentTime, 0.3);
  }

  ornament(): void {
    [1568, 2093, 2637].forEach((pitch, i) => this.chime(pitch * (0.99 + Math.random() * 0.02), 0.07, 1.3, i * 0.05));
  }

  sparkle(): void {
    [1047, 1319, 1568, 2093, 2637, 3136].forEach((pitch, i) => this.chime(pitch, 0.07, 1.8, i * 0.08));
  }

  click(): void {
    if (this.context) this.burst(this.context.currentTime, 0.05, 420, 2.5, 0.5);
  }

  /** 물이나 차를 따르는 소리 */
  pour(): void {
    if (!this.context) return;
    for (let i = 0; i < 9; i++) this.burst(this.context.currentTime + i * 0.09, 0.12, 900 + i * 70 + Math.random() * 200, 2.2, 0.07);
  }

  /** 불판에서 지글거리는 소리 */
  sizzle(): void {
    if (!this.context) return;
    for (let i = 0; i < 16; i++) this.burst(this.context.currentTime + i * 0.07 + Math.random() * 0.03, 0.07, 3200 + Math.random() * 1600, 0.8, 0.05);
  }

  applause(): void {
    if (!this.context) return;
    for (let i = 0; i < 46; i++) this.burst(this.context.currentTime + Math.random() * 1.9, 0.035, 1300 + Math.random() * 900, 1.3, 0.09 * (1 - i / 80));
  }

  /** 건반이나 실로폰 한 음. pitch는 주파수(Hz)이다. */
  note(pitch: number, seconds = 1.6): void {
    this.chime(pitch, 0.2, seconds, 0);
    this.chime(pitch * 2, 0.07, seconds * 0.6, 0);
    this.chime(pitch * 3, 0.025, seconds * 0.35, 0);
  }

  whoosh(): void {
    if (this.context) this.burst(this.context.currentTime, 0.22, 950, 0.8, 0.13);
  }

  splat(near: number): void {
    if (this.context) this.burst(this.context.currentTime, 0.16, 640, 0.6, 0.5 * near);
  }

  /** 큰 범종. 낮은 소리가 오래 남고, 두 음이 어긋나며 천천히 울렁거린다. */
  bigBell(near: number): void {
    const { context } = this;
    if (!context) return;
    this.burst(context.currentTime, 0.12, 210, 0.7, 0.5 * near);
    const partials: [number, number, number][] = [
      [64, 0.5, 9],
      [64.7, 0.42, 9],
      [128.4, 0.3, 7],
      [168, 0.34, 6],
      [169.1, 0.24, 6],
      [262, 0.13, 3.4],
      [351, 0.09, 2.3],
      [478, 0.05, 1.4],
    ];
    for (const [pitch, level, decay] of partials) this.chime(pitch * 1.18, level * 0.62 * near, decay, 0);
  }

  tick(pitch: number): void {
    this.chime(660 * pitch, 0.16, 0.4, 0);
    this.chime(1320 * pitch, 0.06, 0.25, 0);
  }

  /** 불꽃이 올라가는 소리 */
  launch(near: number): void {
    const { context } = this;
    if (!context || context.state !== 'running') return;
    const start = context.currentTime;
    const envelope = this.gain(0, this.master);
    envelope.gain.setValueAtTime(0, start);
    envelope.gain.linearRampToValueAtTime(0.035 * near, start + 0.2);
    envelope.gain.linearRampToValueAtTime(0, start + 1.35);
    const tone = context.createOscillator();
    tone.type = 'sine';
    tone.frequency.setValueAtTime(700, start);
    tone.frequency.exponentialRampToValueAtTime(1500, start + 1.35);
    tone.connect(envelope);
    tone.start(start);
    tone.stop(start + 1.4);
    tone.onended = () => envelope.disconnect();
  }

  /** 불꽃이 터지는 소리와 뒤따르는 타닥거림 */
  boom(near: number): void {
    const { context } = this;
    if (!context || context.state !== 'running') return;
    const now = context.currentTime;
    this.burst(now, 0.7, 85, 0.6, 1.3 * near);
    this.burst(now, 0.25, 260, 0.6, 0.5 * near);
    for (let i = 0; i < 16; i++) this.burst(now + 0.5 + Math.random() * 1.3, 0.03, 2400 + Math.random() * 2600, 2, 0.12 * near * Math.random());
  }

  /** 열기구의 버너나 바람처럼 짧게 이어지는 소리 */
  blow(level: number): void {
    if (this.context) this.burst(this.context.currentTime, 1.1, 260, 0.5, 0.4 * level);
  }

  /** 나무 윷가락이 부딪히는 소리 */
  clack(level: number): void {
    if (!this.context) return;
    this.burst(this.context.currentTime, 0.035, 1100 + Math.random() * 500, 4, 0.7 * level);
    this.chime(720 + Math.random() * 260, 0.05 * level, 0.09, 0);
  }

  bleat(): void {
    const { context } = this;
    if (!context || context.state !== 'running') return;
    const start = context.currentTime;
    const envelope = this.gain(0, this.master);
    const filter = context.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = 900;
    filter.Q.value = 1.1;
    filter.connect(envelope);
    const tone = context.createOscillator();
    tone.type = 'sawtooth';
    tone.frequency.setValueAtTime(330 + Math.random() * 60, start);
    tone.frequency.linearRampToValueAtTime(270, start + 0.65);
    const shake = context.createOscillator();
    shake.frequency.value = 8.5;
    shake.connect(this.gainTo(34, tone.frequency));
    shake.start(start);
    shake.stop(start + 0.7);
    envelope.gain.linearRampToValueAtTime(0.11, start + 0.06);
    envelope.gain.setValueAtTime(0.11, start + 0.45);
    envelope.gain.linearRampToValueAtTime(0, start + 0.68);
    tone.connect(filter);
    tone.start(start);
    tone.stop(start + 0.7);
    tone.onended = () => envelope.disconnect();
  }

  /** 종탑의 종. 배음마다 줄어드는 속도가 다르다. */
  bell(near: number): void {
    const base = 311;
    const partials: [number, number, number][] = [
      [0.5, 0.35, 5.5],
      [1, 0.5, 4.2],
      [1.19, 0.28, 3.4],
      [1.5, 0.2, 2.6],
      [2, 0.3, 2.2],
      [2.74, 0.14, 1.4],
      [3.76, 0.08, 0.9],
    ];
    for (const [ratio, level, decay] of partials) this.chime(base * ratio, level * 0.3 * near, decay, 0);
  }

  private gain(value: number, target: AudioNode): GainNode {
    const node = (this.context as AudioContext).createGain();
    node.gain.value = value;
    node.connect(target);
    return node;
  }

  /** 짧게 이어지는 소리 */
  private tone(pitch: number, level: number, length: number, type: OscillatorType, cut: number): void {
    const { context } = this;
    if (!context || context.state !== 'running') return;
    const start = context.currentTime;
    const envelope = this.gain(0, this.master);
    const filter = context.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = cut;
    filter.connect(envelope);
    envelope.gain.setValueAtTime(0, start);
    envelope.gain.linearRampToValueAtTime(level, start + 0.02);
    envelope.gain.setValueAtTime(level, start + length - 0.05);
    envelope.gain.linearRampToValueAtTime(0, start + length);
    const source = context.createOscillator();
    source.type = type;
    source.frequency.value = pitch;
    source.connect(filter);
    source.start(start);
    source.stop(start + length);
    source.onended = () => envelope.disconnect();
  }

  private chime(pitch: number, level: number, decay: number, delay: number, output: AudioNode = this.master): void {
    const context = this.context;
    if (!context || context.state !== 'running') return;
    const start = context.currentTime + delay;
    const envelope = this.gain(0, output);
    envelope.connect(this.room);
    envelope.gain.setValueAtTime(0, start);
    envelope.gain.linearRampToValueAtTime(level, start + 0.004);
    envelope.gain.exponentialRampToValueAtTime(0.0001, start + decay);
    const tone = context.createOscillator();
    tone.frequency.value = pitch;
    tone.connect(envelope);
    tone.start(start);
    tone.stop(start + decay);
    tone.onended = () => envelope.disconnect();
  }

  private burst(start: number, length: number, pitch: number, q: number, level: number): void {
    const context = this.context as AudioContext;
    if (context.state !== 'running') return;
    const source = context.createBufferSource();
    source.buffer = this.noise;
    const filter = context.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.value = pitch;
    filter.Q.value = q;
    const envelope = this.gain(0, this.master);
    envelope.gain.setValueAtTime(0, start);
    envelope.gain.linearRampToValueAtTime(level, start + length * 0.15);
    envelope.gain.exponentialRampToValueAtTime(0.0001, start + length);
    source.connect(filter).connect(envelope);
    source.start(start, Math.random() * 1.5, length + 0.02);
    source.onended = () => envelope.disconnect();
  }

  /** 정해진 곡을 바로 연주한다. null이면 원래 음악으로 돌아간다. 곡은 songs.ts의 Song 형식으로 직접 만들어 넘겨도 된다. */
  play(song: 'waltz' | Song | null): void {
    this.wanted = song === 'waltz' ? gazeboWaltz : song;
    this.changed = true;
  }

  private playSongs(): void {
    const context = this.context as AudioContext;
    const songs = [firstLight, seasideRoad, auldLangSyne];
    let song = 0;
    let index = 0;
    let bar = 0;
    let next = context.currentTime + 1.2;
    let barAt = next + (songs[0].pickup ?? 0) * songs[0].beat;
    const begin = (at: number, coming: Song) => {
      index = 0;
      bar = 0;
      next = at;
      barAt = next + (coming.pickup ?? 0) * coming.beat;
    };
    const step = () => {
      if (this.changed) {
        this.changed = false;
        begin(context.currentTime + (this.wanted ? 0.3 : 4), this.wanted ?? songs[song % songs.length]);
      }
      const current: Song = this.wanted ?? songs[song % songs.length];
      while (next < context.currentTime + LOOKAHEAD) {
        const [name, length] = current.melody[index];
        this.musicBox(frequency(name) * 2, next, 0.5);
        next += length * current.beat;
        while (barAt < next - 1e-3 && bar < current.bars.chords.length) {
          current.bars.chords[bar].forEach((tone, i) => this.musicBox(frequency(tone) * 2, barAt + i * current.beat, 0.2));
          barAt += current.bars.length * current.beat;
          bar++;
        }
        if (++index === current.melody.length) {
          if (!this.wanted) song++;
          begin(next + (this.wanted ? 0 : PAUSE_BETWEEN_SONGS), this.wanted ?? songs[song % songs.length]);
        }
      }
    };
    step();
    window.clearInterval(this.timer);
    this.timer = window.setInterval(step, 200);
  }

  private musicBox(pitch: number, start: number, level: number): void {
    const delay = Math.max(0, start - (this.context as AudioContext).currentTime);
    this.chime(pitch, 0.3 * level, 1.9, delay, this.music);
    this.chime(pitch * 3.01, 0.07 * level, 0.7, delay, this.music);
    this.chime(pitch * 5.4, 0.025 * level, 0.25, delay, this.music);
  }

  private loop(filterType: BiquadFilterType, pitch: number, level: number): { gain: GainNode; filter: BiquadFilterNode } {
    const context = this.context as AudioContext;
    const source = context.createBufferSource();
    source.buffer = this.noise;
    source.loop = true;
    const filter = context.createBiquadFilter();
    filter.type = filterType;
    filter.frequency.value = pitch;
    const gain = this.gain(level, this.master);
    source.connect(filter).connect(gain);
    source.start();
    return { gain, filter };
  }

  private startWind(): void {
    const context = this.context as AudioContext;
    const { gain, filter } = this.loop('lowpass', 420, 0.05);
    const slow = context.createOscillator();
    slow.frequency.value = 0.07;
    const depth = context.createGain();
    depth.gain.value = 190;
    slow.connect(depth).connect(filter.frequency);
    const swell = context.createGain();
    swell.gain.value = 0.022;
    slow.connect(swell).connect(gain.gain);
    slow.start();
  }

  /** 밀려왔다가 물러가는 파도 */
  private startWaves(): { gain: GainNode; filter: BiquadFilterNode } {
    const context = this.context as AudioContext;
    const { gain, filter } = this.loop('lowpass', 700, 0);
    const swell = this.gain(1, gain);
    filter.disconnect();
    filter.connect(swell);
    for (const [speed, depth] of [[0.11, 0.42], [0.067, 0.3]]) {
      const slow = context.createOscillator();
      slow.frequency.value = speed;
      slow.connect(this.gainTo(depth, swell.gain));
      slow.connect(this.gainTo(depth * 620, filter.frequency));
      slow.start();
    }
    return { gain, filter };
  }

  private gainTo(value: number, target: AudioParam): GainNode {
    const node = (this.context as AudioContext).createGain();
    node.gain.value = value;
    node.connect(target);
    return node;
  }

  private startEngine() {
    const context = this.context as AudioContext;
    const gain = this.gain(0, this.master);
    const filter = context.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.value = 320;
    filter.connect(gain);
    const low = context.createOscillator();
    low.type = 'sawtooth';
    low.connect(filter);
    const high = context.createOscillator();
    high.type = 'triangle';
    high.connect(filter);
    const sub = context.createOscillator();
    sub.type = 'square';
    sub.connect(this.gain(0.45, filter));
    for (const source of [low, high, sub]) source.start();
    return { gain, filter, low, high, sub, road: this.loop('bandpass', 520, 0).gain, wind: this.loop('bandpass', 700, 0) };
  }

  private startSkate(): GainNode {
    return this.loop('bandpass', 3200, 0).gain;
  }

  /** 장작 타는 소리: 낮은 잡음에 불규칙한 튀는 소리를 섞는다. */
  private startFire(): GainNode {
    const context = this.context as AudioContext;
    const length = context.sampleRate * 4;
    const buffer = context.createBuffer(1, length, context.sampleRate);
    const data = buffer.getChannelData(0);
    let low = 0;
    for (let i = 0; i < length; i++) {
      low += ((Math.random() * 2 - 1) * 0.12 - low) * 0.05;
      data[i] = low * 3;
    }
    for (let k = 0; k < 46; k++) {
      const at = Math.floor(Math.random() * (length - 1200));
      const strength = Math.random() ** 2 * 0.9;
      for (let i = 0; i < 700; i++) data[at + i] += (Math.random() * 2 - 1) * strength * Math.exp(-i / 90);
    }
    const source = context.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    const gain = this.gain(0, this.master);
    source.connect(gain);
    source.start();
    return gain;
  }

  private whiteNoise(seconds: number): AudioBuffer {
    const context = this.context as AudioContext;
    const buffer = context.createBuffer(1, context.sampleRate * seconds, context.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    return buffer;
  }

  private impulse(seconds: number): AudioBuffer {
    const context = this.context as AudioContext;
    const length = Math.floor(context.sampleRate * seconds);
    const buffer = context.createBuffer(2, length, context.sampleRate);
    for (let channel = 0; channel < 2; channel++) {
      const data = buffer.getChannelData(channel);
      for (let i = 0; i < length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / length) ** 3.2;
    }
    return buffer;
  }
}
