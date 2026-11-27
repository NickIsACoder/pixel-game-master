"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.createGenreSession = createGenreSession;
const football_1 = require("./football");
const pixel_puzzle_1 = require("./pixel-puzzle");
const shop_1 = require("./shop");
const rpg_1 = require("./rpg");
const farm_1 = require("./farm");
const city_1 = require("./city");
const journal_1 = require("./journal");
const genre_utils_1 = require("./genre-utils");
const str = (x) => { if (typeof x !== 'string')
    throw Error('expected string'); return (0, genre_utils_1.id)(x); };
const num = (x) => { if (typeof x !== 'number')
    throw Error('expected number'); return (0, genre_utils_1.integer)(x, 0, Number.MAX_SAFE_INTEGER); };
const arr = (x) => { if (!Array.isArray(x))
    throw Error('expected array'); return x.map(str); };
const use = (n, f) => (a) => { if (a.length !== n)
    throw Error('invalid arity'); return f(a); };
const zero = (f) => use(0, f);
const lookup = (a, k) => { const v = a.find(x => x.id === str(k)); if (!v)
    throw Error('unknown catalog id'); return (0, genre_utils_1.clone)(v); };
// Revision plus deterministic content fingerprint prevents accidental config mismatch, not tamper protection.
function fingerprint(p) { let h = 2166136261; const s = JSON.stringify(p); for (let i = 0; i < s.length; i++)
    h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(16); }
function createGenreSession(input) {
    const p = (0, genre_utils_1.clone)(input);
    if (typeof p.revision !== 'string' || !p.revision || p.revision.length > 70)
        throw Error('invalid revision');
    return new journal_1.Journal(`${p.kind}:${p.revision}:${fingerprint(p)}`, () => {
        switch (p.kind) {
            case 'football': {
                const m = new football_1.FootballClub(p.club, p.players, p.cash, p.rivals, p.seed);
                return (0, journal_1.adapter)(() => m.snapshot(), { select: use(4, a => m.select(arr(a[0]), { DF: num(a[1]), MF: num(a[2]), FW: num(a[3]) })), train: use(1, a => m.train(str(a[0]))), rest: zero(() => m.rest()), sign: use(1, a => m.sign(lookup(p.market, a[0]))), sell: use(1, a => m.sell(str(a[0]))), youth: use(1, a => m.youth(str(a[0]))), play: zero(() => m.playNext()) });
            }
            case 'puzzle': {
                const m = new pixel_puzzle_1.PixelPuzzle(p.board);
                return (0, journal_1.adapter)(() => m.snapshot(), { tap: use(2, a => m.tap({ x: num(a[0]), y: num(a[1]) })), undo: zero(() => m.undo()) });
            }
            case 'shop': {
                const m = new shop_1.Shop(p.cash, p.products, p.seed);
                return (0, journal_1.adapter)(() => m.snapshot(), { restock: use(2, a => { const k = str(a[0]); if (!Object.prototype.hasOwnProperty.call(p.prices, k))
                        throw Error('unknown price'); return m.restock(k, num(a[1]), p.prices[k]); }), research: use(1, a => m.research(str(a[0]))), hire: zero(() => m.hire()), expand: zero(() => m.expand()), franchise: zero(() => m.franchise()), open: zero(() => m.openDay()), serve: use(1, a => m.serve(num(a[0]))), close: zero(() => m.closeDay()) });
            }
            case 'rpg': {
                const m = new rpg_1.RPG(p.seed);
                return (0, journal_1.adapter)(() => m.snapshot(), { equip: use(1, a => m.equip(lookup(p.weapons, a[0]))), encounter: use(1, a => m.encounter(lookup(p.enemies, a[0]))), turn: use(1, a => { const k = str(a[0]); if (k !== 'attack' && k !== 'skill' && k !== 'guard' && k !== 'potion')
                        throw Error('invalid move'); return m.turn(k); }), recover: zero(() => m.recover()) });
            }
            case 'farm': {
                const m = new farm_1.Farm(p.size, p.cash, p.crops, p.seed);
                return (0, journal_1.adapter)(() => m.snapshot(), { plant: use(2, a => m.plant(num(a[0]), str(a[1]))), water: use(1, a => m.water(num(a[0]))), harvest: use(1, a => m.harvest(num(a[0]))), sell: use(2, a => m.sell(str(a[0]), num(a[1]))), buyChicken: zero(() => m.buyChicken()), buyFeed: use(1, a => m.buyFeed(num(a[0]))), sellEggs: use(1, a => m.sellEggs(num(a[0]))), nextDay: zero(() => m.nextDay()) });
            }
            case 'city': {
                const m = new city_1.City(p.width, p.height, p.cash);
                return (0, journal_1.adapter)(() => m.snapshot(), { place: use(3, a => m.place(str(a[0]), num(a[1]), num(a[2]))), demolish: use(1, a => m.demolish(num(a[0]))), nextDay: zero(() => m.nextDay()) });
            }
            default: throw Error('unknown genre');
        }
    });
}
