'use strict';
const form=document.getElementById('news-form');
const out=document.getElementById('script-output');
const copy=document.getElementById('copy');
const save=document.getElementById('save');
const status=document.getElementById('status');
function setStatus(text){status.textContent=text;}
function compose(v){
 const value=key=>String(v.get(key)||'').trim();
 const required=['title','date','genre','source','lead','body'];
 if(required.some(x=>!value(x)))return '';
 return [
 '명도재 이명우 뉴스 | '+value('title'),
 '제작일: '+value('date')+'  /  분야: '+value('genre'),
 '공개 출처: '+value('source'),
 '',
 '[오프닝 · 이명우 앵커]',
 '안녕하세요. 명도재 주인장 이명우입니다.',
 value('lead'),
 '',
 '[설명 · 서현 AI 앵커]',
 value('body'),
 '',
 '[마무리 · 이명우 앵커]',
 value('close')||'(방송 전: 핵심과 시청자가 확인할 내용 한 문장을 추가하세요.)',
 '지금까지 명도재 이명우 뉴스였습니다.',
 '',
 '[출고 전 확인]',
 '□ 사실·계획·의견 구분  □ 날짜·이름·수치 대조  □ 이미지 사용권·출처 확인',
 '□ AI 재구성 표시(해당 시)  □ 자막·음량·영상 재생 확인'
 ].join('\n');
}
form.addEventListener('submit',e=>{
 e.preventDefault();
 const text=compose(new FormData(form));
 if(!text){out.value='';copy.disabled=save.disabled=true;setStatus('비어 있는 필수 항목을 확인해 주세요.');return;}
 out.value=text;copy.disabled=save.disabled=false;setStatus('대본을 구성했습니다. 확인 후 복사하거나 저장하세요.');
});
form.addEventListener('reset',()=>{out.value='';copy.disabled=save.disabled=true;setStatus('');});
copy.addEventListener('click',async()=>{
 try{await navigator.clipboard.writeText(out.value);setStatus('대본을 복사했습니다.');}
 catch{out.focus();out.select();setStatus('선택된 대본을 직접 복사해 주세요.');}
});
save.addEventListener('click',()=>{
 const url=URL.createObjectURL(new Blob(['\uFEFF',out.value],{type:'text/plain;charset=utf-8'}));
 const a=document.createElement('a');a.href=url;a.download='명도재뉴스_방송대본.txt';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),3000);
});
