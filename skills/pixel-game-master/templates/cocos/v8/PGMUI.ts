import {_decorator,Component,Node,Label,Button,Prefab,instantiate,UITransform,Sprite,SpriteFrame} from 'cc';
import {ModalStack} from '../engine';
const {ccclass,property}=_decorator;
@ccclass('PGMUI')
export class PGMUI extends Component {
 @property(Label) status:Label|null=null;
 private modals=new ModalStack<Node>((n,v)=>{n.active=v;});private unbind:(()=>void)[]=[];
 message(s:string){if(this.status)this.status.string=s;}
 open(n:Node){this.modals.open(n);} close(){this.modals.close();}
 bind(button:Button,fn:()=>void){button.node.on(Button.EventType.CLICK,fn,this);this.unbind.push(()=>button.node.off(Button.EventType.CLICK,fn,this));}
 onDisable(){for(const off of this.unbind)off();this.unbind=[];this.modals.clear();}
}
/** Actual runtime nodes only; Creator serializes author-owned assets. */
export function panel(parent:Node,name:string,frame:SpriteFrame,w:number,h:number){const node=new Node(name);node.layer=parent.layer;parent.addChild(node);const ui=node.addComponent(UITransform);const sprite=node.addComponent(Sprite);sprite.spriteFrame=frame;sprite.type=Sprite.Type.SLICED;sprite.sizeMode=Sprite.SizeMode.CUSTOM;ui.setContentSize(w,h);return node;}
export function prefab(parent:Node,asset:Prefab,x:number,y:number){const n=instantiate(asset);parent.addChild(n);n.setPosition(x,y,0);return n;}
