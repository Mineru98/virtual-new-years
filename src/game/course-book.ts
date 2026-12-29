interface Source {
  name: string;
  url: string;
  status: 'confirmed' | 'prev' | 'unconfirmed';
}

/** 실제로 가 볼 만한 데이트 코스 */
export interface Course {
  no: number;
  title: string;
  group: string;
  region: string;
  when: string;
  cost: string;
  tags: string[];
  steps: string[];
  /** steps와 같은 순서로, 이 월드에서 하는 일의 이름. 오가는 길처럼 할 일이 없는 순서는 비어 있다. */
  stops: string[][];
  note: string;
  kinds: string[];
  sources: Source[];
}

export interface Book {
  checked: string;
  courses: Course[];
}

let loading: Promise<Book> | null = null;

/** 데이트 코스 자료는 수첩을 처음 펼칠 때 내려받는다. */
export const loadBook = (): Promise<Book> => {
  loading ??= fetch(`${import.meta.env.BASE_URL}data/courses.json`).then((response) => {
    if (!response.ok) throw new Error(String(response.status));
    return response.json() as Promise<Book>;
  });
  loading.catch(() => (loading = null));
  return loading;
};

/** 코스를 월드에서 따라갈 때 차례로 하는 일. 잇달아 나오는 같은 일은 한 번만 한다. */
export const stopsOf = ({ stops }: Pick<Course, 'stops'>): string[] => stops.flat().filter((id, i, all) => id !== all[i - 1]);

/** 지금 따라가고 있는 코스. did는 stopsOf에서 마친 일의 순서이다. */
export type CourseRun = { no: number; did: number[] };

/** 그 일을 마쳤을 때의 다음 상태. 코스에 없는 일이면 null이다. */
export function advance(run: CourseRun, stops: readonly string[], id: string): CourseRun | null {
  const at = stops.findIndex((stop, i) => stop === id && !run.did.includes(i));
  return at < 0 ? null : { no: run.no, did: [...run.did, at].sort((a, b) => a - b) };
}

/** 다음에 할 일의 순서. 모두 마쳤으면 -1이다. */
export const nextStop = (run: CourseRun, stops: readonly string[]): number => stops.findIndex((_, i) => !run.did.includes(i));

export const courseStamp = (no: number): string => `course:${no}`;
