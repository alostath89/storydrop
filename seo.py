"""Server-rendered public guides and crawler controls. No paid lookups here."""
import os, json
from html import escape
from urllib.parse import urlsplit
from xml.sax.saxutils import escape as xml_escape

SITE_NAME="StoryDrop"
def origin():
    raw=os.getenv("PUBLIC_ORIGIN") or os.getenv("RENDER_EXTERNAL_URL") or "https://storydrop-v2-preview.onrender.com"
    u=urlsplit(raw)
    if u.scheme!="https" or not u.hostname or u.username or u.password or u.path not in ("","/") or u.query or u.fragment:
        raise ValueError("PUBLIC_ORIGIN must be an HTTPS origin")
    return "https://"+u.netloc
def index_enabled():
    # Explicit release switch; never index an unfinished preview.
    return os.getenv("SEO_INDEX_ENABLED","").lower()=="true" and "-preview." not in origin()

# Each page addresses a different supported workflow and its limitations.
SERVICES={
 "/instagram-story":("Instagram","تحميل ستوري إنستغرام","حفظ صور وفيديوهات الستوري العامة باستخدام اسم الحساب أو رابط الستوري.","افتح الحساب العام وانسخ اسم المستخدم، أو انسخ رابط الستوري مباشرة.","@username","قد تنتهي الستوري بعد 24 ساعة أو تُحذف قبل ذلك. لا يمكن استعادة الستوري المنتهية أو الدخول إلى حساب خاص.","Instagram story downloader"),
 "/instagram-reels":("Instagram","تحميل ريلز إنستغرام","حفظ فيديو ريلز عام باستخدام رابط الفيديو نفسه.","افتح الريلز، اضغط مشاركة ثم نسخ الرابط؛ لا تستخدم رابط الحساب بدلاً من رابط الريلز.","instagram.com/reel/ABC123/","تختلف جودة الفيديو حسب الملف المتاح من المصدر. لا نضمن نسخ الصوت أو جودة معينة.","Instagram Reels downloader"),
 "/instagram-post":("Instagram","تحميل صور وفيديوهات إنستغرام","استخدام رابط منشور عام لمعاينة الصور والفيديوهات المتاحة، بما فيها المنشورات المتعددة.","افتح المنشور المطلوب واضغط مشاركة ثم نسخ الرابط.","instagram.com/p/ABC123/","قد يحتوي المنشور على أكثر من ملف؛ تظهر الملفات التي تمكنت الخدمة من جلبها فقط.","Instagram post downloader"),
 "/instagram-highlight":("Instagram","تحميل هايلايت إنستغرام","حفظ الوسائط المتاحة من هايلايت عام عبر رابط المجموعة.","افتح الهايلايت وانسخ رابطه من المتصفح؛ استخدم رابط المجموعة وليس اسم الحساب.","instagram.com/stories/highlights/123456789/","قد تتضمن المجموعة ملفات متعددة. لا يدعم الموقع الهايلايت الخاص أو المحذوف.","Instagram highlights downloader"),
 "/tiktok":("TikTok","تحميل فيديو تيك توك","حفظ الفيديو العام عبر رابط صفحة الفيديو الكامل.","من زر المشاركة اختر نسخ الرابط. إذا كان مختصراً افتحه في المتصفح وانسخ عنوان الفيديو الكامل.","tiktok.com/@username/video/123456789","لا نضمن إزالة العلامة المائية أو توفر جميع أنواع المنشورات.","TikTok video downloader"),
 "/twitter":("X","تحميل فيديو وصور X (تويتر)","استخدام رابط منشور عام في X أو تويتر لمعاينة الوسائط المتاحة.","افتح المنشور الذي يحتوي على الوسائط، ثم اضغط مشاركة وانسخ الرابط.","x.com/username/status/123456789","المنشورات المحمية والمحذوفة وغير المتاحة لا يمكن جلبها.","X / Twitter media downloader"),
 "/pinterest":("Pinterest","تحميل صور وفيديوهات Pinterest","استخدام رابط Pin عام للحصول على الوسائط المتاحة.","افتح الـ Pin ثم اختر مشاركة ونسخ الرابط. يدعم نموذج الإدخال رابط Pin أو pin.it.","pinterest.com/pin/123456789/","قد يشير Pin إلى موقع خارجي؛ لا نضمن استخراج وسائط من أي موقع خارجي.","Pinterest media downloader"),
 "/telegram":("Telegram","تحميل وسائط تليجرام العامة","استخدام رابط رسالة في قناة عامة على تليجرام.","افتح الرسالة داخل القناة العامة، واضغط مطولاً أو استخدم القائمة لنسخ رابطها.","t.me/channel/123","روابط الدعوات والمحادثات والقنوات الخاصة غير مدعومة.","Telegram public media downloader"),
}
POLICIES={
 "/about":("عن StoryDrop","StoryDrop مشروع مستقل لتسهيل معاينة وحفظ الوسائط العامة التي يملك المستخدم حق حفظها. يعمل من المتصفح، ولا يتطلب تسجيل دخول إلى حساب التواصل الاجتماعي. ليس تابعاً للمنصات المذكورة ولا يدعي اعتمادها له. توفر الخدمة يعتمد على المصدر ومزود الوسائط."),
 "/privacy":("الخصوصية","ترسل الأداة الرابط أو اسم المستخدم إلى الخادم ومزود جلب الوسائط لمعالجة الطلب. يستخدم الموقع Cloudflare Turnstile للتحقق الأمني، وقد تعالج الخدمة بيانات اتصال وفق سياسة Cloudflare. يحتفظ الخادم بالملفات مؤقتاً لتقديم المعاينة والتحميل، ويستخدم بيانات الاتصال لتحديد معدل الطلبات. يُحفظ اختيار الثيم في المتصفح. لا تستخدم الأداة كلمة مرور حسابك في المنصة. قد تحتفظ الاستضافة بسجلات تشغيل منفصلة."),
 "/terms":("شروط الاستخدام","استخدم StoryDrop فقط لحفظ محتوى تملكه أو لديك إذن بحفظه أو يسمح القانون وشروط المصدر بحفظه. لا تستخدم الأداة للوصول إلى حسابات خاصة أو تجاوز القيود أو إعادة نشر محتوى دون إذن. لا تضمن الخدمة توفر الوسائط أو جودتها، وقد تتوقف مؤقتاً عند بلوغ حدود التشغيل."),
}
ROUTES=("/",*SERVICES.keys(),*POLICIES.keys(),"/en")
def robots():
    if not index_enabled():
        return "User-agent: *\nAllow: /\nDisallow: /api/\n"
    return "User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: "+origin()+"/sitemap.xml\n"
