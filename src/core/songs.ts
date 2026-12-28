/** [음 이름, 길이(박)]. 쉼표는 음 이름 대신 '-'를 쓴다. */
export type Note = [string, number];

export interface Song {
  /** 한 박의 길이(초) */
  beat: number;
  melody: Note[];
  /** 마디마다 울리는 화음의 낮은 음 */
  bars: { length: number; chords: string[][] };
  /** 첫 마디가 시작되기 전에 먼저 나오는 박 */
  pickup?: number;
}

const notes = (text: string): Note[] =>
  text
    .trim()
    .split(/\s+/)
    .map((token) => {
      const [name, length] = token.split(':');
      return [name, Number(length)];
    });

const chords = (text: string): string[][] => text.trim().split(/\s*\|\s*/).map((bar) => bar.split(' '));

const C = 'C3 G3 E4';
const F = 'F3 C4 A3';
const G = 'G3 D4 B3';
const Am = 'A3 E4 C4';
const Dm = 'D3 A3 F4';
const Em = 'E3 B3 G4';

/** 올드 랭 사인 (스코틀랜드 민요) */
export const auldLangSyne: Song = {
  beat: 0.5,
  pickup: 1,
  melody: notes(`
    G4:1 C5:1.5 C5:.5 C5:1 E5:1 D5:1.5 C5:.5 D5:1 E5:1 C5:1.5 C5:.5 E5:1 G5:1 A5:3
    A5:1 G5:1.5 E5:.5 E5:1 C5:1 D5:1.5 C5:.5 D5:1 E5:1 C5:1.5 A4:.5 A4:1 G4:1 C5:3
    A5:1 G5:1.5 E5:.5 E5:1 C5:1 D5:1.5 C5:.5 D5:1 A5:1 G5:1.5 E5:.5 E5:1 G5:1 A5:3
    A5:1 G5:1.5 E5:.5 E5:1 C5:1 D5:1.5 C5:.5 D5:1 E5:1 C5:1.5 A4:.5 A4:1 G4:1 C5:4`),
  bars: { length: 4, chords: chords(`${C} | ${G} | ${C} | ${F} | ${C} | ${G} | ${F} | ${C} | ${C} | ${G} | ${C} | ${F} | ${C} | ${G} | ${F} | ${C}`) },
};

/** 해안 도로를 달릴 때 어울리는 새 곡 */
export const seasideRoad: Song = {
  beat: 0.36,
  melody: notes(`
    E5:1 G5:1 A5:1 G5:2 E5:1 D5:1 E5:1 G5:1 E5:3
    C5:1 D5:1 E5:1 D5:2 A4:1 C5:1 D5:1 E5:1 D5:3
    E5:1 G5:1 A5:1 C6:2 A5:1 G5:1 E5:1 G5:1 A5:3
    G5:1 E5:1 D5:1 E5:2 C5:1 D5:1 E5:1 D5:1 C5:3
    A5:1 A5:1 G5:1 A5:2 C6:1 A5:1 G5:1 E5:1 G5:3
    E5:1 E5:1 D5:1 E5:2 G5:1 D5:1 E5:1 D5:1 C5:3`),
  bars: { length: 3, chords: chords(`${C} | ${C} | ${G} | ${Am} | ${F} | ${F} | ${Am} | ${G} | ${C} | ${F} | ${C} | ${F} | ${C} | ${Am} | ${G} | ${C} | ${F} | ${F} | ${C} | ${C} | ${Am} | ${C} | ${G} | ${C}`) },
};

/** 별이 보이는 밤과 새벽에 어울리는 새 곡 */
export const firstLight: Song = {
  beat: 0.58,
  melody: notes(`
    A4:2 C5:1 D5:1 E5:4 G5:2 E5:1 D5:1 C5:4
    D5:2 E5:1 G5:1 A5:3 G5:1 E5:2 D5:2 E5:4
    A5:2 G5:1 E5:1 G5:4 E5:2 D5:1 C5:1 D5:4
    C5:2 D5:1 E5:1 G5:3 E5:1 D5:2 C5:2 A4:4`),
  bars: { length: 4, chords: chords(`${Am} | ${C} | ${F} | ${C} | ${Dm} | ${F} | ${Em} | ${Am} | ${F} | ${C} | ${Dm} | ${G} | ${F} | ${C} | ${G} | ${Am}`) },
};

/** 정자에서 춤출 때 흐르는 새 왈츠 */
export const gazeboWaltz: Song = {
  beat: 0.33,
  melody: notes(`
    G4:1 C5:1 E5:1 G5:2 E5:1 F5:1 E5:1 D5:1 G5:3
    G4:1 B4:1 D5:1 F5:2 D5:1 E5:1 D5:1 C5:1 E5:3
    G4:1 C5:1 E5:1 A5:2 G5:1 F5:1 E5:1 F5:1 A5:3
    G5:1 E5:1 C5:1 D5:2 B4:1 C5:3 C5:3
    A5:2 A5:1 C6:2 A5:1 G5:2 E5:1 G5:3
    F5:2 F5:1 A5:2 F5:1 E5:2 C5:1 E5:3
    A5:2 A5:1 C6:2 A5:1 G5:2 E5:1 C5:3
    D5:1 E5:1 F5:1 G5:1 B4:1 D5:1 C5:3 C5:3`),
  bars: {
    length: 3,
    chords: chords(`${C} | ${C} | ${G} | ${G} | ${G} | ${G} | ${C} | ${C} | ${C} | ${F} | ${F} | ${F} | ${C} | ${G} | ${C} | ${C} | ${F} | ${F} | ${C} | ${C} | ${Dm} | ${F} | ${C} | ${C} | ${F} | ${F} | ${C} | ${Am} | ${Dm} | ${G} | ${C} | ${C}`),
  },
};

const SEMITONES: Record<string, number> = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };

export function frequency(name: string): number {
  const octave = Number(name.at(-1));
  return 440 * 2 ** ((SEMITONES[name[0]] - 9) / 12 + octave - 4);
}
