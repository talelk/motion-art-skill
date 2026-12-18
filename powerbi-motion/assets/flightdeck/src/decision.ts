// The hold decision, computed from bound rows. Mirrors the DAX in the sample model; tests compare both.
export interface Inbound { name: string; people: number; short: number; row: number }
export interface Departure { name: string; booked: number; next: number; buffer: number; rebook: number; perMinute: number; perPassenger: number; inbound: Inbound[] }
export interface Outcome { hold: number; made: number; missed: number; delayed: number; rebooking: number; holding: number; cost: number }

export function outcome(d: Departure, hold: number): Outcome {
  const sum = (a: Inbound[]) => a.reduce((n, i) => n + i.people, 0);
  const missed = sum(d.inbound.filter(i => i.short > hold)), over = Math.max(0, hold - d.buffer);
  const rebooking = missed * d.rebook, holding = hold * (d.perMinute + d.booked * d.perPassenger) + over * d.next * d.perPassenger;
  return { hold, missed, made: sum(d.inbound) - missed, delayed: hold ? d.booked + (over ? d.next : 0) : 0, rebooking, holding, cost: rebooking + holding };
}
export const HOLDS = [0, 5, 10, 15, 20, 25, 30, 35, 40];
export const best = (d: Departure) => HOLDS.map(h => outcome(d, h)).reduce((a, b) => (b.cost < a.cost ? b : a));
