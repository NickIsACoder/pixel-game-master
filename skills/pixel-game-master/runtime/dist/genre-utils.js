"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.own = exports.Random = void 0;
exports.integer = integer;
exports.clone = clone;
exports.id = id;
exports.add = add;
/** Shared deterministic helpers for V7 genre kernels. */
function integer(n, min, max, label = 'value') { if (!Number.isSafeInteger(n) || n < min || n > max)
    throw new Error(`invalid ${label}`); return n; }
function clone(x) { return JSON.parse(JSON.stringify(x)); }
function id(s) { if (typeof s !== 'string' || !/^[a-z][a-z0-9_-]{0,63}$/.test(s) || ['constructor', 'prototype', '__proto__'].includes(s))
    throw new Error('invalid id'); return s; }
function add(a, b) { return integer(a + b, 0, Number.MAX_SAFE_INTEGER, 'balance'); }
class Random {
    constructor(seed) { this.value = integer(seed, 0, 4294967295, 'seed') >>> 0; }
    next() { this.value = (Math.imul(1664525, this.value) + 1013904223) >>> 0; return this.value / 4294967296; }
    int(n) { integer(n, 1, Number.MAX_SAFE_INTEGER); return Math.floor(this.next() * n); }
    get state() { return this.value; }
}
exports.Random = Random;
const own = (obj, k) => Object.prototype.hasOwnProperty.call(obj, k);
exports.own = own;
