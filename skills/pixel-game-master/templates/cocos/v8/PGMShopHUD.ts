import {_decorator,Component,Node,UITransform,Label,Button,Sprite,SpriteFrame,Color} from 'cc';
import {PGMGenreSession} from './PGMGenreSession';
const {ccclass,property}=_decorator;
/** Runtime-only demo HUD, add to a separate Canvas child; requires the provided shop profile. */
@ccclass('PGMShopHUD')
export class PGMShopHUD extends Component {
 @property(PGMGenreSession) session:PGMGenreSession|null=null; @property(SpriteFrame) buttonFrame:SpriteFrame|null=null;
 private root:Node|null=null;private info:Label|null=null;
 start(){if(!this.session||!this.node.getComponent(UITransform))throw Error('assign shop session + UITransform');const root=new Node('PGMShopDemo');root.layer=this.node.layer;this.node.addChild(root);root.addComponent(UITransform).setContentSize(420,500);this.root=root;
 this.info=this.label(root,'',0,180,400,110,22);
 const cmds:[string,()=>void][]=[['進貨 5 份',()=>this.session!.dispatch('restock',['leaf',5])],['開店',()=>this.session!.dispatch('open')],['服務首位顧客',()=>{const s=this.session!.snapshot() as {orders?:{id:number}[]};if(s?.orders?.length)this.session!.dispatch('serve',[s.orders[0].id]);}],['結束營業',()=>this.session!.dispatch('close')],['存檔',()=>this.session!.save()],['讀檔',()=>this.session!.load()]];
 cmds.forEach(([title,fn],i)=>{const b=new Node('Action'+i);b.layer=root.layer;root.addChild(b);b.setPosition(0,90-i*60,0);b.addComponent(UITransform).setContentSize(300,52);if(this.buttonFrame){const sprite=b.addComponent(Sprite);sprite.spriteFrame=this.buttonFrame;sprite.type=Sprite.Type.SLICED;sprite.sizeMode=Sprite.SizeMode.CUSTOM;b.getComponent(UITransform)!.setContentSize(300,52);}const button=b.addComponent(Button);if(this.buttonFrame)button.target=b;this.label(b,title,0,0,290,50,20);b.on(Button.EventType.CLICK,()=>{fn();this.refresh();},this);});this.refresh();}
 private label(parent:Node,text:string,x:number,y:number,w:number,h:number,size:number){const n=new Node('Text');n.layer=parent.layer;parent.addChild(n);n.setPosition(x,y,0);n.addComponent(UITransform).setContentSize(w,h);const l=n.addComponent(Label);l.string=text;l.fontSize=size;l.lineHeight=size+4;l.color=Color.WHITE;return l;}
 private refresh(){const s=this.session?.snapshot() as {cash:number;day:number;stock:Record<string,number>;orders:unknown[];sold:number}|undefined;if(this.info&&s)this.info.string=`第 ${s.day} 天 | 金幣 ${s.cash}\n茶葉 ${s.stock.leaf??0} | 訂單 ${s.orders.length}\n累計售出 ${s.sold}`;}
 onDestroy(){this.root?.destroy();this.root=null;this.info=null;}
}
