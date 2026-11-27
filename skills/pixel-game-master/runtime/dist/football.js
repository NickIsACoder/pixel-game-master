"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.FootballClub = void 0;
exports.fixtures = fixtures;
exports.standings = standings;
const genre_utils_1 = require("./genre-utils");
const roles = ['GK', 'DF', 'MF', 'FW'];
function player(p) { (0, genre_utils_1.id)(p.id); if (!roles.includes(p.role))
    throw Error('invalid role'); (0, genre_utils_1.integer)(p.skill, 1, 100); (0, genre_utils_1.integer)(p.fitness, 0, 100); (0, genre_utils_1.integer)(p.age, 16, 50); (0, genre_utils_1.integer)(p.wage, 0, 1000000); (0, genre_utils_1.integer)(p.value, 0, 100000000); }
function fixtures(clubs) { if (clubs.length < 2 || clubs.length > 32 || new Set(clubs).size !== clubs.length)
    throw Error('invalid clubs'); clubs.forEach(genre_utils_1.id); const a = [...clubs]; if (a.length % 2)
    a.push(''); const out = []; for (let r = 0; r < a.length - 1; r++) {
    for (let i = 0; i < a.length / 2; i++) {
        const x = a[i], y = a[a.length - 1 - i];
        if (x && y)
            out.push(r % 2 ? [y, x] : [x, y]);
    }
    a.splice(1, 0, a.pop());
} return out; }
function standings(clubs, matches) { fixtures(clubs); const rows = new Map(clubs.map(k => [k, { id: k, played: 0, won: 0, drawn: 0, lost: 0, gf: 0, ga: 0, points: 0 }])); const seen = new Set(); for (const m of matches) {
    const a = rows.get(m.home), b = rows.get(m.away);
    const key = [m.home, m.away].sort().join(':');
    if (!a || !b || a === b || seen.has(key))
        throw Error('invalid fixture');
    seen.add(key);
    (0, genre_utils_1.integer)(m.homeGoals, 0, 20);
    (0, genre_utils_1.integer)(m.awayGoals, 0, 20);
    a.played++;
    b.played++;
    a.gf += m.homeGoals;
    a.ga += m.awayGoals;
    b.gf += m.awayGoals;
    b.ga += m.homeGoals;
    if (m.homeGoals === m.awayGoals) {
        a.drawn++;
        b.drawn++;
        a.points++;
        b.points++;
    }
    else {
        const [w, l] = m.homeGoals > m.awayGoals ? [a, b] : [b, a];
        w.won++;
        l.lost++;
        w.points += 3;
    }
} return [...rows.values()].sort((a, b) => b.points - a.points || (b.gf - b.ga) - (a.gf - a.ga) || b.gf - a.gf || a.id.localeCompare(b.id)); }
class FootballClub {
    constructor(clubId, players, cash, rivals, seed = 1) {
        this.clubId = clubId;
        this.matches = [];
        this.lineup = [];
        (0, genre_utils_1.id)(clubId);
        players.forEach(player);
        if (new Set(players.map(p => p.id)).size !== players.length)
            throw Error('duplicate player');
        this.players = (0, genre_utils_1.clone)(players);
        this.cash = (0, genre_utils_1.integer)(cash, 0, Number.MAX_SAFE_INTEGER);
        this.rivals = (0, genre_utils_1.clone)(rivals);
        rivals.forEach(c => (0, genre_utils_1.integer)(c.rating, 1, 100));
        this.schedule = fixtures([clubId, ...rivals.map(c => c.id)]);
        this.rng = new genre_utils_1.Random(seed);
    }
    snapshot() { return (0, genre_utils_1.clone)({ players: this.players, cash: this.cash, matches: this.matches, lineup: this.lineup, schedule: this.schedule, rng: this.rng.state }); }
    select(ids, formation) { for (const v of [formation.DF, formation.MF, formation.FW])
        (0, genre_utils_1.integer)(v, 1, 8); if (formation.DF + formation.MF + formation.FW !== 10 || ids.length !== 11 || new Set(ids).size !== 11)
        return false; const ps = ids.map(k => this.players.find(p => p.id === k)); if (ps.some(p => !p))
        return false; for (const r of roles) {
        if (ps.filter(p => p.role === r).length !== (r === 'GK' ? 1 : formation[r]))
            return false;
    } this.lineup = [...ids]; return true; }
    train(k) { const p = this.players.find(p => p.id === k); if (!p || p.fitness < 15 || p.skill >= 100 || this.cash < 20)
        return false; this.cash -= 20; p.skill++; p.fitness -= 15; return true; }
    rest() { for (const p of this.players)
        p.fitness = Math.min(100, p.fitness + 20); }
    sign(p) { player(p); if (this.players.some(q => q.id === p.id) || this.cash < p.value)
        return false; this.cash -= p.value; this.players.push((0, genre_utils_1.clone)(p)); return true; }
    sell(k) { const p = this.players.find(q => q.id === k); if (!p || this.players.length <= 11 || this.lineup.includes(k))
        return false; const next = (0, genre_utils_1.add)(this.cash, p.value); this.players = this.players.filter(q => q.id !== k); this.cash = next; return true; }
    youth(k) { (0, genre_utils_1.id)(k); if (this.cash < 60 || this.players.some(p => p.id === k))
        return false; this.cash -= 60; this.players.push({ id: k, role: roles[this.rng.int(4)], skill: 35 + this.rng.int(21), fitness: 100, age: 16, wage: 5, value: 80 }); return true; }
    playNext() { const f = this.schedule[this.matches.length]; if (!f)
        return null; const mine = f.includes(this.clubId), ps = this.lineup.map(k => this.players.find(p => p.id === k)); const wage = mine ? this.players.reduce((s, p) => (0, genre_utils_1.add)(s, p.wage), 0) : 0; if (mine && (ps.length !== 11 || ps.some(p => p.fitness < 10) || this.cash < wage))
        return null; const rating = (k) => k === this.clubId ? ps.reduce((s, p) => s + p.skill * (.5 + p.fitness / 200), 0) / 11 : this.rivals.find(c => c.id === k).rating; const a = rating(f[0]), b = rating(f[1]); if (mine && f[0] === this.clubId)
        (0, genre_utils_1.add)(this.cash - wage, 80); const goals = (x, y, home) => { let g = 0; const chance = Math.min(.65, Math.max(.05, .23 + (x - y) / 180 + (home ? .04 : 0))); for (let i = 0; i < 6; i++)
        if (this.rng.next() < chance)
            g++; return g; }; const m = { home: f[0], away: f[1], homeGoals: goals(a, b, true), awayGoals: goals(b, a, false) }; if (mine) {
        this.cash = (0, genre_utils_1.add)(this.cash - wage, f[0] === this.clubId ? 80 : 0);
        ps.forEach(p => p.fitness -= 10);
    } this.matches.push(m); return (0, genre_utils_1.clone)(m); }
    table() { return standings([this.clubId, ...this.rivals.map(c => c.id)], this.matches); }
}
exports.FootballClub = FootballClub;
