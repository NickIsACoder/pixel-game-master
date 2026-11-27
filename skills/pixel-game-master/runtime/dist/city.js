"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.City = void 0;
const genre_utils_1 = require("./genre-utils");
const specs = { road: { w: 1, h: 1, cost: 2 }, house: { w: 2, h: 2, cost: 30 }, shop: { w: 2, h: 2, cost: 50 }, power: { w: 2, h: 2, cost: 80 } };
class City {
    constructor(width, height, cash) {
        this.width = width;
        this.height = height;
        this.buildings = [];
        this.serial = 0;
        this.day = 1;
        (0, genre_utils_1.integer)(width, 4, 128);
        (0, genre_utils_1.integer)(height, 4, 128);
        this.cash = (0, genre_utils_1.integer)(cash, 0, Number.MAX_SAFE_INTEGER);
        this.cells = Array.from({ length: height }, () => Array(width).fill(0));
    }
    snapshot() { return (0, genre_utils_1.clone)({ width: this.width, height: this.height, cash: this.cash, day: this.day, cells: this.cells, buildings: this.buildings, serial: this.serial }); }
    place(kind, x, y) { if (!Object.prototype.hasOwnProperty.call(specs, kind))
        throw Error('invalid building'); (0, genre_utils_1.integer)(x, 0, this.width - 1); (0, genre_utils_1.integer)(y, 0, this.height - 1); const s = specs[kind]; if (x + s.w > this.width || y + s.h > this.height || this.cash < s.cost)
        return false; for (let a = y; a < y + s.h; a++)
        for (let b = x; b < x + s.w; b++)
            if (this.cells[a][b])
                return false; const k = ++this.serial; for (let a = y; a < y + s.h; a++)
        for (let b = x; b < x + s.w; b++)
            this.cells[a][b] = k; this.cash -= s.cost; this.buildings.push({ id: k, kind, x, y, w: s.w, h: s.h }); return true; }
    demolish(k) { const b = this.buildings.find(b => b.id === k); if (!b)
        return false; for (let y = b.y; y < b.y + b.h; y++)
        for (let x = b.x; x < b.x + b.w; x++)
            this.cells[y][x] = 0; this.buildings = this.buildings.filter(b => b.id !== k); return true; }
    service() { var _a; const roads = new Set(this.buildings.filter(b => b.kind === 'road').map(b => b.id)), connected = new Set(), q = []; for (const b of this.buildings)
        if (b.kind === 'road' && (b.x === 0 || b.y === 0 || b.x === this.width - 1 || b.y === this.height - 1)) {
            connected.add(b.id);
            q.push(b);
        } for (let i = 0; i < q.length; i++) {
        const { x, y } = q[i];
        for (const [a, c] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
            const k = (_a = this.cells[c]) === null || _a === void 0 ? void 0 : _a[a];
            if (roads.has(k) && !connected.has(k)) {
                connected.add(k);
                q.push({ x: a, y: c });
            }
        }
    } const access = (b) => { var _a, _b, _c, _d; for (let y = b.y; y < b.y + b.h; y++)
        if (connected.has((_a = this.cells[y]) === null || _a === void 0 ? void 0 : _a[b.x - 1]) || connected.has((_b = this.cells[y]) === null || _b === void 0 ? void 0 : _b[b.x + b.w]))
            return true; for (let x = b.x; x < b.x + b.w; x++)
        if (connected.has((_c = this.cells[b.y - 1]) === null || _c === void 0 ? void 0 : _c[x]) || connected.has((_d = this.cells[b.y + b.h]) === null || _d === void 0 ? void 0 : _d[x]))
            return true; return false; }; const active = this.buildings.filter(b => b.kind !== 'road' && access(b)); let power = active.filter(b => b.kind === 'power').length * 12; const capacity = power, served = []; let population = 0, income = 0; for (const b of active) {
        if (b.kind === 'power')
            continue;
        const need = b.kind === 'house' ? 2 : 3;
        if (power < need)
            continue;
        power -= need;
        served.push(b.id);
        if (b.kind === 'house') {
            population += 4;
            income += 3;
        }
        else
            income += 6;
    } return { connectedRoads: connected.size, accessible: active.map(b => b.id), served, population, income, powerCapacity: capacity, powerUsed: capacity - power, maintenance: active.filter(b => b.kind === 'power').length * 2 }; }
    nextDay() { const s = this.service(); if (this.cash + s.income < s.maintenance)
        return false; this.cash = (0, genre_utils_1.add)(this.cash, s.income) - s.maintenance; this.day++; return true; }
}
exports.City = City;
