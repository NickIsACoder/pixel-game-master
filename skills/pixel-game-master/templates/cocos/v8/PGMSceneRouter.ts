import {_decorator,Component,director,Label} from 'cc';
const {ccclass,property}=_decorator;
/** Only loads named scenes already registered in the real Creator build configuration. */
@ccclass('PGMSceneRouter')
export class PGMSceneRouter extends Component {
 @property([String]) allowed:string[]=[]; @property(Label) status:Label|null=null;
 private busy=false;
 go(name:string){if(this.busy||!this.allowed.includes(name))return false;this.busy=true;try{const started=director.loadScene(name,(err)=>{this.busy=false;if(err&&this.status?.isValid)this.status.string=String(err);});if(!started){this.busy=false;if(this.status)this.status.string='Scene unavailable: '+name;}return started;}catch(e){this.busy=false;if(this.status)this.status.string=String(e);return false;}}
}
