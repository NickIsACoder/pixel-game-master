import { _decorator, Component, Node, UITransform, EventTouch, Vec3 } from 'cc';
import {CameraModel,Gestures,MapSpace} from '../engine';
const {ccclass,property}=_decorator;
/** Canvas UI world, not a perspective camera. Viewport anchor .5,.5; world anchor 0,0. */
@ccclass('PGMViewport')
export class PGMViewport extends Component {
 @property(Node) world:Node|null=null;
 @property mapWidth=96; @property mapHeight=64; @property tile=32;
 private camera:CameraModel|null=null;private gestures=new Gestures();private space:MapSpace|null=null;
 onEnable(){const ui=this.node.getComponent(UITransform);if(!ui||!this.world)throw Error('assign viewport UITransform and world');if(this.world.parent!==this.node)throw Error('world must be direct child of viewport');const wu=this.world.getComponent(UITransform);if(!wu)throw Error('world UITransform required');wu.setAnchorPoint(0,0);wu.setContentSize(this.mapWidth*this.tile,this.mapHeight*this.tile);this.space=new MapSpace(this.mapWidth,this.mapHeight,this.tile);this.camera=new CameraModel({x:this.mapWidth,y:this.mapHeight},{x:ui.width/this.tile,y:ui.height/this.tile});this.node.on(Node.EventType.TOUCH_START,this.startTouch,this);this.node.on(Node.EventType.TOUCH_MOVE,this.moveTouch,this);this.node.on(Node.EventType.TOUCH_END,this.endTouch,this);this.node.on(Node.EventType.TOUCH_CANCEL,this.endTouch,this);this.node.on(Node.EventType.SIZE_CHANGED,this.resize,this);this.renderWorld();}
 onDisable(){this.node.off(Node.EventType.TOUCH_START,this.startTouch,this);this.node.off(Node.EventType.TOUCH_MOVE,this.moveTouch,this);this.node.off(Node.EventType.TOUCH_END,this.endTouch,this);this.node.off(Node.EventType.TOUCH_CANCEL,this.endTouch,this);this.node.off(Node.EventType.SIZE_CHANGED,this.resize,this);this.gestures.clear();this.camera=null;}
 private point(e:EventTouch){const p=e.getUILocation();const local=this.node.getComponent(UITransform)!.convertToNodeSpaceAR(new Vec3(p.x,p.y,0));return {x:local.x/this.tile,y:local.y/this.tile};}
 private startTouch(e:EventTouch){this.gestures.start(e.getID(),this.point(e));}
 private moveTouch(e:EventTouch){const g=this.gestures.move(e.getID(),this.point(e));if(!g||!this.camera)return;this.camera.pan(g.dx,g.dy);this.camera.zoomAt(this.camera.zoom*g.scale,g.anchor);this.renderWorld();}
 private endTouch(e:EventTouch){this.gestures.end(e.getID());}
 private resize(){const ui=this.node.getComponent(UITransform);if(!ui||!this.camera||ui.width<=0||ui.height<=0)return;this.camera.resize({x:ui.width/this.tile,y:ui.height/this.tile});this.renderWorld();}
 focus(x:number,y:number){this.camera?.focus({x,y});this.renderWorld();}
 zoom(value:number){this.camera?.zoomAt(value);this.renderWorld();}
 visible(size:number,margin=1){return this.camera?.chunks(size,margin)??[];}
 private renderWorld(){if(!this.world||!this.camera)return;const c=this.camera.center,z=this.camera.zoom;this.world.setScale(z,z,1);this.world.setPosition(-c.x*this.tile*z,-(this.mapHeight-c.y)*this.tile*z,0);}
 cellFromUI(x:number,y:number){if(!this.world||!this.space)return null;const p=this.world.getComponent(UITransform)!.convertToNodeSpaceAR(new Vec3(x,y,0));return this.space.cell(p);}
}
