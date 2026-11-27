"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.RPG = void 0;
const genre_utils_1 = require("./genre-utils");
class RPG {
    constructor(seed = 1) {
        this.hp = 40;
        this.maxHp = 40;
        this.mp = 12;
        this.xp = 0;
        this.level = 1;
        this.gold = 30;
        this.potions = 2;
        this.weapon = { id: 'stick', power: 4, cost: 0 };
        this.foe = null;
        this.loot = {};
        this.rng = new genre_utils_1.Random(seed);
    }
    snapshot() { return (0, genre_utils_1.clone)({ hp: this.hp, maxHp: this.maxHp, mp: this.mp, xp: this.xp, level: this.level, gold: this.gold, potions: this.potions, weapon: this.weapon, foe: this.foe, loot: this.loot, rng: this.rng.state }); }
    equip(w) { (0, genre_utils_1.id)(w.id); (0, genre_utils_1.integer)(w.power, 1, 1000); (0, genre_utils_1.integer)(w.cost, 0, 1000000); if (this.foe || this.hp === 0 || this.gold < w.cost)
        return false; this.gold -= w.cost; this.weapon = (0, genre_utils_1.clone)(w); return true; }
    encounter(e) { (0, genre_utils_1.id)(e.id); (0, genre_utils_1.id)(e.drop); (0, genre_utils_1.integer)(e.hp, 1, 10000); (0, genre_utils_1.integer)(e.attack, 1, 1000); (0, genre_utils_1.integer)(e.defense, 0, 1000); (0, genre_utils_1.integer)(e.xp, 0, 10000); (0, genre_utils_1.integer)(e.gold, 0, 100000); if (this.foe || this.hp === 0)
        return false; this.foe = (0, genre_utils_1.clone)(e); return true; }
    turn(action) { var _a; const e = this.foe; if (!e || this.hp === 0)
        return null; if (!['attack', 'skill', 'guard', 'potion'].includes(action) || (action === 'skill' && this.mp < 3) || (action === 'potion' && (this.potions === 0 || this.hp === this.maxHp)))
        return null; let damage = 0, taken = 0; if (action === 'potion') {
        this.potions--;
        this.hp = Math.min(this.maxHp, this.hp + 15);
    }
    else if (action !== 'guard') {
        if (action === 'skill')
            this.mp -= 3;
        damage = Math.max(1, this.weapon.power + this.level + (action === 'skill' ? 7 : 0) + this.rng.int(3) - e.defense);
        e.hp = Math.max(0, e.hp - damage);
    } if (e.hp === 0) {
        this.gold = (0, genre_utils_1.add)(this.gold, e.gold);
        this.xp = (0, genre_utils_1.add)(this.xp, e.xp);
        this.loot[e.drop] = (0, genre_utils_1.add)((_a = this.loot[e.drop]) !== null && _a !== void 0 ? _a : 0, 1);
        while (this.xp >= this.level * 20) {
            this.xp -= this.level * 20;
            this.level++;
            this.maxHp += 5;
            this.hp = Math.min(this.maxHp, this.hp + 5);
        }
        this.foe = null;
        return { damage, taken, result: 'win' };
    } taken = Math.max(1, e.attack - (action === 'guard' ? 5 : 0)); this.hp = Math.max(0, this.hp - taken); if (!this.hp) {
        this.foe = null;
        return { damage, taken, result: 'lose' };
    } return { damage, taken, result: 'continue' }; }
    recover() { if (this.foe || this.gold < 10)
        return false; this.gold -= 10; this.hp = this.maxHp; this.mp = 12; return true; }
}
exports.RPG = RPG;
