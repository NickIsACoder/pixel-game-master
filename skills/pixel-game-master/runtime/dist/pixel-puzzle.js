"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.PixelPuzzle = void 0;
exports.validateBoard = validateBoard;
exports.group = group;
exports.gravity = gravity;
exports.clearGroup = clearGroup;
exports.solved = solved;
exports.moves = moves;
exports.replay = replay;
exports.generatePuzzle = generatePuzzle;
const genre_utils_1 = require("./genre-utils");
function validateBoard(b) { if (!Array.isArray(b) || !b.length || b.length > 128 || !Array.isArray(b[0]) || !b[0].length || b[0].length > 128 || b.some(r => !Array.isArray(r) || r.length !== b[0].length || r.some(c => !Number.isInteger(c) || c < 0 || c > 12)))
    throw Error('invalid puzzle board'); }
function group(b, p) { validateBoard(b); const w = b[0].length, h = b.length; if (!Number.isInteger(p.x) || !Number.isInteger(p.y) || p.x < 0 || p.x >= w || p.y < 0 || p.y >= h || !b[p.y][p.x])
    return []; const color = b[p.y][p.x], out = [{ ...p }], seen = new Set([p.y * w + p.x]); for (let i = 0; i < out.length; i++) {
    const { x, y } = out[i];
    for (const [a, c] of [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]) {
        const k = c * w + a;
        if (a >= 0 && a < w && c >= 0 && c < h && b[c][a] === color && !seen.has(k)) {
            seen.add(k);
            out.push({ x: a, y: c });
        }
    }
} return out; }
function gravity(b) { validateBoard(b); const out = (0, genre_utils_1.clone)(b); for (let x = 0; x < b[0].length; x++) {
    const col = b.map(r => r[x]).filter(Boolean);
    const pad = b.length - col.length;
    for (let y = 0; y < b.length; y++)
        out[y][x] = y < pad ? 0 : col[y - pad];
} return out; }
function clearGroup(b, p) { const g = group(b, p); if (g.length < 2)
    return null; const out = (0, genre_utils_1.clone)(b); g.forEach(c => out[c.y][c.x] = 0); return { board: gravity(out), removed: g.length, score: g.length * g.length }; }
function solved(b) { validateBoard(b); return b.every(r => r.every(c => c === 0)); }
function moves(b) { validateBoard(b); const seen = new Set(), out = [], w = b[0].length; for (let y = 0; y < b.length; y++)
    for (let x = 0; x < w; x++) {
        const k = y * w + x;
        if (!b[y][x] || seen.has(k))
            continue;
        const g = group(b, { x, y });
        g.forEach(p => seen.add(p.y * w + p.x));
        if (g.length >= 2)
            out.push({ x, y });
    } return out; }
function replay(board, solution) { let b = (0, genre_utils_1.clone)(board); for (const p of solution) {
    const r = clearGroup(b, p);
    if (!r)
        return false;
    b = r.board;
} return solved(b); }
/** Paired columns remain identical after every legal group removal and gravity. No isolated cells can remain. */
function generatePuzzle(width, height, colors, seed) { (0, genre_utils_1.integer)(width, 2, 64); (0, genre_utils_1.integer)(height, 2, 64); (0, genre_utils_1.integer)(colors, 2, 12); if (width % 2)
    throw Error('paired puzzle requires even width'); const rng = new genre_utils_1.Random(seed), board = Array.from({ length: height }, () => Array.from({ length: width / 2 }, () => 1 + rng.int(colors)).flatMap(c => [c, c])); let b = (0, genre_utils_1.clone)(board); const solution = []; while (!solved(b)) {
    let p;
    for (let y = b.length - 1; y >= 0 && !p; y--)
        for (let x = 0; x < width; x++)
            if (b[y][x]) {
                p = { x, y };
                break;
            }
    const r = clearGroup(b, p);
    if (!r)
        throw Error('generator invariant');
    solution.push(p);
    b = r.board;
} return { width, height, colors, seed, board, solution, cells: width * height, solutionMoves: solution.length, initialGroups: moves(board).length }; }
class PixelPuzzle {
    constructor(board) {
        this.score = 0;
        this.combo = 0;
        this.history = [];
        validateBoard(board);
        this.b = (0, genre_utils_1.clone)(board);
    }
    snapshot() { return { board: (0, genre_utils_1.clone)(this.b), score: this.score, combo: this.combo, won: solved(this.b), stuck: !solved(this.b) && moves(this.b).length === 0 }; }
    tap(p) { const r = clearGroup(this.b, p); if (!r) {
        this.combo = 0;
        return false;
    } this.history.push({ b: this.b, score: this.score, combo: this.combo }); this.combo++; this.score += r.score + Math.min(10, this.combo - 1) * r.removed; this.b = r.board; return true; }
    hint() { var _a; return (_a = moves(this.b)[0]) !== null && _a !== void 0 ? _a : null; }
    undo() { const old = this.history.pop(); if (!old)
        return false; this.b = old.b; this.score = old.score; this.combo = old.combo; return true; }
}
exports.PixelPuzzle = PixelPuzzle;
