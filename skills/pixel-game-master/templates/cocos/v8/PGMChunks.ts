import {_decorator,Component,Node,Prefab,instantiate,resources} from 'cc';
import {ChunkStream} from '../engine';
import {PGMViewport} from './PGMViewport';
const {ccclass,property}=_decorator;
type Live={node:Node;asset:Prefab};
@ccclass('PGMChunks')
export class PGMChunks extends Component {
 @property(PGMViewport) viewport:PGMViewport|null=null;
 @property chunkSize=16; @property folder='pgm/chunks'; @property margin=1;
 private stream:ChunkStream<Live>|null=null;private key='';private elapsed=0;private failed=false;
 onEnable(){this.key='';this.failed=false;this.elapsed=0;this.stream=new ChunkStream(k=>this.load(k),v=>{v.node.removeFromParent();v.node.destroy();v.asset.decRef();},(id,e)=>{this.failed=true;console.warn('PGM chunk '+id,e);},v=>{const world=this.viewport?.world;if(!world?.isValid)throw Error('world unavailable');world.addChild(v.node);});}
 onDisable(){this.stream?.close();this.stream=null;this.key='';}
 private load(k:string):Promise<Live>{const viewport=this.viewport;if(!viewport?.world)return Promise.reject(Error('missing world'));const world=viewport.world;const size=this.chunkSize,tile=viewport.tile,height=viewport.mapHeight;return new Promise<Live>((resolve,reject)=>{resources.load(`${this.folder}/${k.replace(',','_')}`,Prefab,(err,asset)=>{if(err||!asset){reject(err??Error('missing prefab'));return;}asset.addRef();try{const node=instantiate(asset);const [x,y]=k.split(',').map(Number);node.setPosition(x*size*tile,(height-Math.min(height,(y+1)*size))*tile,0);resolve({node,asset});}catch(e){asset.decRef();reject(e);}});});}
 update(dt:number){if(!this.viewport||!this.stream)return;this.elapsed+=dt;if(this.elapsed<.15)return;this.elapsed=0;const ids=this.viewport.visible(this.chunkSize,this.margin);const k=ids.join(';');if(k===this.key&&!this.failed)return;this.key=k;this.failed=false;void this.stream.update(ids);}
}
