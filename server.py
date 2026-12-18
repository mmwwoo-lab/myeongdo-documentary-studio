import os, re, base64
from pathlib import Path
from aiohttp import web, ClientSession, ClientTimeout
ROOT=Path(__file__).resolve().parent
@web.middleware
async def local_only(request, handler):
    if request.host.split(':')[0] not in ('localhost','127.0.0.1'): raise web.HTTPForbidden()
    if request.method=='POST' and request.headers.get('Origin') not in (None,'http://'+request.host): raise web.HTTPForbidden()
    return await handler(request)
async def ai(request):
    key=os.getenv('OPENAI_API_KEY'); kind=request.match_info['kind']
    if kind not in ('script','image','voice'): raise web.HTTPNotFound()
    if not key:return web.json_response({'error':'OPENAI_API_KEY 환경변수를 설정하세요. 수동 자료 등록도 가능합니다.'},status=503)
    try:
        data=await request.json(); prompt=str(data.get('prompt','')).strip()
        if not prompt or len(prompt)>12000:raise ValueError('입력 길이 확인')
        if kind=='script': endpoint='responses'; payload={'model':os.getenv('OPENAI_TEXT_MODEL','gpt-5.5'),'input':'한국어 역사 다큐멘터리 작가. 사실과 해석을 구분하고 확인되지 않은 인용 및 출처를 만들지 마라. '+prompt}
        elif kind=='image': endpoint='images/generations';payload={'model':os.getenv('OPENAI_IMAGE_MODEL','gpt-image-2.5-flare'),'prompt':prompt+' 역사적 재현 이미지, 문자나 워터마크 없이 영화적 조명과 고증된 복식.','size':'1536x1024','n':1}
        else: endpoint='audio/speech';payload={'model':os.getenv('OPENAI_TTS_MODEL','gpt-4o-mini-tts'),'voice':'alloy','input':prompt,'response_format':'mp3'}
        async with ClientSession(timeout=ClientTimeout(total=240)) as s:
            async with s.post('https://api.openai.com/v1/'+endpoint,json=payload,headers={'Authorization':'Bearer '+key}) as r:
                if r.status>=400:return web.json_response({'error':f'OpenAI 요청 실패 (HTTP {r.status}). 키, 모델 권한 및 한도를 확인하세요.'},status=502)
                if kind=='voice':return web.json_response({'audio':'data:audio/mpeg;base64,'+base64.b64encode(await r.read()).decode()})
                j=await r.json()
                if kind=='image':return web.json_response({'image':'data:image/png;base64,'+j['data'][0]['b64_json']})
                text='\n'.join(c['text'] for o in j.get('output',[]) for c in o.get('content',[]) if c.get('type')=='output_text')
                if not text:raise ValueError('대본 응답 없음')
                return web.json_response({'text':text})
    except Exception as e:return web.json_response({'error':'제작 실패: '+type(e).__name__},status=502)
# Serve only the existing production pages and the files linked from the newsroom.
SITE_FILES = (
    'index.html', 'documentary-v4.html', 'studio-v3.2.html',
    'README.documentary-v4.md', 'SKILL.md', 'PRODUCTION-ORDER-2026-1129-02.md',
    'QC-2026-1129-01.md', 'assets/news.css', 'assets/news.js', 'assets/news-studio.webp',
)
async def home(request):
    return web.FileResponse(ROOT/'index.html')

def site_file(path):
    async def send(request):
        return web.FileResponse(ROOT/path)
    return send

def app():
    a=web.Application(middlewares=[local_only])
    a.router.add_get('/',home)
    for path in SITE_FILES:
        a.router.add_get('/'+path,site_file(path))
    a.router.add_post('/api/{kind}',ai)
    return a
if __name__=='__main__':web.run_app(app(),host='127.0.0.1',port=8781)
