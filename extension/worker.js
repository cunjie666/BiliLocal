importScripts('subtitles.js');
async function subtitles(id,p){
  async function api(path){
    const r=await fetch('https://api.bilibili.com/x/'+path,{credentials:'include',signal:AbortSignal.timeout(7000)});
    return (await r.json()).data;
  }
  const view=await api('web-interface/view?bvid='+id);
  const cid=view.pages[p-1].cid;
  const player=await api('player/v2?bvid='+id+'&cid='+cid);
  const best=pickSubtitle(player.subtitle.subtitles);
  if(!best)return [];
  const url=new URL(best.sub.subtitle_url,'https://www.bilibili.com');
  if(url.protocol!=='https:'||! /\.(hdslb|bilibili)\.com$/.test(url.hostname))return [];
  const data=await (await fetch(url,{signal:AbortSignal.timeout(8000)})).json();
  return parseSubtitleBody(data).segments.map(s=>[Math.floor(s.start),s.text]);
}
chrome.runtime.onMessage.addListener(async ({url},sender)=>{
  if(!sender.tab)return;
  const video=new URL(url);
  const id=video.pathname.match(/^\/video\/(BV\w{10})/)?.[1];
  if(!id)return;
  const page=Number(video.searchParams.get('p'))||1;
  const rows=await subtitles(id,page).catch(()=>[]);
  const target='http://127.0.0.1:17863/';
  const fragment=encodeURIComponent(JSON.stringify({id,page,rows}));
  await chrome.tabs.create({url:target+'#'+(fragment.length<1500000?fragment:encodeURIComponent(JSON.stringify({id,page,rows:[]})))});
});
