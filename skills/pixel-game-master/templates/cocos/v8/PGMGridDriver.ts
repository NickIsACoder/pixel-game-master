import {_decorator,Component} from 'cc';
import {PixelGameSession} from '../PixelGameSession';
import {PGMActor} from './PGMActor';
import {PGMJoystick} from './PGMJoystick';
import {PGMViewport} from './PGMViewport';
const {ccclass,property}=_decorator;
/** Optional V4 grid driver; no physics or cross-scene loading implied. */
@ccclass('PGMGridDriver')
export class PGMGridDriver extends Component {
 @property(PixelGameSession) session:PixelGameSession|null=null;
 @property(PGMActor) actor:PGMActor|null=null;
 @property(PGMJoystick) joystick:PGMJoystick|null=null;
 @property(PGMViewport) viewport:PGMViewport|null=null;
 @property follow=false;
 private elapsed=0;private last:{x:number;y:number;scene:string}|null=null;
 onDisable(){this.last=null;this.elapsed=0;}
 update(dt:number){if(!this.session||!this.actor||!this.viewport)return;const s=this.session.game.snapshot(),p=s.position,v=this.viewport;const last=this.last,changed=!!last&&last.scene===s.scene&&(last.x!==p.x||last.y!==p.y);this.actor.at(p.x,p.y,v.mapWidth,v.mapHeight,v.tile);if(!last||last.scene!==s.scene)this.actor.motion(0,0);else if(changed)this.actor.motion(p.x-last.x,last.y-p.y);this.last={...p,scene:s.scene};if(this.follow)v.focus(p.x+.5,p.y+.5);this.elapsed+=dt;if(this.elapsed<.18)return;this.elapsed=0;const a=this.joystick?.value;if(a&&(a.x||a.y)){const dx=Math.abs(a.x)>Math.abs(a.y)?Math.sign(a.x):0,dy=dx?0:-Math.sign(a.y);this.session.go(p.x+dx,p.y+dy);}else if(!changed)this.actor.motion(0,0);}
}
