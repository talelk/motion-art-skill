// Turns the Power BI table into departures, seats and a requested hold.
import type { Departure } from './decision';
import type { SeatRow } from './scene';
export interface Deck { departures: Departure[]; seats: SeatRow[]; hold: number | null; dark: boolean; currency: string }
export function read(table: any): Deck | string {
  const at = (role: string) => table.columns.findIndex((c: any) => c.roles?.[role]);
  const need = ['Inbound', 'Departure', 'People', 'MinutesShort', 'Booked', 'NextFlight', 'Buffer', 'Rebooking', 'HoldPerMinute', 'DelayPerPassenger'], missing = need.filter(r => at(r) < 0);
  if (missing.length) return 'Add these fields: ' + missing.map(m => m.replace(/([a-z])([A-Z])/g, '$1 $2').toLowerCase()).join(', ') + '.';
  const n = (r: any[], role: string) => { const v = r[at(role)]; return typeof v === 'number' && Number.isFinite(v) ? Math.max(0, v) : 0; }, all = new Map<string, Departure>();
  table.rows.forEach((r: any[], row: number) => {
    const name = String(r[at('Departure')] ?? ''), people = Math.round(n(r, 'People')); if (!name || !people) return;
    if (!all.has(name)) all.set(name, { name, booked: Math.round(n(r, 'Booked')), next: Math.min(600, Math.round(n(r, 'NextFlight'))), buffer: n(r, 'Buffer'), rebook: n(r, 'Rebooking'), perMinute: n(r, 'HoldPerMinute'), perPassenger: n(r, 'DelayPerPassenger'), inbound: [] });
    all.get(name)!.inbound.push({ name: String(r[at('Inbound')]), people, short: n(r, 'MinutesShort'), row });
  });
  if (!all.size) return 'No connecting passengers for this selection. Clear a filter to see departures.';
  for (const d of all.values()) d.inbound = d.inbound.sort((a, b) => a.short - b.short).slice(0, 10);
  // Seat plan text: seat:percent sold, for example 12K:87. Business rows are 1 to 7.
  const plan = at('SeatPlan') < 0 ? '' : String(table.rows[0][at('SeatPlan')] ?? ''), seats: SeatRow[] = [];
  for (const m of plan.matchAll(/(\d{1,2})([A-HJK]):(\d{1,3})/g)) if (seats.length < 400) seats.push({ seat: m[1] + m[2], row: +m[1], letter: m[2], business: +m[1] < 10, share: Math.min(1, +m[3] / 100) });
  if (!seats.length) for (let row = 10; row <= 40; row++) for (const letter of 'ABCDEFHJK') seats.push({ seat: row + letter, row, letter, business: false, share: .8 });
  const h = at('Hold') < 0 ? null : table.rows[0][at('Hold')];
  return { departures: [...all.values()], seats, hold: typeof h === 'number' ? h : null, dark: at('Dark') >= 0 && table.rows[0][at('Dark')] === 1, currency: 'MAD' };
}
