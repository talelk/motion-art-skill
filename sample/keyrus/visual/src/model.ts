// What the scene measure says. No graphics here, so tests can check it against the DAX.
export type View = 'brain' | 'flow' | 'globe' | 'signal';
export interface Item { name: string; note: string; kind: string; values: number[] }
export interface Model { pick: string; items: Item[] }

/** Text of the scene measure: `pick#name|note|kind|number|number~name|...` */
export function parse(text: string): Model {
  const cut = text.indexOf('#');
  return { pick: text.slice(0, cut), items: text.slice(cut + 1).split('~').filter(Boolean).map(r => { const [name, note, kind, ...v] = r.split('|'); return { name, note, kind, values: v.map(Number) }; }) };
}
/** Whole units per part. Rounding the running total keeps the sum of the parts equal to the rounded whole. */
export function units(values: number[]): number[] {
  let sum = 0, done = 0;
  return values.map(v => { sum += v; const n = Math.floor(sum + .5 + 1e-9) - done; done += n; return n; });
}