def sitemap():
    urls=ROUTES if index_enabled() else ()
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join("<url><loc>"+xml_escape(origin()+p)+"</loc></url>" for p in urls)+"</urlset>"
def metadata(path,title,description,lang="ar"):
    url=origin()+path
    tags=f'<title>{escape(title)}</title><meta name="description" content="{escape(description,quote=True)}"><link rel="canonical" href="{escape(url,quote=True)}">'
    tags+=f'<meta name="robots" content="{"index,follow,max-snippet:-1" if index_enabled() else "noindex,follow"}">'
    tags+=f'<meta property="og:type" content="website"><meta property="og:site_name" content="StoryDrop"><meta property="og:title" content="{escape(title,quote=True)}"><meta property="og:description" content="{escape(description,quote=True)}"><meta property="og:url" content="{escape(url,quote=True)}"><meta name="twitter:card" content="summary">'
    if path in ("/","/en"):
        tags+=f'<link rel="alternate" hreflang="ar" href="{origin()}/"><link rel="alternate" hreflang="en" href="{origin()}/en"><link rel="alternate" hreflang="x-default" href="{origin()}/">'
    data={"@context":"https://schema.org","@type":"WebSite" if path=="/" else "WebPage","name":title,"url":url,"description":description,"inLanguage":lang}
    tags+='<script type="application/ld+json">'+json.dumps(data,ensure_ascii=False).replace("<","\\u003c")+'</script>'
    return tags
def nav():
    return '<nav class="seo-nav" aria-label="خدمات StoryDrop"><h2>أدوات حفظ المحتوى</h2><div class="seo-links">'+''.join(f'<a href="{p}">{escape(v[1])}</a>' for p,v in SERVICES.items())+'</div><div class="seo-secondary"><a href="/">الرئيسية</a><a href="/about">عن الموقع</a><a href="/privacy">الخصوصية</a><a href="/terms">شروط الاستخدام</a><a href="/en" lang="en">English</a></div></nav>'
