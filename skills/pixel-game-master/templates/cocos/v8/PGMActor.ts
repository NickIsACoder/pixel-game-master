import {_decorator,Component,Animation,AnimationClip} from 'cc';
import {AnimationState,MapSpace} from '../engine';
const {ccclass,property}=_decorator;
@ccclass('PGMActor')
export class PGMActor extends Component {
 @property(Animation) animator:Animation|null=null;
 private state=new AnimationState();private playing='';
 onEnable(){this.playing='';this.animator?.on(Animation.EventType.FINISHED,this.finished,this);this.play(this.state.clip);}
 onDisable(){this.animator?.off(Animation.EventType.FINISHED,this.finished,this);this.playing='';}
 private finished(){this.play(this.state.finish());}
 private play(name:string){if(!this.animator||name===this.playing)return;const clip=this.animator.clips.find((c:AnimationClip|null)=>c?.name===name);if(!clip)return;this.animator.play(name);this.playing=name;}
 motion(dx:number,dy:number,run=false){this.play(this.state.move(dx,dy,run));}
 attack(){this.play(this.state.action('attack'));} hit(){this.play(this.state.action('hit'));} die(){this.play(this.state.action('death'));}
 at(x:number,y:number,width:number,height:number,tile:number){const p=new MapSpace(width,height,tile).local({x,y});this.node.setPosition(p.x,p.y,0);}
}
