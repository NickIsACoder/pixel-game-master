"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Shop = void 0;
const genre_utils_1 = require("./genre-utils");
class Shop {
    constructor(cash, products, seed = 1) {
        this.stock = {};
        this.unlocked = [];
        this.staff = 0;
        this.branches = 1;
        this.franchises = 0;
        this.day = 1;
        this.sold = 0;
        this.orders = [];
        this.serial = 0;
        this.opened = false;
        this.cash = (0, genre_utils_1.integer)(cash, 0, Number.MAX_SAFE_INTEGER);
        if (!products.length || new Set(products.map(p => p.id)).size !== products.length)
            throw Error('invalid products');
        for (const p of products) {
            (0, genre_utils_1.id)(p.id);
            (0, genre_utils_1.integer)(p.price, 1, 1000000);
            (0, genre_utils_1.integer)(p.researchCost, 0, 1000000);
            if (!Object.keys(p.ingredients).length)
                throw Error('empty recipe');
            for (const [k, v] of Object.entries(p.ingredients)) {
                (0, genre_utils_1.id)(k);
                (0, genre_utils_1.integer)(v, 1, 10000);
            }
        }
        this.products = (0, genre_utils_1.clone)(products);
        this.unlocked = products.filter(p => p.researchCost === 0).map(p => p.id);
        if (!this.unlocked.length)
            throw Error('no starter recipe');
        this.rng = new genre_utils_1.Random(seed);
    }
    snapshot() { return (0, genre_utils_1.clone)({ cash: this.cash, stock: this.stock, unlocked: this.unlocked, staff: this.staff, branches: this.branches, franchises: this.franchises, day: this.day, sold: this.sold, orders: this.orders, serial: this.serial, opened: this.opened, rng: this.rng.state }); }
    restock(k, qty, unitCost) { var _a; (0, genre_utils_1.id)(k); (0, genre_utils_1.integer)(qty, 1, 100000); (0, genre_utils_1.integer)(unitCost, 1, 100000); if (!this.products.some(p => Object.keys(p.ingredients).includes(k)))
        return false; const cost = qty * unitCost; if (this.cash < cost)
        return false; const amount = (0, genre_utils_1.add)((_a = this.stock[k]) !== null && _a !== void 0 ? _a : 0, qty); this.cash -= cost; this.stock[k] = amount; return true; }
    research(k) { const p = this.products.find(p => p.id === k); if (!p || this.unlocked.includes(k) || this.cash < p.researchCost)
        return false; this.cash -= p.researchCost; this.unlocked.push(k); return true; }
    hire() { if (this.cash < 50 || this.staff >= 20)
        return false; this.cash -= 50; this.staff++; return true; }
    expand() { if (this.cash < 300 || this.branches >= 10)
        return false; this.cash -= 300; this.branches++; return true; }
    franchise() { if (this.branches < 3 || this.franchises >= 10 || this.cash < 100)
        return false; this.cash -= 100; this.franchises++; return true; }
    openDay() { if (this.opened)
        return false; this.opened = true; const n = Math.min(60, 3 * this.branches + this.staff); for (let i = 0; i < n; i++) {
        const channel = this.rng.next() < .35 ? 'delivery' : 'walkin';
        this.orders.push({ id: ++this.serial, product: this.unlocked[this.rng.int(this.unlocked.length)], channel, expires: this.day });
    } return true; }
    serve(k) { const o = this.orders.find(o => o.id === k); if (!o || o.expires !== this.day)
        return false; const p = this.products.find(p => p.id === o.product); if (Object.entries(p.ingredients).some(([k, v]) => { var _a; return ((_a = this.stock[k]) !== null && _a !== void 0 ? _a : 0) < v; }))
        return false; const net = o.channel === 'delivery' ? Math.floor(p.price * .8) : p.price; const cash = (0, genre_utils_1.add)(this.cash, net); for (const [k, v] of Object.entries(p.ingredients))
        this.stock[k] -= v; this.cash = cash; this.sold++; this.orders = this.orders.filter(o => o.id !== k); return true; }
    closeDay() { if (!this.opened)
        return false; const wage = this.staff * 5 + this.branches * 3, royalty = this.franchises * 10; if (this.cash + royalty < wage)
        return false; this.cash = (0, genre_utils_1.add)(this.cash, royalty) - wage; this.orders = []; this.opened = false; this.day++; return true; }
}
exports.Shop = Shop;
