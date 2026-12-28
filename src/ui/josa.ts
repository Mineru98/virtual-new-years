type Pair = '을/를' | '이/가' | '은/는' | '과/와' | '으로/로';

/** 앞말의 받침에 맞는 조사를 붙인다. */
export function josa(word: string, pair: Pair): string {
  const last = word.trim().replace(/[^가-힣0-9]+$/, '').slice(-1);
  const code = last.charCodeAt(0) - 0xac00;
  const digit = '013678'.includes(last) && last !== '';
  const tail = code >= 0 && code < 11172 ? code % 28 : digit ? 1 : 0;
  const [closed, open] = pair.split('/');
  // '로'는 ㄹ 받침 뒤에도 쓴다.
  return word + (tail === 0 || (pair === '으로/로' && tail === 8) ? open : closed);
}
