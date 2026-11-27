import { _decorator, Component, sys } from 'cc';
import { Game, Saves, demoConfig } from './core';
import { World, Scenes } from './world';
const { ccclass } = _decorator;
/** Creator 3.x adapter starter. Bind your own UI and sprites; no fabricated scene/meta. */
@ccclass('PixelGameSession')
export class PixelGameSession extends Component {
    game = new Game(demoConfig);
    private saves = new Saves(sys.localStorage, 'pgm.example.v4');
    private world: World | null = null;
    private elapsed = 0;
    configureWorld(scenes: Scenes) { this.world = new World(this.game, scenes); this.elapsed = 0; }
    go(x: number, y: number) { return this.world?.go({x,y}) ?? false; }
    usePortal() { return this.world?.portal() ?? false; }
    brew() { this.game.craft('brew'); }
    sell() { this.game.craft('sell'); }
    restock() { this.game.craft('restock'); }
    upgradeShop() { this.game.upgrade('shop'); }
    claimSales() { this.game.claim('first_sales'); }
    nextDay() { this.game.advanceDay(); }
    saveGame() { this.saves.write(this.game); }
    loadGame() { const next = this.saves.read(demoConfig); if (next) { this.game = next; this.world = null; this.elapsed = 0; } }
    update(dt: number) { if (!this.world) return; this.elapsed += Math.min(dt, 0.25); while (this.elapsed >= 0.16) { this.elapsed -= 0.16; this.world.step(); } }
}
