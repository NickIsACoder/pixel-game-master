"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.Pool = exports.NPC = exports.World = void 0;
exports.validateGrid = validateGrid;
exports.walkable = walkable;
exports.pathfind = pathfind;
exports.clampCamera = clampCamera;
exports.visibleChunks = visibleChunks;
const equal = (a, b) => a.x === b.x && a.y === b.y;
function validateGrid(g) { if (!Array.isArray(g) || !g.length || !Array.isArray(g[0]) || !g[0].length || g.some(r => !Array.isArray(r) || r.length !== g[0].length || r.some(v => v !== 0 && v !== 1)))
    throw new Error('invalid collision grid'); }
function walkable(g, p) { return Number.isInteger(p.x) && Number.isInteger(p.y) && p.y >= 0 && p.y < g.length && p.x >= 0 && p.x < g[0].length && g[p.y][p.x] === 0; }
/** Four-neighbor A*, Manhattan distance, binary heap. Path includes endpoints. */
function pathfind(g, a, b) {
    var _a;
    validateGrid(g);
    if (!walkable(g, a) || !walkable(g, b))
        return null;
    const w = g[0].length, start = a.y * w + a.x, end = b.y * w + b.x, key = (p) => p.y * w + p.x, point = (i) => ({ x: i % w, y: Math.floor(i / w) }), h = (i) => { const p = point(i); return Math.abs(p.x - b.x) + Math.abs(p.y - b.y); };
    const heap = [];
    const push = (v) => { let i = heap.push(v) - 1; while (i > 0) {
        const p = (i - 1) >> 1;
        if (heap[p].f <= v.f)
            break;
        heap[i] = heap[p];
        i = p;
    } heap[i] = v; };
    const pop = () => { const root = heap[0], last = heap.pop(); if (heap.length) {
        let i = 0;
        while (i * 2 + 1 < heap.length) {
            let c = i * 2 + 1;
            if (c + 1 < heap.length && heap[c + 1].f < heap[c].f)
                c++;
            if (heap[c].f >= last.f)
                break;
            heap[i] = heap[c];
            i = c;
        }
        heap[i] = last;
    } return root; };
    const dist = new Map([[start, 0]]), prev = new Map();
    push({ i: start, g: 0, f: h(start) });
    while (heap.length) {
        const cur = pop();
        if (cur.g !== dist.get(cur.i))
            continue;
        if (cur.i === end) {
            const out = [b];
            let k = end;
            while (k !== start) {
                k = prev.get(k);
                out.push(point(k));
            }
            return out.reverse();
        }
        const p = point(cur.i);
        for (const [dx, dy] of [[0, -1], [1, 0], [0, 1], [-1, 0]]) {
            const n = { x: p.x + dx, y: p.y + dy };
            if (!walkable(g, n))
                continue;
            const k = key(n), cost = cur.g + 1;
            if (cost < ((_a = dist.get(k)) !== null && _a !== void 0 ? _a : Infinity)) {
                dist.set(k, cost);
                prev.set(k, cur.i);
                push({ i: k, g: cost, f: cost + h(k) });
            }
        }
    }
    return null;
}
class World {
    constructor(game, scenes) {
        this.game = game;
        this.route = [];
        this.scenes = JSON.parse(JSON.stringify(scenes));
        for (const [id, s] of Object.entries(this.scenes)) {
            validateGrid(s.collision);
            for (const p of s.portals) {
                const target = this.scenes[p.scene];
                if (!Object.prototype.hasOwnProperty.call(this.scenes, p.scene) || !walkable(s.collision, p.from) || !walkable(target.collision, p.to))
                    throw new Error('invalid portal: ' + id);
            }
        }
        const s = game.snapshot();
        this.current = s.scene;
        this.expected = s.position;
        if (!Object.prototype.hasOwnProperty.call(this.scenes, s.scene) || !walkable(this.scenes[s.scene].collision, s.position))
            throw new Error('invalid player spawn');
    }
    go(to) { const s = this.game.snapshot(); this.current = s.scene; this.expected = s.position; const p = pathfind(this.scenes[s.scene].collision, s.position, to); this.route = p ? p.slice(1) : []; return p !== null; }
    step() { const s = this.game.snapshot(); if (s.scene !== this.current || !equal(s.position, this.expected)) {
        this.route = [];
        this.current = s.scene;
        this.expected = s.position;
        return false;
    } const n = this.route.shift(); if (!n)
        return false; if (!walkable(this.scenes[s.scene].collision, n) || Math.abs(n.x - s.position.x) + Math.abs(n.y - s.position.y) !== 1) {
        this.route = [];
        return false;
    } this.expected = n; this.game.move(n); return true; }
    portal() { const s = this.game.snapshot(), p = this.scenes[s.scene].portals.find(p => equal(p.from, s.position)); if (!p)
        return false; this.route = []; this.game.enter(p.scene, p.to); this.current = p.scene; this.expected = p.to; return true; }
}
exports.World = World;
/** NPC follows schedule based on logical minute; step once per simulation tick. */
class NPC {
    constructor(grid, start, stops) {
        this.grid = grid;
        validateGrid(grid);
        if (!walkable(grid, start) || !stops.length || stops.some(s => !Number.isInteger(s.at) || s.at < 0 || s.at >= 1440 || !walkable(grid, s.position)) || new Set(stops.map(s => s.at)).size !== stops.length)
            throw new Error('invalid NPC schedule');
        this.pos = { ...start };
        this.stops = stops.map(s => ({ at: s.at, position: { ...s.position } })).sort((a, b) => a.at - b.at);
    }
    get position() { return { ...this.pos }; }
    tick(minute) { var _a; if (!Number.isInteger(minute) || minute < 0 || minute >= 1440)
        throw new Error('invalid minute'); const stop = (_a = this.stops.filter(s => s.at <= minute).pop()) !== null && _a !== void 0 ? _a : this.stops[this.stops.length - 1]; const path = pathfind(this.grid, this.pos, stop.position); if (path && path.length > 1)
        this.pos = path[1]; return this.position; }
}
exports.NPC = NPC;
/** Coordinates in tile units, y down. Clamp viewport center, handle viewport larger than map. */
function clampCamera(center, map, view) { if (![center.x, center.y, map.x, map.y, view.x, view.y].every(Number.isFinite) || map.x <= 0 || map.y <= 0 || view.x <= 0 || view.y <= 0)
    throw new Error('invalid camera'); const axis = (c, m, v) => v >= m ? m / 2 : Math.min(m - v / 2, Math.max(v / 2, c)); return { x: axis(center.x, map.x, view.x), y: axis(center.y, map.y, view.y) }; }
