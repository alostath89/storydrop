import os, json, re, time, threading, uuid, urllib.request, urllib.parse, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor, TimeoutError

PAGE = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>StoryDrop</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f6fa;color:#181925;font:16px system-ui,sans-serif}main{max-width:820px;margin:auto;padding:24px}header{display:flex;justify-content:space-between;align-items:center;direction:ltr;font-weight:850;font-size:24px}small{font-size:12px;color:#737386}section.hero{text-align:center;padding:50px 0 18px}h1{font-size:clamp(32px,6vw,50px);line-height:1.25;margin:14px 0}p{color:#626477;line-height:1.8}.eyebrow{color:#6945d7;font-size:12px;font-weight:bold}.panel{padding:22px;background:white;border:1px solid #e6e6ef;border-radius:23px;box-shadow:0 14px 45px #24204d0b}label{display:block;margin-bottom:10px;font-weight:bold;font-size:14px}form{display:flex;gap:10px}input{flex:1;min-width:0;direction:ltr;padding:15px;border:1px solid #dddde8;border-radius:12px;font:inherit;background:#f5f5f9}button,a.download{background:#6945d7;color:white;border:0;border-radius:12px;padding:15px 20px;font:inherit;font-weight:bold;text-decoration:none;text-align:center}button:disabled{opacity:.6}#status{text-align:center;margin:22px 0;color:#626477}#results{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}article{padding:10px;border:1px solid #e6e6ef;background:white;border-radius:16px}img,video{width:100%;aspect-ratio:9/16;object-fit:contain;background:#eee;border-radius:10px;display:block}a.download{display:block;margin-top:8px}footer{text-align:center;color:#898b99;margin-top:40px;font-size:12px}@media(max-width:520px){main{padding:18px}form{flex-direction:column}}
</style><main><header>storydrop.<small>أداة تعليمية</small></header><section class="hero"><div class="eyebrow">INSTAGRAM STORY DOWNLOADER</div><h1>الستوري اللي بدك إياها<br>بمكان واحد.</h1><p>استعرض الستوري العامة واحفظ المحتوى المسموح لك باستخدامه.</p></section><section class="panel"><label for="name">اسم مستخدم إنستغرام</label><form><input id="name" placeholder="@username" autocomplete="off" autocapitalize="none" maxlength="31" required><button>عرض الستوري</button></form><p><small>للمحتوى الخاص بك أو الذي لديك إذن بحفظه. الحسابات الخاصة غير مدعومة. النسخة التجريبية تعرض حتى 3 عناصر في الطلب.</small></p></section><div id="status" role="status"></div><div id="results"></div><footer>StoryDrop · مشروع تعليمي مستقل</footer></main><script>
const form=document.querySelector('form'),btn=form.querySelector('button'),status=document.querySelector('#status'),results=document.querySelector('#results');form.onsubmit=async e=>{e.preventDefault();results.replaceChildren();btn.disabled=true;status.textContent='جاري البحث…';try{let r=await fetch('/api/stories?username='+encodeURIComponent(document.querySelector('#name').value.trim().replace(/^@/,'')));let d=await r.json();if(!r.ok)throw Error(d.error);status.textContent=d.items.length?'الستوري المتاحة: '+d.items.length:'لم تظهر أي ستوري متاحة.';for(const i of d.items){let c=document.createElement('article'),m=document.createElement(i.type==='video'?'video':'img');m.src=i.preview;if(i.type==='video'){m.controls=true;m.playsInline=true;m.preload='metadata'}let a=document.createElement('a');a.className='download';a.href=i.download;a.textContent='تحميل ↓';c.append(m,a);results.append(c)}}catch(e){status.textContent=e.message}finally{btn.disabled=false}};
</script></html>"""
cache={}
lock=threading.Lock()
last={}
workers=ThreadPoolExecutor(max_workers=2)
slots=threading.BoundedSemaphore(2)
# Trial limit per process; provider account balance remains the hard credit limit.
lookup_cache={}
trial_remaining=10
def valid_url(url):
    try:
        u=urllib.parse.urlsplit(url)
        return u.scheme=="https" and not u.username and not u.password and u.port in (None,443) and any(u.hostname and (u.hostname==d or u.hostname.endswith("."+d)) for d in ("cdninstagram.com","fbcdn.net","rapidcdn.app","getinsaver.com"))
    except ValueError: return False
def provider_payload(name, maximum):
    key=os.getenv("GIS_KEY","").strip()
    if not key: raise RuntimeError("Missing provider key")
    req=urllib.request.Request("https://developers.getinsaver.com/v1/resolve",
        data=json.dumps({"service":"instagram-story","url":"https://www.instagram.com/stories/"+name+"/","max_results":maximum}).encode(),
        headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json","User-Agent":"StoryDrop/1.0"},
        method="POST")
    with opener.open(req,timeout=110) as response:
        raw=response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024: raise ValueError("Oversize response")
        return json.loads(raw)
def stories(name, maximum=3):
    global trial_remaining
    name=name.lower()
    with lock:
        found=lookup_cache.get(name)
        if found and found[0]>time.monotonic(): return 200,found[1]
        maximum=min(maximum,trial_remaining)
        if maximum<1: return 429,{"error":"انتهى حد الاختبار المؤقت"}
        trial_remaining-=maximum
    used=0
    try:
        data=provider_payload(name,maximum)
        if data.get("ok") is not True or data.get("service")!="instagram-story" or not isinstance(data.get("items"),list):
            raise ValueError("Invalid response schema")
        rows=data["items"]
        used=min(maximum,max(0,int(data.get("credits_used",len(rows)*2))//2))
        print("GIS_RESULT",len(rows),"credits",data.get("credits_used"),"hosts",sorted(set(str(urllib.parse.urlsplit(x.get("url","")).hostname) for x in rows if isinstance(x,dict) and isinstance(x.get("url"),str))),flush=True)
        items=[]
        for row in rows[:maximum]:
            if not isinstance(row,dict): continue
            kind=row.get("type")
            url=row.get("url")
            if kind not in ("image","video") or not isinstance(url,str) or not valid_url(url): continue
            token=uuid.uuid4().hex
            with lock: cache[token]=(url,time.monotonic()+600)
            items.append({"type":kind,"preview":"/api/media/"+token,"download":"/api/media/"+token+"?download=1"})
        if rows and not items: return 502,{"error":"الخدمة أعادت وسائط لكن روابطها غير مدعومة"}
        result={"items":items}
        with lock: lookup_cache[name]=(time.monotonic()+300,result)
        return 200,result
    except urllib.error.HTTPError as e:
        detail="unknown"
        try:
            body=json.loads(e.read(4096))
            code=str(body.get("code",""))
            if re.fullmatch(r"[A-Z0-9_]{1,80}",code): detail=code
        except Exception: pass
        print("GIS_HTTP",e.code,"code",detail,"content_type",e.headers.get_content_type(),flush=True)
        messages={400:"تعذر قبول رابط الحساب",401:"مفتاح الخدمة غير صالح أو غير مفعل",402:"الرصيد التجريبي غير كاف",403:"رفضت خدمة GetInSaver طلب الخادم (403)",422:"لا توجد ستوري عامة متاحة أو تعذر الوصول للحساب",429:"خدمة الستوري مشغولة حالياً"}
        return (e.code if e.code in messages else 502),{"error":messages.get(e.code,"خدمة جلب الستوري غير متاحة")}
    except Exception as e:
        print("GIS_ERROR",type(e).__name__,flush=True)
        return 502,{"error":"تعذر الاتصال بخدمة الستوري"}
    finally:
        with lock: trial_remaining+=maximum-used
def startup_probe():
    name=os.getenv("GIS_TEST_USERNAME","")
    if not re.fullmatch(r"[a-zA-Z0-9._]{1,30}",name) or not os.getenv("GIS_KEY"): return
    try:
        code,result=stories(name,1)
        print("GIS_CHECK",code,"items",len(result.get("items",[])),flush=True)
        if code==200 and result.get("items"):
            token=result["items"][0]["preview"].rsplit("/",1)[-1]
            with lock: url=cache[token][0]
            with opener.open(urllib.request.Request(url,headers={"Range":"bytes=0-1023"}),timeout=20) as res:
                print("GIS_MEDIA_CHECK",res.status,res.headers.get_content_type(),len(res.read(1024)),flush=True)
    except Exception as e: print("GIS_CHECK_FAILED",type(e).__name__,flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
opener=urllib.request.build_opener(NoRedirect())
class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, mime):
        self.send_response(code);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(body)
    def j(self,code,data):
        self.send(code,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_HEAD(self):
        self.send_response(200 if self.path=="/" else 404);self.end_headers()
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path)
        q=urllib.parse.parse_qs(p.query)
        if p.path=="/": return self.send(200,PAGE.encode(),"text/html; charset=utf-8")
        if p.path=="/api/status": return self.j(200,{"service":"StoryDrop","mode":"public_api","provider":"GetInSaver"})
        now=time.monotonic()
        with lock:
            for k,v in list(cache.items()):
                if v[1]<now: cache.pop(k,None)
            for k,v in list(last.items()):
                if now-v>60: last.pop(k,None)
        if p.path=="/api/stories":
            name=q.get("username",[""])[0].strip().removeprefix("@")
            if not re.fullmatch(r"[a-zA-Z0-9._]{1,30}",name): return self.j(400,{"error":"اسم المستخدم غير صالح"})
            ip=self.client_address[0]
            with lock:
                if now-last.get(ip,-100)<5: return self.j(429,{"error":"حاول بعد قليل"})
                last[ip]=now
            if not slots.acquire(False): return self.j(429,{"error":"الخادم مشغول، حاول بعد قليل"})
            f=workers.submit(stories,name)
            f.add_done_callback(lambda _:slots.release())
            try: code,result=f.result(timeout=120)
            except Exception as e:
                print("Instagram request failed:",type(e).__name__,flush=True)
                return self.j(502,{"error":"تعذر الاتصال بخدمة الستوري الخارجية"})
            return self.j(code,result)
        if p.path.startswith("/api/media/"):
            with lock: item=cache.get(p.path.rsplit("/",1)[-1])
            if not item: return self.j(404,{"error":"انتهت صلاحية الرابط"})
            try:
                with opener.open(item[0],timeout=20) as r:
                    mime=r.headers.get_content_type()
                    exts={"image/jpeg":"jpg","image/png":"png","image/webp":"webp","video/mp4":"mp4"}
                    if mime not in exts: return self.j(502,{"error":"وسائط غير مدعومة"})
                    maxsize=25*1024*1024
                    if int(r.headers.get("Content-Length","0"))>maxsize: return self.j(413,{"error":"الملف كبير"})
                    b=r.read(maxsize+1)
                    if len(b)>maxsize: return self.j(413,{"error":"الملف كبير"})
            except Exception: return self.j(502,{"error":"تعذر جلب الوسائط"})
            self.send_response(200);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(b)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
            if "download" in q or p.query=="download=1": self.send_header("Content-Disposition",'attachment; filename="story.'+exts[mime]+'"')
            self.end_headers();self.wfile.write(b);return
        self.j(404,{"error":"غير موجود"})
if __name__=="__main__":
    threading.Thread(target=startup_probe,daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","10000"))),Handler).serve_forever()