STYLE=""".seo-section,.seo-nav{max-width:740px;margin:22px auto;padding:20px;border:1px solid var(--line);border-radius:18px;background:var(--panel);line-height:1.8}.seo-section h2,.seo-nav h2{font-size:17px;margin:0 0 10px;color:var(--ink)}.seo-section p,.seo-section li{font-size:14px;color:var(--muted)}.seo-section code{overflow-wrap:anywhere;direction:ltr;display:inline-block}.seo-links{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.seo-links a,.seo-secondary a{color:var(--ink);text-decoration:none;font-size:13px;padding:9px;border:1px solid var(--line);border-radius:9px}.seo-links a:hover,.seo-secondary a:hover{text-decoration:underline}.seo-secondary{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}.seo-section a{color:var(--violet)}@media(max-width:400px){.seo-links{grid-template-columns:1fr}}"""
HOME_DESC="StoryDrop أداة لحفظ الوسائط العامة من إنستغرام وتيك توك وX وPinterest وتليجرام، مع معاينة المحتوى والتحقق الأمني. استخدمها للمحتوى المسموح لك بحفظه."
def render(page,path):
    if path not in ROUTES: return None
    if path in POLICIES or path=="/en":
        if path=="/en":
            title="StoryDrop | Public social media downloader"
            desc="Browser-based public media saving tool for Instagram, TikTok, X, Pinterest and Telegram. Availability depends on source access and service limits."
            body='<h1>StoryDrop: public media downloader</h1><p>'+desc+'</p><h2>How to use StoryDrop</h2><ol><li>Copy the public media link (or Instagram username for stories).</li><li>Open the Arabic-language tool, paste the link and complete the human verification.</li><li>Preview and save available files.</li></ol><p>Only save content you own or have permission to download. Private, deleted and expired content is not supported. Download availability and quality may vary. The tool is independent of the social platforms.</p><p><a href="/" lang="ar">Open the download tool (Arabic)</a></p><h2>Service guides (Arabic)</h2><ul>'+''.join(f'<li><a href="{p}">{escape(v[6])}</a></li>' for p,v in SERVICES.items())+'</ul><p><a href="/privacy">Privacy (Arabic)</a> · <a href="/terms">Terms (Arabic)</a></p>'
            lang, direction="en","ltr"
        else:
            label,desc=POLICIES[path];title=label+" | StoryDrop";body=f'<h1>{escape(label)}</h1><p>{escape(desc)}</p><p><a href="/">العودة إلى أداة StoryDrop</a></p>';lang,direction="ar","rtl"
        return f'<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">{metadata(path,title,desc,lang)}<style>body{{font:16px/1.8 system-ui,sans-serif;background:#f7f7fb;color:#20202b;max-width:760px;margin:auto;padding:24px}}a{{color:#5942ad}}h1{{line-height:1.3}}</style></head><body><main>{body}</main></body></html>'
    title="تحميل ستوري وريلز وفيديوهات التواصل | StoryDrop"
    desc=HOME_DESC
    section='<section class="seo-section"><h2>ما هو StoryDrop؟</h2><p>'+escape(desc)+'</p><p>اختر الخدمة أو الصق الرابط لتحديد المنصة. أكمل التحقق الأمني ثم عاين الملفات المتاحة. لا يتطلب إدخال كلمة مرور حساب التواصل. الحسابات الخاصة والمحتوى المحذوف غير مدعومين؛ قد يتعذر الجلب مؤقتاً بسبب حدود الخدمة.</p></section>'
    if path in SERVICES:
        platform,label,desc,step,example,limit,en=SERVICES[path]
        title=label+" | StoryDrop"
        section=f'<section class="seo-section"><h2>طريقة {escape(label)}</h2><p>{escape(desc)}</p><ol><li>{escape(step)}</li><li>الصق الرابط في خانة البحث وأكمل التحقق الأمني.</li><li>عاين الملفات المتاحة واختر التحميل.</li></ol><p>صيغة الرابط: <code>{escape(example)}</code></p><h2>ما الذي يجب معرفته؟</h2><p>{escape(limit)} احفظ فقط المحتوى الذي لديك حق حفظه.</p></section>'
        # Keep the real interactive tool; serve the service-specific heading and initial selection in HTML.
        import re
        page=re.sub(r'<h1>.*?</h1>',lambda m:f'<h1>{escape(label)}<span>StoryDrop</span></h1>',page,count=1)
        page=re.sub(r'(<section class="hero">.*?</h1>)<p>.*?</p>',lambda m:m.group(1)+'<p>'+escape(desc)+'</p>',page,count=1,flags=re.S)
        page=page.replace("selectPlatform('Instagram');","selectPlatform("+json.dumps(platform)+");",1)
    import re
    page=re.sub(r'<title>.*?</title>',lambda m:metadata(path,title,desc),page,count=1)
    page=page.replace("</style>",STYLE+"</style>",1)
    page=page.replace("<footer>",section+nav()+"<footer>",1)
    return page
