"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Farm = void 0;
const genre_utils_1 = require("./genre-utils");
class Farm {
    constructor(size, cash, crops, seed = 1) {
        this.day = 1;
        this.weather = 'sun';
        this.animals = 0;
        this.feed = 0;
        this.eggs = 0;
        this.produce = {};
        this.cash = (0, genre_utils_1.integer)(cash, 0, Number.MAX_SAFE_INTEGER);
        this.plots = Array((0, genre_utils_1.integer)(size, 1, 256)).fill(null);
        if (new Set(crops.map(c => c.id)).size !== crops.length)
            throw Error('duplicate crop');
        for (const c of crops) {
            (0, genre_utils_1.id)(c.id);
            (0, genre_utils_1.integer)(c.days, 1, 28);
            (0, genre_utils_1.integer)(c.seedCost, 1, 10000);
            (0, genre_utils_1.integer)(c.sellPrice, 1, 10000);
            (0, genre_utils_1.integer)(c.season, 0, 4);
        }
        this.crops = (0, genre_utils_1.clone)(crops);
        this.rng = new genre_utils_1.Random(seed);
    }
    get season() { return Math.floor((this.day - 1) / 28) % 4 + 1; }
    snapshot() { return (0, genre_utils_1.clone)({ cash: this.cash, day: this.day, season: this.season, weather: this.weather, plots: this.plots, animals: this.animals, feed: this.feed, eggs: this.eggs, produce: this.produce, rng: this.rng.state }); }
    plant(i, k) { (0, genre_utils_1.integer)(i, 0, this.plots.length - 1); const c = this.crops.find(c => c.id === k); if (!c || this.plots[i] || this.cash < c.seedCost || (c.season !== 0 && c.season !== this.season))
        return false; this.cash -= c.seedCost; this.plots[i] = { crop: k, growth: 0, watered: false }; return true; }
    water(i) { (0, genre_utils_1.integer)(i, 0, this.plots.length - 1); const p = this.plots[i]; if (!p || p.watered)
        return false; p.watered = true; return true; }
    harvest(i) { var _a; (0, genre_utils_1.integer)(i, 0, this.plots.length - 1); const p = this.plots[i]; if (!p)
        return false; const c = this.crops.find(c => c.id === p.crop); if (p.growth < c.days)
        return false; this.produce[c.id] = (0, genre_utils_1.add)((_a = this.produce[c.id]) !== null && _a !== void 0 ? _a : 0, 1); this.plots[i] = null; return true; }
    sell(k, qty) { var _a; (0, genre_utils_1.integer)(qty, 1, 100000); const c = this.crops.find(c => c.id === k); if (!c || ((_a = this.produce[k]) !== null && _a !== void 0 ? _a : 0) < qty)
        return false; this.cash = (0, genre_utils_1.add)(this.cash, c.sellPrice * qty); this.produce[k] -= qty; return true; }
    buyChicken() { if (this.cash < 40 || this.animals >= 100)
        return false; this.cash -= 40; this.animals++; return true; }
    buyFeed(n) { (0, genre_utils_1.integer)(n, 1, 10000); if (this.cash < n * 2)
        return false; this.feed = (0, genre_utils_1.add)(this.feed, n); this.cash -= n * 2; return true; }
    sellEggs(n) { (0, genre_utils_1.integer)(n, 1, 10000); if (this.eggs < n)
        return false; this.cash = (0, genre_utils_1.add)(this.cash, n * 6); this.eggs -= n; return true; }
    nextDay() { const fed = Math.min(this.animals, this.feed), eggs = (0, genre_utils_1.add)(this.eggs, fed); for (const p of this.plots) {
        if (!p)
            continue;
        const c = this.crops.find(c => c.id === p.crop);
        if (p.watered || this.weather === 'rain')
            p.growth = Math.min(c.days, p.growth + 1);
        p.watered = false;
    } this.feed -= fed; this.eggs = eggs; this.day++; this.weather = this.rng.next() < .25 ? 'rain' : 'sun'; this.plots = this.plots.map(p => { if (!p)
        return null; const c = this.crops.find(c => c.id === p.crop); return c.season === 0 || c.season === this.season ? p : null; }); }
}
exports.Farm = Farm;
