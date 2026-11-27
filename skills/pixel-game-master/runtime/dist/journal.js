"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.JournalStorage = exports.Journal = void 0;
exports.adapter = adapter;
exports.migrateSave = migrateSave;
/** Replay-based save format for deterministic local games, not anti-cheat or cloud storage. */
const genre_utils_1 = require("./genre-utils");
const MAX = 10000, MAX_BYTES = 4000000;
function encode(v) { const s = JSON.stringify(v); if (s === undefined || s.length > MAX_BYTES)
    throw Error('invalid JSON or size limit'); return s; }
function checkAction(a) { if (!a || typeof a.name !== 'string' || !Array.isArray(a.args) || a.args.length > 8 || encode(a).length > 16384)
    throw Error('invalid action'); }
class Journal {
    constructor(profile, factory) {
        this.profile = profile;
        this.factory = factory;
        this.actions = [];
        if (!profile || profile.length > 128)
            throw Error('invalid profile');
        this.model = factory();
    }
    snapshot() { return (0, genre_utils_1.clone)(this.model.snapshot()); }
    dispatch(a) { checkAction(a); if (this.actions.length >= MAX)
        throw Error('journal limit'); const command = (0, genre_utils_1.clone)(a); try {
        const result = this.model.apply(command);
        this.actions.push((0, genre_utils_1.clone)(command));
        return result;
    }
    catch (e) {
        const candidate = this.factory();
        for (const old of this.actions)
            candidate.apply((0, genre_utils_1.clone)(old));
        this.model = candidate;
        throw e;
    } }
    export() { return encode({ version: 1, profile: this.profile, actions: this.actions, state: this.snapshot() }); }
    restore(raw) { if (typeof raw !== 'string' || raw.length > MAX_BYTES)
        throw Error('save size limit'); const s = JSON.parse(raw); if (!s || s.version !== 1 || s.profile !== this.profile || !Array.isArray(s.actions) || s.actions.length > MAX)
        throw Error('incompatible save'); const candidate = this.factory(); for (const a of s.actions) {
        checkAction(a);
        candidate.apply((0, genre_utils_1.clone)(a));
    } if (encode(candidate.snapshot()) !== encode(s.state))
        throw Error('replay state mismatch'); this.model = candidate; this.actions = (0, genre_utils_1.clone)(s.actions); }
}
exports.Journal = Journal;
class JournalStorage {
    constructor(store, key) {
        this.store = store;
        this.key = key;
        if (!key)
            throw Error('missing storage key');
    }
    write(j) { const data = j.export(); this.store.setItem(this.key, data); }
    read(j) { const raw = this.store.getItem(this.key); if (raw === null)
        return false; j.restore(raw); return true; }
}
exports.JournalStorage = JournalStorage;
/** Explicit allowed command handlers, no arbitrary property access. */
function adapter(snapshot, handlers) { return { snapshot, apply(a) { if (!Object.prototype.hasOwnProperty.call(handlers, a.name))
        throw Error('unknown action'); return handlers[a.name](a.args); } }; }
/** Explicit application-owned migration, old save untouched; transformed data must still pass replay verification. */
function migrateSave(raw, from, transform, target) { if (raw.length > MAX_BYTES)
    throw Error('save size limit'); const old = JSON.parse(raw); if (!old || old.version !== from || from === 1)
    throw Error('wrong migration source'); const next = encode(transform((0, genre_utils_1.clone)(old))); target.restore(next); return next; }
