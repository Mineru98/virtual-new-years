import { Color } from 'three';
import { clamp, lerp } from './noise';

/** 해의 고도에 따른 하늘과 빛의 색 */
interface Tone {
  zenith: string;
  mid: string;
  horizon: string;
  glow: string;
  glowGain: number;
  disc: string;
  discGain: number;
  cloudLit: string;
  cloudDark: string;
  key: string;
  keyGain: number;
  sky: string;
  ground: string;
  /** 캐릭터와 소품이 받는 주변 풍경의 밝기 */
  ambient: number;
  exposure: number;
  night: number;
  lamps: number;
  fog: number;
}

const tones: [number, Tone][] = [
  [-20, { zenith: '#050a1a', mid: '#0b1530', horizon: '#1c2a49', glow: '#27385f', glowGain: 0.35, disc: '#000000', discGain: 0, cloudLit: '#28344f', cloudDark: '#0b1224', key: '#a9bfec', keyGain: 0.75, sky: '#2c3d6a', ground: '#141a2b', ambient: 0.8, exposure: 1.25, night: 1, lamps: 1, fog: 0.0012 }],
  [-11, { zenith: '#0a1633', mid: '#1a2f58', horizon: '#3e5480', glow: '#7c5a63', glowGain: 0.55, disc: '#000000', discGain: 0, cloudLit: '#4d5478', cloudDark: '#141d38', key: '#9db4e6', keyGain: 0.5, sky: '#3a5188', ground: '#1f2740', ambient: 0.85, exposure: 1.22, night: 0.75, lamps: 1, fog: 0.0013 }],
  [-6, { zenith: '#152a57', mid: '#3d5c92', horizon: '#8d8aa8', glow: '#e07a48', glowGain: 0.85, disc: '#000000', discGain: 0, cloudLit: '#c0708a', cloudDark: '#2c3760', key: '#d99aa6', keyGain: 0.42, sky: '#6277ad', ground: '#3b3b52', ambient: 0.95, exposure: 1.12, night: 0.28, lamps: 1, fog: 0.0014 }],
  [-2.5, { zenith: '#1e3c78', mid: '#6a7cb4', horizon: '#c9919a', glow: '#ff6a2a', glowGain: 1.2, disc: '#ff4a18', discGain: 1.6, cloudLit: '#ff7a5c', cloudDark: '#4a4a73', key: '#ff9a72', keyGain: 0.7, sky: '#8c97c4', ground: '#66545c', ambient: 1, exposure: 1.02, night: 0.04, lamps: 0.85, fog: 0.0014 }],
  [0.4, { zenith: '#254a8c', mid: '#7f8fc2', horizon: '#e39a7c', glow: '#ff6a1c', glowGain: 1.5, disc: '#ff5a1e', discGain: 3.6, cloudLit: '#ff8d5e', cloudDark: '#6b6488', key: '#ff8a45', keyGain: 1.9, sky: '#a3aed2', ground: '#8a6a5c', ambient: 1, exposure: 0.95, night: 0, lamps: 0.55, fog: 0.0013 }],
  [5, { zenith: '#386fb6', mid: '#98b6da', horizon: '#f0bd8e', glow: '#ff9630', glowGain: 1.25, disc: '#ffb45c', discGain: 8, cloudLit: '#ffd3a3', cloudDark: '#8f8ca8', key: '#ffb877', keyGain: 2.9, sky: '#a9c0e4', ground: '#9a8468', ambient: 1, exposure: 0.9, night: 0, lamps: 0.12, fog: 0.0011 }],
  [13, { zenith: '#3a7fce', mid: '#93bfe6', horizon: '#dfe6e6', glow: '#ffdca0', glowGain: 0.6, disc: '#fff0cf', discGain: 11, cloudLit: '#fff4e4', cloudDark: '#a9b3c8', key: '#ffe0b8', keyGain: 3.4, sky: '#a8c8f0', ground: '#94876f', ambient: 1, exposure: 0.88, night: 0, lamps: 0, fog: 0.0009 }],
  [24, { zenith: '#2f74cc', mid: '#7fb4e6', horizon: '#d8e6ee', glow: '#fff0d2', glowGain: 0.4, disc: '#fff8ea', discGain: 9, cloudLit: '#ffffff', cloudDark: '#b4c0d2', key: '#fff0da', keyGain: 3.7, sky: '#a4c8f4', ground: '#918a76', ambient: 1, exposure: 0.86, night: 0, lamps: 0, fog: 0.0007 }],
];

type Colors = 'zenith' | 'mid' | 'horizon' | 'glow' | 'disc' | 'cloudLit' | 'cloudDark' | 'key' | 'sky' | 'ground';
type Numbers = Exclude<keyof Tone, Colors>;

export type Mood = Record<Colors, Color> & Record<Numbers, number>;

const colorKeys: Colors[] = ['zenith', 'mid', 'horizon', 'glow', 'disc', 'cloudLit', 'cloudDark', 'key', 'sky', 'ground'];
const numberKeys: Numbers[] = ['glowGain', 'discGain', 'keyGain', 'ambient', 'exposure', 'night', 'lamps', 'fog'];

const parsed = tones.map(([at, tone]) => ({
  at,
  tone,
  colors: Object.fromEntries(colorKeys.map((key) => [key, new Color(tone[key])])) as Record<Colors, Color>,
}));

export function createMood(): Mood {
  return { ...Object.fromEntries(colorKeys.map((key) => [key, new Color()])), ...Object.fromEntries(numberKeys.map((key) => [key, 0])) } as Mood;
}

/** 해의 고도(도)에 맞는 색을 mood에 채운다. */
export function readMood(elevation: number, mood: Mood): Mood {
  const e = clamp(elevation, parsed[0].at, parsed[parsed.length - 1].at);
  const next = Math.max(1, parsed.findIndex(({ at }) => at >= e));
  const a = parsed[next - 1];
  const b = parsed[next];
  const t = clamp((e - a.at) / (b.at - a.at), 0, 1);
  for (const key of colorKeys) mood[key].copy(a.colors[key]).lerp(b.colors[key], t);
  for (const key of numberKeys) mood[key] = lerp(a.tone[key], b.tone[key], t);
  return mood;
}
