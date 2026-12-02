import os, json, re, time, threading, uuid, urllib.request, urllib.parse, urllib.error, tempfile, shutil
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor, TimeoutError

PAGE = """<!doctype html><html lang="ar" dir="rtl"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>StoryDrop</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f6fa;color:#181925;font:16px system-ui,sans-serif}main{max-width:820px;margin:auto;padding:24px}header{display:flex;justify-content:space-between;align-items:center;direction:ltr;font-weight:850;font-size:24px}small{font-size:12px;color:#737386}section.hero{text-align:center;padding:50px 0 18px}h1{font-size:clamp(32px,6vw,50px);line-height:1.25;margin:14px 0}p{color:#626477;line-height:1.8}.eyebrow{color:#6945d7;font-size:12px;font-weight:bold}.panel{padding:22px;background:white;border:1px solid #e6e6ef;border-radius:23px;box-shadow:0 14px 45px #24204d0b}label{display:block;margin-bottom:10px;font-weight:bold;font-size:14px}form{display:flex;gap:10px}input{flex:1;min-width:0;direction:ltr;padding:15px;border:1px solid #dddde8;border-radius:12px;font:inherit;background:#f5f5f9}button,a.download{background:#6945d7;color:white;border:0;border-radius:12px;padding:15px 20px;font:inherit;font-weight:bold;text-decoration:none;text-align:center}button:disabled{opacity:.6}#status{text-align:center;margin:22px 0;color:#626477}#results{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}article{padding:10px;border:1px solid #e6e6ef;background:white;border-radius:16px}img,video{width:100%;aspect-ratio:9/16;object-fit:contain;background:#eee;border-radius:10px;display:block}a.download{display:block;margin-top:8px}footer{text-align:center;color:#898b99;margin-top:40px;font-size:12px}@media(max-width:520px){main{padding:18px}form{flex-direction:column}}
#results{margin-top:16px}#info{margin-bottom:18px}details{margin-top:12px}summary{cursor:pointer;font-weight:bold;font-size:14px}pre{white-space:pre-wrap;overflow-wrap:anywhere;direction:ltr;text-align:left;font-size:12px;color:#626477;background:#f5f5f9;padding:12px;border-radius:10px}.item-title{font-size:14px;font-weight:bold;margin:4px 0 10px}.unavailable{min-height:120px;display:grid;place-items:center;background:#f5f5f9;border-radius:10px;padding:10px;text-align:center;color:#626477}
</style><main><header>storydrop.<small>أداة تعليمية</small></header><section class="hero"><div class="eyebrow">INSTAGRAM STORY DOWNLOADER</div><h1>الستوري اللي بدك إياها<br>بمكان واحد.</h1><p>استعرض الستوري العامة واحفظ المحتوى المسموح لك باستخدامه.</p></section><section class="panel"><label for="name">اسم مستخدم إنستغرام</label><form><input id="name" placeholder="@username" autocomplete="off" autocapitalize="none" maxlength="31" required><button>عرض الستوري</button></form><p><small>للمحتوى الخاص بك أو الذي لديك إذن بحفظه. الحسابات الخاصة غير مدعومة. نعرض كل النتائج المتاحة ضمن حد الخدمة والرصيد.</small></p></section><div id="status" role="status"></div><section id="info" hidden class="panel"></section><div id="results"></div><footer>StoryDrop · مشروع تعليمي مستقل</footer></main><script>
const form=document.querySelector('form'),btn=form.querySelector('button'),status=document.querySelector('#status'),results=document.querySelector('#results'),info=document.querySelector('#info');
function details(parent,label,data){const d=document.createElement('details'),s=document.createElement('summary'),p=document.createElement('pre');s.textContent=label;p.textContent=JSON.stringify(data,null,2);d.append(s,p);parent.append(d)}
form.onsubmit=async e=>{e.preventDefault();results.replaceChildren();info.replaceChildren();info.hidden=true;btn.disabled=true;status.textContent='جاري جلب جميع الستوري المتاحة…';try{
const name=document.querySelector('#name').value.trim().replace(/^@/,'');let r=await fetch('/api/stories?username='+encodeURIComponent(name));let d=await r.json();if(!r.ok)throw Error(d.error);
status.textContent='النتائج: '+d.items.length+' | جاهزة للتحميل: '+d.items.filter(i=>i.available).length;
info.hidden=false;const h=document.createElement('strong');h.textContent='@'+d.username;const p=document.createElement('p');p.textContent='الصور: '+d.items.filter(i=>i.type==='image').length+' · الفيديوهات: '+d.items.filter(i=>i.type==='video').length+' · الرصيد المستهلك للطلب: '+(d.api.credits_used??'غير متاح');info.append(h,p);
if(d.limit_reached){const w=document.createElement('p');w.textContent='وصل الطلب إلى الحد المتاح ('+d.request_limit+'). قد تكون هناك ستوريات إضافية.';info.append(w)}
details(info,'بيانات استجابة API',d.api);
d.items.forEach((i,index)=>{let c=document.createElement('article'),h=document.createElement('div');h.className='item-title';h.textContent=(index+1)+' / '+d.items.length+' · '+(i.type==='video'?'فيديو':i.type==='image'?'صورة':i.type);c.append(h);
if(i.available){let m=document.createElement(i.type==='video'?'video':'img');m.src=i.preview;if(i.type==='video'){m.controls=true;m.playsInline=true;m.preload='none'}else{m.loading='lazy';m.alt='Story '+(index+1)}m.onerror=()=>{h.textContent+=' · تعذر تشغيل المعاينة'};let a=document.createElement('a');a.className='download';a.href=i.download;a.textContent='تحميل ↓';c.append(m,a)}
else{let w=document.createElement('div');w.className='unavailable';w.textContent=i.error||'الوسائط غير متاحة';c.append(w)}
details(c,'بيانات الستوري',i.metadata);results.append(c)})}catch(e){status.textContent=e.message}finally{btn.disabled=false}};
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
MEDIA_LIMIT=32*1024*1024
CACHE_LIMIT=768*1024*1024
MEDIA_DIR=tempfile.mkdtemp(prefix="storydrop-")
def fetch_media(url,kind):
    for _ in range(6):
        if not valid_url(url): raise ValueError("Unapproved media host")
        req=urllib.request.Request(url,headers={"User-Agent":"StoryDrop/1.0","Accept":"video/mp4,image/*,application/octet-stream;q=0.9,*/*;q=0.1"})
        try:
            response=opener.open(req,timeout=25)
        except urllib.error.HTTPError as e:
            print("GIS_MEDIA_HTTP",e.code,"host",urllib.parse.urlsplit(url).hostname,"mime",e.headers.get_content_type(),flush=True)
            if e.code in (301,302,303,307,308) and e.headers.get("Location"):
                url=urllib.parse.urljoin(url,e.headers["Location"])
                e.close()
                continue
            e.close()
            raise
        with response as res:
            if int(res.headers.get("Content-Length","0"))>MEDIA_LIMIT: raise ValueError("Media too large")
            mime=res.headers.get_content_type()
            b=res.read(MEDIA_LIMIT+1)
            if len(b)>MEDIA_LIMIT: raise ValueError("Media too large")
            if len(b)>=12 and b[4:8]==b"ftyp": mime="video/mp4"
            elif b.startswith(b"\xff\xd8\xff"): mime="image/jpeg"
            elif b.startswith(b"\x89PNG\r\n\x1a\n"): mime="image/png"
            elif b[:4]==b"RIFF" and b[8:12]==b"WEBP": mime="image/webp"
            else: raise ValueError("Unrecognized media bytes: "+mime)
            if (kind=="video")!=(mime=="video/mp4"): raise ValueError("Unexpected media type")
            print("GIS_MEDIA_OK",res.status,mime,len(b),flush=True)
            return b,mime
    raise ValueError("Too many redirects")
def store_media(b,mime):
    token=uuid.uuid4().hex
    path=os.path.join(MEDIA_DIR,token)
    with lock:
        used=sum(v[3] for v in cache.values())
        if used+len(b)>CACHE_LIMIT: raise ValueError("Temporary storage full")
        with open(path,"wb") as out: out.write(b)
        cache[token]=(path,time.monotonic()+600,mime,len(b))
    return token
def public_metadata(value):
    # Preserve provider fields except secrets and signed delivery URLs.
    if isinstance(value,dict):
        return {str(k):public_metadata(v) for k,v in value.items()
                if not re.search(r"token|secret|password|authorization|api.?key|cookie",str(k),re.I)
                and (not re.search(r"url|link",str(k),re.I) or k=="source_url")}
    if isinstance(value,list): return [public_metadata(v) for v in value]
    return value
def resolve_available(name,maximum):
    # Provider reserves 2 credits for each requested item. A 402 does not charge.
    for limit in range(maximum,0,-1):
        try: return provider_payload(name,limit),limit
        except urllib.error.HTTPError as e:
            if e.code!=402 or limit==1: raise
            e.close()
    raise ValueError("No credits")
def provider_payload(name, maximum):
    key=os.getenv("GIS_KEY","").strip()
    if not key: raise RuntimeError("Missing provider key")
    req=urllib.request.Request("https://developers.getinsaver.com/v1/resolve",
        data=json.dumps({"service":"instagram-story","url":"https://www.instagram.com/stories/"+name+"/","max_results":maximum}).encode(),
        headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json","User-Agent":"StoryDrop/1.0"},
        method="POST")
    with opener.open(req,timeout=130) as response:
        raw=response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024: raise ValueError("Oversize response")
        return json.loads(raw)
def stories(name, maximum=20):
    name=name.lower()
    with lock:
        found=lookup_cache.get(name)
        if found and found[0]>time.monotonic() and all(not i["available"] or i["preview"].rsplit("/",1)[-1] in cache for i in found[1]["items"]): return 200,found[1]
    try:
        data,limit=resolve_available(name,min(20,maximum))
        if data.get("ok") is not True or data.get("service")!="instagram-story" or not isinstance(data.get("items"),list):
            raise ValueError("Invalid response schema")
        rows=data["items"]
        print("GIS_RESULT",len(rows),"credits",data.get("credits_used"),"request_limit",limit,flush=True)
        def make_item(pair):
            index,row=pair
            row=row if isinstance(row,dict) else {"value":row}
            kind=str(row.get("type","unknown"))
            url=row.get("url")
            item={"index":index+1,"type":kind,"metadata":public_metadata(row),"available":False}
            if kind not in ("image","video") or not isinstance(url,str) or not valid_url(url):
                item["error"]="رابط الوسائط غير مدعوم"
                return item
            try:
                b,mime=fetch_media(url,kind)
                token=store_media(b,mime)
                item.update({"available":True,"preview":"/api/media/"+token,"download":"/api/media/"+token+"?download=1","size_bytes":len(b),"mime":mime})
            except Exception as e:
                print("GIS_MEDIA_FAIL",index+1,type(e).__name__,flush=True)
                item["error"]="تعذر جلب ملف الوسائط"
            return item
        with ThreadPoolExecutor(max_workers=3) as pool:
            items=list(pool.map(make_item,enumerate(rows)))
        metadata=public_metadata({k:v for k,v in data.items() if k!="items"})
        result={"username":name,"items":items,"api":metadata,"request_limit":limit,"limit_reached":len(rows)>=limit}
        print("GIS_ALL_CHECK",len(rows),"ready",sum(i["available"] for i in items),"limit",limit,flush=True)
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
        messages={400:"تعذر قبول رابط الحساب",401:"مفتاح الخدمة غير صالح أو غير مفعل",402:"الرصيد المتبقي لا يكفي لجلب أي ستوري",403:"رفضت الخدمة الطلب",422:"لا توجد ستوري عامة متاحة أو تعذر الوصول للحساب",429:"خدمة الستوري مشغولة حالياً"}
        return (e.code if e.code in messages else 502),{"error":messages.get(e.code,"خدمة جلب الستوري غير متاحة")}
    except Exception as e:
        print("GIS_ERROR",type(e).__name__,flush=True)
        return 502,{"error":"تعذر الاتصال بخدمة الستوري"}
def startup_probe():
    # No paid lookup on restart; deterministic range/metadata smoke checks only.
    print("STORYDROP_ALL_ENABLED max_results=20",flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
opener=urllib.request.build_opener(NoRedirect())
class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, mime):
        self.send_response(code);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff");self.end_headers();self.wfile.write(body)
    def j(self,code,data):
        self.send(code,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_HEAD(self):
        if urllib.parse.urlsplit(self.path).path.startswith("/api/media/"): return self.do_GET()
        self.send_response(200 if self.path=="/" else 404);self.end_headers()
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path)
        q=urllib.parse.parse_qs(p.query)
        if p.path=="/": return self.send(200,PAGE.encode(),"text/html; charset=utf-8")
        if p.path=="/api/status": return self.j(200,{"service":"StoryDrop","mode":"public_api","provider":"GetInSaver"})
        now=time.monotonic()
        with lock:
            for k,v in list(cache.items()):
                if v[1]<now:
                    cache.pop(k,None)
                    try: os.unlink(v[0])
                    except OSError: pass
            for k,v in list(lookup_cache.items()):
                if v[0]<now: lookup_cache.pop(k,None)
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
            try: code,result=f.result(timeout=240)
            except Exception as e:
                print("Instagram request failed:",type(e).__name__,flush=True)
                return self.j(502,{"error":"تعذر الاتصال بخدمة الستوري الخارجية"})
            return self.j(code,result)
        if p.path.startswith("/api/media/"):
            with lock: item=cache.get(p.path.rsplit("/",1)[-1])
            if not item: return self.j(404,{"error":"انتهت صلاحية الرابط"})
            path,expires,mime,size=item
            exts={"image/jpeg":"jpg","image/png":"png","image/webp":"webp","video/mp4":"mp4"}
            start,end=0,size-1
            status=200
            range_header=self.headers.get("Range")
            if range_header:
                m=re.fullmatch(r"bytes=(\d*)-(\d*)",range_header.strip())
                if m and (m.group(1) or m.group(2)):
                    if m.group(1):
                        start=int(m.group(1));end=min(size-1,int(m.group(2))) if m.group(2) else size-1
                    else:
                        start=max(0,size-int(m.group(2)))
                    if start<=end and start<size: status=206
                    else: m=None
                if not m or status!=206:
                    self.send_response(416);self.send_header("Content-Range",f"bytes */{size}");self.send_header("Content-Length","0");self.end_headers();return
            self.send_response(status)
            self.send_header("Content-Type",mime)
            self.send_header("Content-Length",str(end-start+1))
            self.send_header("Accept-Ranges","bytes")
            if status==206: self.send_header("Content-Range",f"bytes {start}-{end}/{size}")
            self.send_header("Cache-Control","private, max-age=60")
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Content-Disposition",('attachment' if "download" in q else 'inline')+'; filename="story.'+exts[mime]+'"')
            self.end_headers()
            if self.command!="HEAD":
                try:
                    with open(path,"rb") as f:
                        f.seek(start)
                        remaining=end-start+1
                        while remaining:
                            chunk=f.read(min(65536,remaining))
                            if not chunk: break
                            self.wfile.write(chunk)
                            remaining-=len(chunk)
                except (OSError,BrokenPipeError,ConnectionResetError): pass
            return
        self.j(404,{"error":"غير موجود"})
if __name__=="__main__":
    threading.Thread(target=startup_probe,daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",int(os.getenv("PORT","10000"))),Handler).serve_forever()