function visibleChunks(center, view, map, chunk, margin = 1) { if (!Number.isInteger(chunk) || chunk < 1 || !Number.isInteger(margin) || margin < 0)
    throw new Error('invalid chunks'); center = clampCamera(center, map, view); const out = []; for (let y = Math.max(0, Math.floor((center.y - view.y / 2) / chunk) - margin); y <= Math.min(Math.ceil(map.y / chunk) - 1, Math.ceil((center.y + view.y / 2) / chunk) - 1 + margin); y++)
    for (let x = Math.max(0, Math.floor((center.x - view.x / 2) / chunk) - margin); x <= Math.min(Math.ceil(map.x / chunk) - 1, Math.ceil((center.x + view.x / 2) / chunk) - 1 + margin); x++)
        out.push(`${x},${y}`); return out; }
class Pool {
    constructor(create, reset, dispose, max = 32) {
        this.create = create;
        this.reset = reset;
        this.dispose = dispose;
        this.max = max;
        this.free = [];
        this.active = new Set();
        if (!Number.isInteger(max) || max < 0)
            throw new Error('invalid pool capacity');
    }
    acquire() { const v = this.free.length ? this.free.pop() : this.create(); this.active.add(v); return v; }
    release(v) { if (!this.active.has(v))
        return false; this.active.delete(v); try {
        this.reset(v);
    }
    catch (e) {
        this.dispose(v);
        throw e;
    } if (this.free.length < this.max)
        this.free.push(v);
    else
        this.dispose(v); return true; }
    clear() { for (const v of this.free)
        this.dispose(v); this.free = []; }
}
exports.Pool = Pool;
