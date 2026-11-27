import {_decorator,Component,Node,UITransform,EventTouch,Vec3} from 'cc';
const {ccclass,property}=_decorator;
/** UI joystick with one owned finger, normalized output and configurable dead zone. */
@ccclass('PGMJoystick')
export class PGMJoystick extends Component {
 @property(Node) knob:Node|null=null; @property radius=70; @property deadZone=.15;
 private finger:number|null=null; private axis={x:0,y:0};
 get value(){return {...this.axis};}
 onEnable(){if(!this.node.getComponent(UITransform)||!Number.isFinite(this.radius)||this.radius<=0||!Number.isFinite(this.deadZone)||this.deadZone<0||this.deadZone>=1)throw Error('invalid joystick');this.node.on(Node.EventType.TOUCH_START,this.begin,this);this.node.on(Node.EventType.TOUCH_MOVE,this.move,this);this.node.on(Node.EventType.TOUCH_END,this.end,this);this.node.on(Node.EventType.TOUCH_CANCEL,this.end,this);}
 onDisable(){this.node.off(Node.EventType.TOUCH_START,this.begin,this);this.node.off(Node.EventType.TOUCH_MOVE,this.move,this);this.node.off(Node.EventType.TOUCH_END,this.end,this);this.node.off(Node.EventType.TOUCH_CANCEL,this.end,this);this.reset();}
 private begin(e:EventTouch){if(this.finger!==null)return;this.finger=e.getID();this.move(e);}
 private move(e:EventTouch){if(e.getID()!==this.finger)return;const p=e.getUILocation(),q=this.node.getComponent(UITransform)!.convertToNodeSpaceAR(new Vec3(p.x,p.y,0)),len=Math.hypot(q.x,q.y),scale=Math.min(1,this.radius/Math.max(len,1e-9)),x=q.x*scale,y=q.y*scale;this.knob?.setPosition(x,y,0);this.axis=len/this.radius<this.deadZone?{x:0,y:0}:{x:x/this.radius,y:y/this.radius};}
 private end(e:EventTouch){if(e.getID()===this.finger)this.reset();}
 private reset(){this.finger=null;this.axis={x:0,y:0};this.knob?.setPosition(0,0,0);}
}
