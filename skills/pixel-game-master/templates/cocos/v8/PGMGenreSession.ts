import {_decorator,Component,JsonAsset,sys,Label} from 'cc';
import {createGenreSession,Profile} from '../genre-session';
import {Journal,JournalStorage} from '../journal';
const {ccclass,property}=_decorator;
@ccclass('PGMGenreSession')
export class PGMGenreSession extends Component {
 @property(JsonAsset) profile:JsonAsset|null=null; @property saveKey=''; @property(Label) status:Label|null=null;
 private journal:Journal|null=null;private store:JournalStorage|null=null;
 onLoad(){if(!this.profile||!this.saveKey)throw Error('assign profile and unique save key');this.journal=createGenreSession(this.profile.json as Profile);this.store=new JournalStorage(sys.localStorage,this.saveKey);}
 private message(s:string){if(this.status)this.status.string=s;}
 snapshot(){return this.journal?.snapshot();}
 dispatch(name:string,args:unknown[]=[]){if(!this.journal)throw Error('session not ready');try{const result=this.journal.dispatch({name,args});this.message(result===false||result===null?'操作未完成':'');return result;}catch(e){this.message(String(e));return false;}}
 save(){try{if(this.journal&&this.store){this.store.write(this.journal);this.message('已儲存');}}catch(e){this.message(String(e));}}
 load(){try{if(this.journal&&this.store)this.message(this.store.read(this.journal)?'已讀取':'沒有存檔');}catch(e){this.message(String(e));}}
}
