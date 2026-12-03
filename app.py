import os, json, re, time, threading, uuid, urllib.request, urllib.parse, urllib.error, tempfile, shutil, subprocess
import ipaddress
import seo
import i18n
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor, TimeoutError

PAGE = r"""<!doctype html>
<html lang="ar" dir="rtl" data-theme="dark">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#0b0c14"><title>StoryDrop — الستوري بين إيديك</title>
<style>
:root{color-scheme:dark;--bg:#0b0c14;--panel:#141521;--ink:#f5f5fb;--muted:#a2a5b7;--line:rgba(255,255,255,.10);--violet:#a98bff;--aqua:#64e6db;--pink:#f39bcf}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;min-height:100vh;background:radial-gradient(ellipse at 50% -5%,#25203c 0,transparent 46%),var(--bg);color:var(--ink);font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;overflow-x:hidden}button,input,a{font:inherit}button,a{-webkit-tap-highlight-color:transparent}button{cursor:pointer}button:disabled{cursor:wait}button:focus-visible,a:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--aqua);outline-offset:4px}[hidden]{display:none!important}
.bg-grid{position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(#ffffff06 1px,transparent 1px),linear-gradient(90deg,#ffffff06 1px,transparent 1px);background-size:64px 64px;mask-image:linear-gradient(#000,transparent 70%);z-index:-1}
main{width:min(1060px,100%);margin:auto;padding:0 28px 28px}header{direction:ltr;display:flex;justify-content:space-between;align-items:center;padding:26px 0;border-bottom:1px solid var(--line)}.brand{display:flex;align-items:center;gap:10px;color:var(--ink);font-size:23px;font-weight:850;letter-spacing:-1.5px}.brand-mark{width:38px;height:38px;border-radius:13px;background:linear-gradient(145deg,#b8a0ff,#7357e7 65%,#5442b3);display:grid;place-items:center;box-shadow:0 7px 24px #9c78ff38}.brand-mark svg{width:24px;height:24px}.brand em{font-style:normal;color:#a78dff}.header-label{direction:rtl;color:var(--muted);font-size:12px;display:flex;align-items:center;gap:8px}.header-label b{width:7px;height:7px;border-radius:50%;background:var(--aqua);box-shadow:0 0 12px #64e6db55}
.hero{position:relative;text-align:center;padding:70px 0 34px;isolation:isolate}.halo{position:absolute;z-index:-1;inset:10px 8% -30px;border-radius:50%;background:radial-gradient(ellipse,#9767fa22,transparent 67%);filter:blur(18px);animation:ambient 9s ease-in-out infinite alternate}.kicker{display:inline-flex;align-items:center;gap:8px;font-size:10px;letter-spacing:2.4px;font-weight:750;color:#c7b6ff;direction:ltr;border:1px solid #b2a1ff38;border-radius:99px;padding:8px 15px;background:#a98bff0b}.kicker i{width:6px;height:6px;border-radius:50%;background:#b8a0ff;box-shadow:0 0 12px #a98bff}.hero h1{font-size:clamp(43px,7vw,76px);line-height:1.18;letter-spacing:-.045em;margin:23px 0 15px;font-weight:900}.hero h1 span{display:block;color:#b99dff;background:linear-gradient(100deg,#a78bfa,#d5bcff 45%,#77e6db);background-clip:text;-webkit-background-clip:text;-webkit-text-fill-color:transparent}.hero p{max-width:550px;margin:0 auto;color:var(--muted);font-size:15px;line-height:1.9}
.panel{border:1px solid var(--line);background:linear-gradient(150deg,#1b1c2ad9,#11121de8);border-radius:25px;padding:23px;box-shadow:0 24px 65px #0003}.search{max-width:740px;margin:auto;position:relative;box-shadow:0 20px 70px #0004,0 0 60px #8f72ff0b}.search label{font-size:13px;font-weight:700;display:block;margin:0 2px 12px}.search form{display:flex;gap:10px;align-items:stretch}.input-wrap{position:relative;flex:1;min-width:0}.input-wrap svg{position:absolute;left:15px;top:50%;transform:translateY(-50%);color:#888ca5;width:21px;height:21px;pointer-events:none}input{width:100%;min-width:0;height:60px;padding:0 16px 0 48px;border:1px solid #fff1;border-radius:15px;background:#0c0d17;color:var(--ink);direction:ltr;text-align:left;font-size:17px;transition:border .2s,box-shadow .2s}input::placeholder{color:#686d86}input:focus{border-color:#a98bff88;box-shadow:0 0 0 4px #a98bff14;outline:none}.cta{min-height:60px;border:0;border-radius:15px;padding:0 24px;display:flex;justify-content:center;align-items:center;gap:12px;font-weight:800;background:linear-gradient(112deg,#c4aaff,#9774f8 65%,#8e7cf7);color:#171124;box-shadow:0 8px 28px #9a72ff35;position:relative;overflow:hidden;transition:transform .2s,box-shadow .2s;white-space:nowrap}.cta svg{width:20px;height:20px}.cta:before{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 28%,#fff6 49%,transparent 70%);transform:translateX(-120%);animation:button-glint 7s infinite}.cta:hover:not(:disabled){transform:translateY(-2px);box-shadow:0 12px 36px #9a72ff55}.cta:active:not(:disabled){transform:scale(.97)}.cta:disabled{opacity:.75}.hint{color:#9295ac;font-size:11px;line-height:1.8;margin:14px 3px 0}.feature-line{display:flex;justify-content:center;gap:18px;flex-wrap:wrap;margin:20px auto 0;color:#b5b6c6;font-size:12px}.feature-line span{display:flex;align-items:center;gap:6px}.feature-line svg{width:15px;height:15px;color:var(--aqua)}
/* Cinematic, indeterminate scan; no invented percentages. */
.loader{isolation:isolate;position:relative;overflow:hidden;max-width:740px;margin:25px auto 0;border:1px solid #b39aff36;border-radius:30px;background:radial-gradient(ellipse at 50% 28%,#33234c,#151323 55%,#10111b 90%);box-shadow:0 25px 90px #0006,0 0 45px #9579ff16;text-align:center;animation:appear .4s ease both;scroll-margin-top:15px}.loader:before{content:"";position:absolute;inset:0;z-index:-1;background:repeating-linear-gradient(0deg,transparent 0 4px,#ffffff04 5px 6px);mask-image:linear-gradient(transparent,#000 20%,#000 70%,transparent)}.loader-top{padding:17px 21px 0;display:flex;justify-content:space-between;align-items:center;direction:ltr;color:#a8a5bc;font-size:10px;letter-spacing:1px}.live{color:#a5f3e7;display:flex;align-items:center;gap:7px;font-weight:750}.live i{width:7px;height:7px;border-radius:50%;background:var(--aqua);animation:blink 1.5s ease-in-out infinite}.elapsed{font-variant-numeric:tabular-nums;color:#d6d1e5}.stage{position:relative;height:clamp(250px,49vw,330px);overflow:hidden;direction:ltr;perspective:800px}.particles{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.ring{position:absolute;top:50%;left:50%;border:1px solid #b7a0ff22;width:220px;height:220px;border-radius:50%;transform:translate(-50%,-50%)}.ring.r1{width:265px;height:265px;border-style:dashed;animation:rotate 28s linear infinite}.ring.r2{width:192px;height:192px;border-color:#ab8dff50;box-shadow:inset 0 0 20px #a98bff15,0 0 24px #a98bff12}.ring.r3{width:145px;height:145px;border-color:#7ce8d524}.ring.scan{width:220px;height:220px;border:0;background:conic-gradient(from 0deg,transparent 0 68%,#b99aff05 74%,#b99aff25 95%,#b99aff85 100%);mask-image:radial-gradient(transparent 58%,#000 59% 70%,transparent 71%);animation:rotate 2.8s linear infinite;filter:drop-shadow(0 0 12px #ba9cff)}.ring.dot-ring{width:242px;height:242px;border:0;animation:rotate 5s linear infinite}.dot-ring:before,.dot-ring:after{content:"";position:absolute;width:8px;height:8px;background:#74f3de;border-radius:50%;box-shadow:0 0 16px #74f3de;top:15%;left:15%}.dot-ring:after{left:85%;top:85%;background:#f6a6dd;box-shadow:0 0 16px #f6a6dd}
.scanner{width:100px;height:100px;position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);display:grid;place-items:center;border-radius:30px;background:linear-gradient(145deg,#29203f,#171a2b);border:1px solid #bf9dff70;box-shadow:0 0 40px #ad81ff33,inset 0 0 25px #b997ff12;animation:core 2.8s ease-in-out infinite}.scanner svg{width:55px;height:55px;color:#e2d4ff;filter:drop-shadow(0 0 8px #c6b0ff70)}.scanner:after{content:"";position:absolute;inset:12px;border:1px solid #ffffff0a;border-radius:21px}.scanline{position:absolute;width:82px;left:9px;top:12px;height:2px;background:linear-gradient(90deg,transparent,#7ce8d5,transparent);box-shadow:0 0 14px #7ce8d5;animation:sweep 2s ease-in-out infinite}.frame{position:absolute;top:50%;left:50%;width:49px;height:78px;border-radius:11px;background:linear-gradient(135deg,#3d3658,#1e2134);border:1px solid #c5b0ff50;box-shadow:0 12px 24px #0005;display:grid;place-items:center;color:#b7a2ff;overflow:hidden;animation:floatcard 3.8s ease-in-out infinite}.frame svg{width:22px;height:22px}.frame:before{content:"";position:absolute;top:8px;left:7px;right:7px;height:2px;background:#a58af460;border-radius:4px}.frame.f1{--x:-156px;--y:-52px;--r:-18deg;animation-delay:-.9s}.frame.f2{--x:102px;--y:-88px;--r:17deg;animation-delay:-2.1s;color:#77ddcc;border-color:#77ddcc40}.frame.f3{--x:103px;--y:37px;--r:-12deg;animation-delay:-1.4s;color:#ee9bda;border-color:#ee9bda40}.loader-account{margin:-2px 0 0;color:#d5c7ff;font-size:13px;font-weight:700;direction:ltr;overflow-wrap:anywhere;padding:0 12px}.loader h2{font-size:24px;margin:8px 0 5px;letter-spacing:-.025em}.loader .sub{font-size:12px;color:#aeb0c6;line-height:1.8;min-height:24px;margin:0 14px 20px}.track{height:4px;background:#ffffff0e;border-radius:99px;overflow:hidden;margin:0 auto;width:min(72%,360px);direction:ltr}.track:after{content:"";display:block;width:42%;height:100%;border-radius:99px;background:linear-gradient(90deg,transparent,#ae8fff,#76f1db,transparent);box-shadow:0 0 14px #ae8fff;animation:track 1.8s ease-in-out infinite}.loader-bottom{color:#777d97;font-size:10px;padding:12px 10px 22px}.loader.done .scanner{animation:none;border-color:#75ebca;color:#75ebca}.loader.done .track:after{width:100%;animation:none;background:#75ebca}.loader.done .ring.scan,.loader.done .scanline{animation:none;opacity:0}
@keyframes ambient{to{opacity:.55;transform:scale(.85)}}@keyframes rotate{to{transform:translate(-50%,-50%) rotate(360deg)}}@keyframes blink{50%{opacity:.35;box-shadow:0 0 14px #64e6db}}@keyframes core{50%{box-shadow:0 0 58px #ad81ff66,inset 0 0 25px #b997ff22;transform:translate(-50%,-50%) scale(1.055)}}@keyframes sweep{50%{transform:translateY(74px);opacity:.45}}@keyframes floatcard{0%,100%{transform:translate(var(--x),var(--y)) rotate(var(--r))}50%{transform:translate(var(--x),calc(var(--y) - 13px)) rotate(calc(var(--r) + 7deg))}}@keyframes track{0%{transform:translateX(-105%)}100%{transform:translateX(340%)}}@keyframes button-glint{0%,75%{transform:translateX(-120%)}95%,100%{transform:translateX(120%)}}@keyframes appear{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}@keyframes card-in{from{opacity:0;transform:translateY(15px) scale(.97)}to{opacity:1;transform:translateY(0) scale(1)}}
/* Results */
#status{max-width:740px;margin:24px auto 12px;text-align:center;font-size:14px;color:var(--muted)}#status:empty{display:none}#status.error{color:#ffc0d0;background:#f5769410;border:1px solid #ff91a32c;padding:14px;border-radius:15px}#info{margin:20px auto 12px;animation:appear .4s ease both}.summary-head{display:flex;align-items:center;justify-content:space-between;gap:12px}.account{direction:ltr;font-size:20px;font-weight:800;overflow-wrap:anywhere}.success-chip{font-size:11px;color:#9bf1d3;background:#75ebca13;padding:6px 12px;border-radius:99px;border:1px solid #75ebca25;white-space:nowrap}.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:9px;margin:20px 0 8px}.stat{padding:14px;background:#ffffff04;border:1px solid #ffffff08;border-radius:13px;text-align:center}.stat b{display:block;font-size:25px;font-weight:850;line-height:1.3;font-variant-numeric:tabular-nums}.stat span{color:var(--muted);font-size:10px}.limit-note{font-size:12px;color:#e5c68e;line-height:1.8}
#results{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin:17px 0 0}article{min-width:0;border:1px solid var(--line);background:var(--panel);padding:10px;border-radius:20px;box-shadow:0 10px 24px #0002;animation:card-in .45s backwards;animation-delay:var(--delay,0ms);transition:transform .2s,border-color .2s}article:hover{transform:translateY(-3px);border-color:#a98bff55}.item-title{display:flex;align-items:center;justify-content:space-between;gap:4px;font-size:11px;margin:5px 3px 10px;color:#cccde0}.item-title span{color:#9094ae;direction:ltr;white-space:nowrap;font-variant-numeric:tabular-nums}.media-wrap{position:relative;overflow:hidden;aspect-ratio:9/16;border-radius:13px;background:#0a0b11}.media-wrap img,.media-wrap video{width:100%;height:100%;object-fit:contain;display:block}.media-wrap .unavailable{height:100%;padding:15px;color:var(--muted);display:grid;place-items:center;font-size:12px;text-align:center}.media-meta{font-size:10px;color:var(--muted);margin:10px 3px 0;direction:ltr;text-align:left}.download{display:flex;justify-content:center;align-items:center;gap:6px;min-height:43px;text-decoration:none;color:#d8caff;background:#a98bff14;border:1px solid #a98bff35;border-radius:12px;font-size:13px;font-weight:750;margin-top:10px;transition:background .2s}.download:hover{background:#a98bff30}.download svg{width:16px;height:16px}details{margin-top:11px;min-width:0}summary{cursor:pointer;font-size:12px;color:#a9adc4;padding:5px 2px}pre{white-space:pre-wrap;overflow-wrap:anywhere;direction:ltr;text-align:left;font-size:11px;line-height:1.6;background:#0b0c15;color:#c4c8dd;padding:12px;border-radius:10px;max-height:240px;overflow:auto}footer{display:flex;justify-content:space-between;align-items:center;gap:12px;border-top:1px solid var(--line);margin-top:52px;padding:20px 0;color:#82869e;font-size:11px}footer span:last-child{direction:ltr}
@media(max-width:760px){#results{grid-template-columns:repeat(2,minmax(0,1fr))}.hero{padding:52px 0 27px}}
@media(max-width:520px){main{padding:0 17px 20px}header{padding:19px 0}.brand{font-size:21px}.brand-mark{width:34px;height:34px}.hero h1{font-size:clamp(38px,10vw,50px)}.hero{padding:46px 0 25px}.hero p{font-size:13px}.panel{padding:17px;border-radius:21px}.search form{flex-direction:column}.cta{height:55px;min-height:55px}.feature-line{gap:13px;font-size:10px}.loader{border-radius:24px}.stage{height:260px}.ring.r1{width:238px;height:238px}.frame.f1{--x:-140px;--y:-50px}.frame.f2{--x:89px;--y:-82px}.frame.f3{--x:91px;--y:33px}.stats{grid-template-columns:repeat(3,minmax(0,1fr))}#results{gap:9px}article{border-radius:15px;padding:7px}.media-wrap{border-radius:10px}.item-title{font-size:10px}footer{flex-direction:column;align-items:center;margin-top:36px}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*:before,*:after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition:none!important}.frame{transform:translate(var(--x),var(--y)) rotate(var(--r))}.track:after{width:60%;transform:none}.ring.scan{transform:translate(-50%,-50%)}}
.input-wrap input{padding-right:102px}.input-wrap .paste{position:absolute;right:7px;top:7px;bottom:7px;display:flex;align-items:center;justify-content:center;gap:5px;padding:0 11px;background:#25213b;border:1px solid #b49aff38;border-radius:11px;color:#d5c5ff;font-size:12px;font-weight:750;transition:background .2s;white-space:nowrap}.input-wrap .paste svg{position:static;transform:none;width:16px;height:16px;color:inherit}.paste:hover{background:#392c56}.paste:disabled{opacity:.5}#results{align-items:start}.media-wrap{background:linear-gradient(150deg,#242039,#0b0c14 65%)}@media(max-width:520px){.input-wrap input{font-size:16px;padding-right:98px}.input-wrap .paste{padding:0 9px}}

.guide{max-width:740px;margin:24px auto 0;padding:19px 20px;border:1px solid var(--line);border-radius:21px;background:linear-gradient(135deg,#1a1927a6,#11121bc7)}.guide-head{display:flex;align-items:center;gap:10px;margin-bottom:17px}.guide-head .guide-icon{display:grid;place-items:center;width:33px;height:33px;flex-shrink:0;border:1px solid #a98bff35;border-radius:10px;background:#a98bff12;color:var(--violet)}.guide svg{width:18px;height:18px}.guide h2{font-size:14px;margin:0;font-weight:800}.guide-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}.guide-step{display:flex;gap:9px;align-items:flex-start;min-width:0}.guide-step .num{display:grid;place-items:center;flex-shrink:0;width:24px;height:24px;border-radius:8px;background:#a98bff15;border:1px solid #a98bff25;color:#c4adff;font-size:11px;font-weight:800;direction:ltr}.guide-step strong{font-size:12px;display:block;line-height:1.6}.guide-step p{margin:4px 0 0;font-size:11px;color:var(--muted);line-height:1.85}.guide-example{display:flex;align-items:center;gap:8px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:13px;margin-top:16px;font-size:11px;color:var(--muted)}.guide-example code{direction:ltr;display:inline-block;max-width:100%;overflow-wrap:anywhere;background:#0d0e17;border:1px solid #ffffff0d;color:#d4c5ff;border-radius:7px;padding:4px 8px;font-size:10px}.guide-example .or{color:#777d97}.guide-step:hover .num{background:#a98bff30}.guide-step .num{transition:background .2s}@media(max-width:520px){.guide{padding:15px;margin-top:18px}.guide-head{margin-bottom:13px}.guide-grid{grid-template-columns:1fr;gap:12px}.guide-step p{margin:2px 0 0}.guide-example{gap:6px}}
.identity{min-width:0}.author-name{font-size:12px;color:var(--muted);margin-top:5px;overflow-wrap:anywhere}.stat{min-width:0}@media(max-width:520px){.stat{padding:10px 4px}.stat b{font-size:22px}}

.theme-switch{display:flex;gap:4px;padding:4px;border:1px solid var(--line);border-radius:12px;background:var(--panel)}.theme-switch button{border:0;background:transparent;color:var(--muted);padding:7px 9px;border-radius:8px;font-size:11px;white-space:nowrap}.theme-switch button[aria-pressed="true"]{color:var(--ink);background:#a98bff30;font-weight:800}.platforms{max-width:740px;margin:0 auto 14px;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:7px;direction:ltr}.platforms button{border:1px solid var(--line);border-radius:13px;padding:12px 4px;background:var(--panel);color:var(--muted);font-size:11px;font-weight:700;transition:.2s}.platforms button.active{color:var(--ink);border-color:var(--violet);box-shadow:0 0 20px #a98bff18}.verify{margin-top:14px;padding:12px;border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden}.verify p{font-size:12px;color:var(--muted);margin:0 0 8px}.verify #challenge{direction:ltr;display:flex;justify-content:center;min-height:0}.verify #challenge:empty{display:none}.verify p.ok{color:var(--aqua)}.search form{flex-wrap:wrap}.input-wrap{flex:1 1 50%}.cta{flex:0 0 auto}.search .verify{flex:1 0 100%;order:2}.search .cta{order:3;flex:1 0 100%}.cta:disabled{opacity:.5;cursor:not-allowed}.platform-hint{font-size:12px;color:var(--muted);margin:0 auto 10px;max-width:740px;text-align:center}.brand{white-space:nowrap}
:root[data-theme="gray"]{--bg:#303238;--panel:#41434b;--ink:#f5f5f7;--muted:#c0c1c9;--line:#ffffff25;--violet:#baa5fa;--aqua:#9ce8d8}
:root[data-theme="light"]{color-scheme:light;--bg:#f6f7fb;--panel:#fff;--ink:#20202b;--muted:#626477;--line:#dadbe6;--violet:#7955d9;--aqua:#087b68}
[data-theme="gray"] body{background:radial-gradient(ellipse at 50% -5%,#4f485e 0,transparent 46%),var(--bg)}[data-theme="gray"] .panel,[data-theme="gray"] .guide{background:var(--panel)}[data-theme="gray"] input,[data-theme="gray"] .guide-example code{background:#2b2c32}[data-theme="gray"] .loader{background:radial-gradient(ellipse at 50% 28%,#51435e,#36343e 65%,#303238)}
[data-theme="light"] body{background:radial-gradient(ellipse at 50% -5%,#e9e1ff 0,transparent 46%),var(--bg)}[data-theme="light"] .panel,[data-theme="light"] .guide{background:var(--panel);box-shadow:0 12px 35px #40346b0b}[data-theme="light"] .bg-grid{background-image:linear-gradient(#36334b09 1px,transparent 1px),linear-gradient(90deg,#36334b09 1px,transparent 1px)}[data-theme="light"] .hero h1 span{background:none;-webkit-text-fill-color:var(--violet);color:var(--violet)}[data-theme="light"] .kicker{color:#6547b3;border-color:#b9a6e7;background:#ede6ff}[data-theme="light"] .halo{background:radial-gradient(ellipse,#b49df83b,transparent 67%)}[data-theme="light"] input{background:#f6f5fa;color:var(--ink);border-color:var(--line)}[data-theme="light"] .input-wrap .paste{background:#eee8ff;color:#6546bb;border-color:#dcd0fa}[data-theme="light"] .cta{background:linear-gradient(112deg,#7955d9,#6744c4);color:white}[data-theme="light"] .guide-example code,[data-theme="light"] .guide-step .num,[data-theme="light"] .guide-icon{background:#efe9ff;color:#6546bb}[data-theme="light"] .hint,[data-theme="light"] .feature-line,[data-theme="light"] footer,[data-theme="light"] .item-title,[data-theme="light"] .item-title span{color:var(--muted)}[data-theme="light"] .stat{background:#f7f6fb;border-color:var(--line)}[data-theme="light"] .download{color:#6546bb;background:#f1ebff;border-color:#d9cdfb}[data-theme="light"] .success-chip{color:#087b68;background:#dff7ee;border-color:#a6dfcd}[data-theme="light"] .loader{background:radial-gradient(ellipse at 50% 28%,#ede4ff,#f6f2fd 65%,#fff);color:var(--ink);border-color:#d8c9f5;box-shadow:0 20px 45px #4c36791a}[data-theme="light"] .loader-account,[data-theme="light"] .loader .sub,[data-theme="light"] .elapsed,[data-theme="light"] .loader-top{color:#655c80}[data-theme="light"] .live{color:#087b68}[data-theme="light"] .ring{border-color:#9475d655}[data-theme="light"] .track{background:#dcd4ef}[data-theme="light"] #status.error{color:#a32248;background:#ffedf2}[data-theme="light"] .limit-note{color:#866011}[data-theme="light"] .media-wrap{background:#e8e5f1}
@media(max-width:520px){.theme-switch button{padding:7px 6px;font-size:10px}.platforms button{font-size:10px;padding:11px 2px}.search form{display:flex;flex-direction:column}.search .verify,.search .cta{flex:auto}.input-wrap{flex:auto}}
.platforms button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:7px;min-height:77px;padding:10px 3px;line-height:1.2}.platform-logo{display:grid;place-items:center;width:30px;height:30px}.platform-logo svg{width:26px;height:26px;display:block}.platforms button[data-platform="Instagram"],.input-platform-logo[data-platform="Instagram"]{--platform-color:#df579a}.platforms button[data-platform="TikTok"],.input-platform-logo[data-platform="TikTok"]{--platform-color:var(--ink)}.platforms button[data-platform="X"],.input-platform-logo[data-platform="X"]{--platform-color:var(--ink)}.platforms button[data-platform="Pinterest"],.input-platform-logo[data-platform="Pinterest"]{--platform-color:#e54559}.platforms button[data-platform="Telegram"],.input-platform-logo[data-platform="Telegram"]{--platform-color:#249bd0}.platform-logo,.input-platform-logo{color:var(--platform-color,var(--violet))}.platforms button.active{border-color:var(--platform-color,var(--violet));background:color-mix(in srgb,var(--panel) 94%,var(--platform-color,var(--violet)) 6%)}.platforms button.active .platform-logo{transform:translateY(-2px)}.platform-logo{transition:transform .22s}.input-wrap .input-platform-logo{position:absolute;left:15px;top:50%;transform:translateY(-50%);width:22px;height:22px;pointer-events:none;display:grid;place-items:center}.input-wrap .input-platform-logo svg{position:static;transform:none;color:inherit;width:22px;height:22px}.guide-example code{max-width:100%;overflow-wrap:anywhere;white-space:normal;word-break:break-word;direction:ltr}.guide-example{flex-wrap:wrap}@media(max-width:520px){.platforms button{min-height:68px;gap:5px;font-size:10px;padding:8px 2px}.platform-logo svg{width:23px;height:23px}.platform-logo{width:26px;height:26px}}
</style>
</head>
<body><div class="bg-grid" aria-hidden="true"></div><main>
<header><div class="brand"><div class="brand-mark"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="2.5" width="16" height="19" rx="5"/><path d="M12 7v9m-3.5-3.5L12 16l3.5-3.5"/></svg></div>storydrop<em>.</em></div><div class="theme-switch" aria-label="ثيم الموقع"><button type="button" data-theme-choice="dark">داكن</button><button type="button" data-theme-choice="gray">سكني</button><button type="button" data-theme-choice="light">أبيض</button></div></header>
<section class="hero"><div class="halo" aria-hidden="true"></div><div class="kicker"><i></i>ALL-IN-ONE DOWNLOADER</div><h1>كل محتواك المفضل<span>بمكان واحد.</span></h1><p>انسخ الرابط أو اسم المستخدم واحفظ الصور والفيديوهات العامة المسموح لك بحفظها.</p></section>
<div class="platforms" aria-label="المنصات المدعومة"><button type="button" data-platform="Instagram" class="active"><span class="platform-logo"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.1"/><circle cx="17.5" cy="6.8" r="1" fill="currentColor" stroke="none"/></svg></span><span>Instagram</span></button><button type="button" data-platform="TikTok"><span class="platform-logo"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M15.4 2h3.3c.2 2.5 1.8 4.2 4.3 4.6v3.4a9 9 0 0 1-4.3-1.4v7.5A6.9 6.9 0 1 1 11.8 9v3.5a3.5 3.5 0 1 0 3.6 3.6z" transform="translate(-1 0)"/><path d="M14.3 3v13.2a3.5 3.5 0 0 1-5.5 2.9" stroke="#25c8ca" stroke-width="1.2" fill="none"/><path d="M18.9 2.5c.5 2.2 1.8 3.6 4 4" stroke="#ee527c" stroke-width="1.2" fill="none"/></svg></span><span>TikTok</span></button><button type="button" data-platform="X"><span class="platform-logo"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M18.9 2H22l-6.8 7.8L23.2 22h-6.3l-4.9-7.4L5.6 22H2.4l8.1-9.3L2.8 2h6.5l4.4 6.7L18.9 2Zm-1.1 18h1.7L8.2 4H6.4z"/></svg></span><span>X</span></button><button type="button" data-platform="Pinterest"><span class="platform-logo"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 1.5a10.5 10.5 0 0 0-3.8 20.3c-.1-.9-.1-2 .1-3l1.4-6s-.4-.8-.4-2c0-1.8 1-3.1 2.3-3.1 1.1 0 1.6.8 1.6 1.7 0 1.1-.7 2.8-1.1 4.3-.3 1.2.6 2.2 1.8 2.2 2.1 0 3.7-2.2 3.7-5.3 0-2.8-2-4.7-4.9-4.7-3.4 0-5.4 2.5-5.4 5 0 1 .4 2 1 2.6.1.1.1.3.1.5l-.4 1.4c0 .2-.2.3-.5.2-1.7-.8-2.7-2.6-2.7-4.6 0-3.7 2.7-7.1 7.8-7.1 4.1 0 7.3 2.9 7.3 6.8 0 4.1-2.6 7.3-6.2 7.3-1.2 0-2.3-.6-2.7-1.3l-.7 2.8a12 12 0 0 1-1.2 2.7 10.5 10.5 0 1 0 2.9-20.7Z"/></svg></span><span>Pinterest</span></button><button type="button" data-platform="Telegram"><span class="platform-logo"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M22 3.4 18.8 20c-.2 1.2-1 1.5-2 1l-5.1-3.8-2.5 2.4c-.3.3-.5.5-1 .5l.4-5.2 9.5-8.6c.4-.4-.1-.6-.6-.3L5.8 13.4.7 11.8c-1.1-.4-1.1-1.1.2-1.6L20.8 2.5c.9-.4 1.6.2 1.2.9Z"/></svg></span><span>Telegram</span></button></div><p class="platform-hint" id="platform-hint">ستوري · ريلز · منشورات · هايلايت</p><section class="panel search"><label for="name" id="search-label">رابط إنستغرام أو اسم المستخدم</label><form><div class="input-wrap"><span id="input-platform-logo" class="input-platform-logo"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.1"/><circle cx="17.5" cy="6.8" r="1" fill="currentColor" stroke="none"/></svg></span><input id="name" placeholder="@username أو رابط الحساب" autocomplete="off" autocapitalize="none" spellcheck="false" maxlength="2048" required><button id="paste" class="paste" type="button" aria-label="لصق اسم المستخدم أو رابط الحساب"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="5" width="14" height="16" rx="3"/><rect x="9" y="2" width="6" height="6" rx="2"/><path d="M9 13h6m-6 4h4"/></svg><span>لصق</span></button></div><div class="verify" id="verification" hidden><p id="verify-text" role="status">التحقق من أنك إنسان</p><div id="challenge"></div></div><button class="cta" type="submit" disabled><span id="button-label">اكتشف المحتوى</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20 12H4m6-6-6 6 6 6"/></svg></button></form><p class="hint">للمحتوى الخاص بك أو الذي لديك إذن بحفظه. الحسابات الخاصة غير مدعومة. قد تختلف النتائج حسب توفر المحتوى.</p></section>

<section class="guide" aria-labelledby="guide-title">
<div class="guide-head"><span class="guide-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M9.2 9a2.8 2.8 0 1 1 4.6 2.1c-1.1.8-1.8 1.4-1.8 2.9m0 3h.01"/></svg></span><h2 id="guide-title">كيف تجيب رابط إنستغرام؟</h2></div>
<div class="guide-grid">
<div class="guide-step"><span class="num">01</span><div><strong id="guide-step1-title">افتح إنستغرام</strong><p id="guide-step1-text">للستوري افتح الحساب العام، أو افتح الريلز أو المنشور الذي تريد حفظه.</p></div></div>
<div class="guide-step"><span class="num">02</span><div><strong id="guide-step2-title">انسخ الاسم أو الرابط</strong><p id="guide-step2-text">للستوري انسخ اسم المستخدم. للريلز والمنشورات اضغط مشاركة ثم نسخ الرابط.</p></div></div>
<div class="guide-step"><span class="num">03</span><div><strong>الصق واكتشف</strong><p id="guide-step3-text">ارجع إلى StoryDrop والصق الرابط أو الاسم ثم أكمل التحقق الأمني.</p></div></div>
</div><div class="guide-example" id="guide-example"><span>مثال:</span><code>@username</code><span class="or">أو</span><code>instagram.com/reel/ABC123/</code></div></section>
<div class="feature-line"><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>بدون تسجيل دخول للزائر</span><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>صور وفيديوهات</span><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="m5 12 4 4L19 6"/></svg>تحميل مباشر</span></div>
<section id="loader" class="loader" hidden aria-label="جاري انتظار استجابة الخدمة"><div class="loader-top"><span class="live"><i></i><span id="live-label">LIVE REQUEST</span></span><span id="elapsed" class="elapsed">00:00</span></div><div class="stage" aria-hidden="true"><canvas class="particles" id="particles"></canvas><div class="ring r1"></div><div class="ring r2"></div><div class="ring r3"></div><div class="ring scan"></div><div class="ring dot-ring"></div><div class="frame f1"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="9" cy="9" r="2"/><path d="m3 17 5-5 4 4 3-3 6 5"/></svg></div><div class="frame f2"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="3" y="3" width="18" height="18" rx="5"/><path d="m10 8 6 4-6 4z"/></svg></div><div class="frame f3"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M12 3v12m-5-5 5 5 5-5M5 16v4h14v-4"/></svg></div><div class="scanner"><svg id="scanner-icon" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M9 22v-8a5 5 0 0 1 5-5h8m20 0h8a5 5 0 0 1 5 5v8m0 20v8a5 5 0 0 1-5 5h-8m-20 0h-8a5 5 0 0 1-5-5v-8"/><circle cx="32" cy="32" r="13"/><circle cx="32" cy="32" r="5"/></svg><i class="scanline"></i></div></div><div id="loader-account" class="loader-account"></div><h2 id="loader-title" role="status" aria-live="polite">لحظات وتظهر النتائج</h2><p class="sub" id="loader-tip">جاري انتظار الرد من خدمة جلب المحتوى.</p><div class="track" aria-label="الطلب قيد التنفيذ" role="progressbar"></div><div class="loader-bottom">وقت الانتظار الفعلي · قد يستغرق تجهيز الفيديوهات وقتاً أطول</div></section>
<div id="status" role="status" aria-live="polite"></div><section id="info" hidden class="panel"></section><div id="results"></div><footer><span>StoryDrop · مشروع تعليمي مستقل</span><span>BUILT FOR THE MOMENT.</span></footer></main>
<script>
'use strict';
const form=document.querySelector('form'),btn=form.querySelector('button[type="submit"]'),paste=document.querySelector('#paste'),input=document.querySelector('#name'),status=document.querySelector('#status'),results=document.querySelector('#results'),info=document.querySelector('#info'),loader=document.querySelector('#loader'),elapsed=document.querySelector('#elapsed'),title=document.querySelector('#loader-title'),tip=document.querySelector('#loader-tip'),canvas=document.querySelector('#particles'),buttonLabel=document.querySelector('#button-label'),liveLabel=document.querySelector('#live-label');
const themeButtons=[...document.querySelectorAll('[data-theme-choice]')],platformButtons=[...document.querySelectorAll('[data-platform]')],verifyBox=document.querySelector('#verification'),verifyText=document.querySelector('#verify-text'),challenge=document.querySelector('#challenge');
let sitekey='',widget=null,token='',verifiedValue='',busy=false,verifyTimer=0,configReady=false,theme='dark',selectedPlatform='Instagram';
const platformHints={Instagram:'ستوري · ريلز · منشورات · هايلايت',TikTok:'انسخ رابط الفيديو الكامل من TikTok',X:'انسخ رابط المنشور العام من X',Pinterest:'انسخ رابط Pin أو رابط pin.it',Telegram:'انسخ رابط منشور في قناة عامة'};
function applyTheme(t){theme=['dark','gray','light'].includes(t)?t:'dark';document.documentElement.dataset.theme=theme;for(const b of themeButtons)b.setAttribute('aria-pressed',String(b.dataset.themeChoice===theme));try{localStorage.setItem('storydrop-theme',theme)}catch{}}
try{applyTheme(localStorage.getItem('storydrop-theme')||'dark')}catch{applyTheme('dark')}
const platformGuides={"Instagram":{"title":"كيف تجيب رابط إنستغرام؟","a":"افتح إنستغرام","b":"للستوري افتح الحساب العام، أو افتح الريلز أو المنشور أو الهايلايت الذي تريد حفظه.","c":"انسخ الاسم أو الرابط","d":"للستوري انسخ اسم المستخدم. للريلز والمنشورات اضغط مشاركة ثم نسخ الرابط.","e":"الصق الاسم أو الرابط في StoryDrop وأكمل التحقق الأمني.","examples":["@username","instagram.com/reel/ABC123/"],"label":"رابط إنستغرام أو اسم المستخدم","placeholder":"@username أو رابط إنستغرام"},"TikTok":{"title":"كيف تجيب رابط TikTok؟","a":"افتح فيديو TikTok","b":"افتح الفيديو العام الذي تريد حفظه من التطبيق أو المتصفح.","c":"انسخ رابط الفيديو الكامل","d":"اضغط سهم المشاركة ثم نسخ الرابط. إذا ظهر رابط مختصر، افتحه في المتصفح وانسخ عنوان الفيديو الكامل.","e":"الصق رابط الفيديو في StoryDrop وأكمل التحقق الأمني.","examples":["tiktok.com/@username/video/123456789"],"label":"رابط فيديو TikTok","placeholder":"https://www.tiktok.com/@.../video/..."},"X":{"title":"كيف تجيب رابط منشور X؟","a":"افتح المنشور العام","b":"انتقل إلى المنشور الذي يحتوي على الصورة أو الفيديو المطلوب في X.","c":"انسخ رابط المنشور","d":"اضغط أيقونة المشاركة واختر نسخ الرابط، أو انسخ عنوان المنشور من المتصفح.","e":"الصق رابط المنشور في StoryDrop وأكمل التحقق الأمني.","examples":["x.com/username/status/123456789"],"label":"رابط منشور X","placeholder":"https://x.com/.../status/..."},"Pinterest":{"title":"كيف تجيب رابط Pinterest؟","a":"افتح الـ Pin المطلوب","b":"افتح الصورة أو الفيديو العام الذي تريد حفظه في Pinterest.","c":"انسخ رابط الـ Pin","d":"اضغط مشاركة ثم نسخ الرابط. يمكنك استخدام رابط Pin الكامل أو رابط pin.it المختصر.","e":"الصق الرابط في StoryDrop وأكمل التحقق الأمني.","examples":["pinterest.com/pin/123456789/","pin.it/ABC123"],"label":"رابط Pinterest","placeholder":"https://www.pinterest.com/pin/..."},"Telegram":{"title":"كيف تجيب رابط منشور Telegram؟","a":"افتح المنشور في قناة عامة","b":"انتقل إلى الرسالة التي تحتوي على الفيديو أو الصورة داخل القناة العامة.","c":"انسخ رابط الرسالة","d":"اضغط مطولاً على الرسالة أو افتح قائمة خياراتها واختر نسخ الرابط. روابط الدعوات والقنوات الخاصة غير مدعومة.","e":"الصق رابط الرسالة في StoryDrop وأكمل التحقق الأمني.","examples":["t.me/channel/123"],"label":"رابط منشور Telegram","placeholder":"https://t.me/channel/123"}};
function selectPlatform(p){selectedPlatform=p;for(const b of platformButtons){b.classList.toggle('active',b.dataset.platform===p);b.setAttribute('aria-pressed',String(b.dataset.platform===p))}document.querySelector('#platform-hint').textContent=platformHints[p];const g=platformGuides[p];input.placeholder=g.placeholder;document.querySelector('#search-label').textContent=g.label;for(const [id,value] of [['guide-title',g.title],['guide-step1-title',g.a],['guide-step1-text',g.b],['guide-step2-title',g.c],['guide-step2-text',g.d],['guide-step3-text',g.e]])document.getElementById(id).textContent=value;const example=document.querySelector('#guide-example');example.replaceChildren(node('span','','مثال:'));g.examples.forEach((v,i)=>{if(i)example.append(node('span','or','أو'));example.append(node('code','',v))});const logo=platformButtons.find(b=>b.dataset.platform===p).querySelector('svg').cloneNode(true);document.querySelector('#input-platform-logo').replaceChildren(logo);document.querySelector('#input-platform-logo').dataset.platform=p;}
function detect(v){v=v.trim();if(/^@?[a-zA-Z0-9._]{1,30}$/.test(v))return 'Instagram';try{const u=new URL(/^https?:\/\//i.test(v)?v:'https://'+v);if(!['http:','https:'].includes(u.protocol)||u.username||u.password||u.port)return '';const host=u.hostname.toLowerCase(),p=u.pathname.split('/').filter(Boolean);if(['instagram.com','www.instagram.com','m.instagram.com'].includes(host)&&p.length)return 'Instagram';if(['tiktok.com','www.tiktok.com','m.tiktok.com'].includes(host)&&p.length===3&&p[1]==='video')return 'TikTok';if(['x.com','www.x.com','twitter.com','www.twitter.com'].includes(host)&&p.length===3&&p[1]==='status')return 'X';if((['pinterest.com','www.pinterest.com'].includes(host)&&p.length===2&&p[0]==='pin')||(host==='pin.it'&&p.length===1))return 'Pinterest';if(host==='t.me'&&p.length===2)return 'Telegram'}catch{}return ''}
function clearVerify(){token='';verifiedValue='';btn.disabled=true;clearTimeout(verifyTimer);if(widget!==null&&window.turnstile){try{turnstile.remove(widget)}catch{}widget=null}challenge.replaceChildren()}
function syncVerify(){if(busy)return;clearVerify();const value=input.value.trim(),p=detect(value);if(p)selectPlatform(p);verifyBox.hidden=!p;if(!p)return;verifyText.className='';verifyText.textContent='التحقق من أنك إنسان';if(!configReady){verifyText.textContent='جاري تجهيز التحقق الأمني…';return}if(!sitekey){verifyText.textContent='التحقق الأمني غير مفعّل بعد';return}if(!window.turnstile){verifyText.textContent='تعذر تحميل التحقق الأمني، حاول تحديث الصفحة';return}verifyTimer=setTimeout(()=>{try{widget=turnstile.render(challenge,{sitekey,language:'ar',action:'media_lookup',theme:theme==='light'?'light':'dark',size:'flexible',callback:t=>{if(busy||input.value.trim()!==value)return;token=t;verifiedValue=value;btn.disabled=false;verifyText.className='ok';verifyText.textContent='تم التحقق بنجاح'},'expired-callback':()=>{token='';btn.disabled=true;verifyText.className='';verifyText.textContent='انتهت صلاحية التحقق، أعد المحاولة';if(widget!==null)turnstile.reset(widget)},'error-callback':()=>{token='';btn.disabled=true;verifyText.className='';verifyText.textContent='تعذر التحقق، حاول مجدداً'}})}catch{verifyText.textContent='تعذر تشغيل التحقق الأمني'}},250)}
for(const b of themeButtons)b.addEventListener('click',()=>{if(busy)return;applyTheme(b.dataset.themeChoice);syncVerify()});
for(const b of platformButtons)b.addEventListener('click',()=>{if(busy)return;input.value='';clearVerify();verifyBox.hidden=true;selectPlatform(b.dataset.platform);input.focus()});
selectPlatform('Instagram');
input.addEventListener('input',syncVerify);
fetch('/api/config',{cache:'no-store'}).then(r=>r.json()).then(d=>{sitekey=d.sitekey||'';configReady=true;if(sitekey){const script=document.createElement('script');script.src='https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit';script.async=true;script.onload=syncVerify;script.onerror=syncVerify;document.head.append(script)}syncVerify()}).catch(()=>{configReady=true;syncVerify()});
let pasteTimer;
function pasteLabel(msg){paste.querySelector('span').textContent=msg;clearTimeout(pasteTimer);pasteTimer=setTimeout(()=>{paste.querySelector('span').textContent='لصق'},1800)}
function acceptPaste(value){const v=value.trim();if(!detect(v)){status.className='error';status.textContent='انسخ رابطاً مدعوماً أو اسم مستخدم صحيحاً.';return false}input.value=v;status.className='';status.textContent='';pasteLabel('تم اللصق');syncVerify();return true}
paste.addEventListener('click',async()=>{try{if(!navigator.clipboard?.readText)throw Error();acceptPaste(await navigator.clipboard.readText())}catch{input.focus();status.className='';status.textContent='اضغط مطولاً على خانة البحث واختر لصق.'}});
input.addEventListener('paste',e=>{const value=e.clipboardData?.getData('text')||'';if(detect(value)){e.preventDefault();acceptPaste(value)}});
const reduce=window.matchMedia('(prefers-reduced-motion: reduce)').matches;
let animationFrame=0,clock=0,started=0;
const tips=['جاري انتظار الرد من خدمة جلب المحتوى.','يمكن حفظ الصور والفيديوهات من النتائج المتاحة.','يتم تجهيز الملفات قبل عرضها حتى تكون قابلة للتشغيل.','الفيديوهات الكبيرة قد تحتاج وقتاً أطول من الصور.'];
function particles(){
 if(reduce)return;
 const ctx=canvas.getContext('2d');if(!ctx)return;
 const bounds=canvas.getBoundingClientRect(),w=bounds.width,h=bounds.height,dpr=Math.min(2,window.devicePixelRatio||1);
 canvas.width=Math.max(1,Math.round(w*dpr));canvas.height=Math.max(1,Math.round(h*dpr));ctx.setTransform(dpr,0,0,dpr,0,0);
 const dots=Array.from({length:45},()=>({a:Math.random()*Math.PI*2,r:45+Math.random()*Math.min(w*.48,175),v:(Math.random()-.5)*.009,s:.6+Math.random()*1.5,p:Math.random()*Math.PI*2}));
 function draw(t){if(loader.hidden)return;ctx.clearRect(0,0,w,h);for(const d of dots){d.a+=d.v;const x=w/2+Math.cos(d.a)*d.r,y=h/2+Math.sin(d.a)*d.r*.82;ctx.globalAlpha=.2+.45*(.5+.5*Math.sin(t*.002+d.p));ctx.fillStyle=d.s>1.6?'#7ce8d5':'#bca4ff';ctx.beginPath();ctx.arc(x,y,d.s,0,Math.PI*2);ctx.fill()}ctx.globalAlpha=1;animationFrame=requestAnimationFrame(draw)}
 animationFrame=requestAnimationFrame(draw);
}
function begin(name){clearInterval(clock);cancelAnimationFrame(animationFrame);loader.hidden=false;loader.classList.remove('done');document.querySelector('#loader-account').textContent=detect(name)||'StoryDrop';title.textContent='لحظات وتظهر النتائج';tip.textContent=tips[0];elapsed.textContent='00:00';liveLabel.textContent='LIVE REQUEST';started=performance.now();clock=setInterval(()=>{const n=Math.floor((performance.now()-started)/1000);elapsed.textContent=String(Math.floor(n/60)).padStart(2,'0')+':'+String(n%60).padStart(2,'0');tip.textContent=tips[Math.floor(n/5)%tips.length];if(n>=30)title.textContent='لسه بنستنى نتيجة الطلب';},1000);particles();requestAnimationFrame(()=>loader.scrollIntoView({behavior:reduce?'auto':'smooth',block:'nearest'}))}
function end(ok){clearInterval(clock);cancelAnimationFrame(animationFrame);if(!ok){loader.hidden=true;return Promise.resolve()}loader.classList.add('done');title.textContent='وصلت النتائج!';tip.textContent='النتائج المتاحة بالأسفل.';liveLabel.textContent='RESPONSE RECEIVED';return new Promise(resolve=>setTimeout(()=>{loader.hidden=true;resolve()},reduce?0:480))}
function node(tag,cls,value){const e=document.createElement(tag);if(cls)e.className=cls;if(value!==undefined)e.textContent=value;return e}
function showResults(d){const all=d.items||[],ready=all.filter(i=>i.available).length;info.hidden=false;
const head=node('div','summary-head');const identity=node('div','identity');identity.append(node('div','account',d.label||'المحتوى'));head.append(identity,node('span','success-chip',ready+' جاهزة للتحميل'));info.append(head);
const stats=node('div','stats');for(const [label,value] of [['النتائج',all.length],['الفيديوهات',all.filter(i=>i.type==='video').length],['الصور',all.filter(i=>i.type==='image').length]]){const cell=node('div','stat');cell.append(node('b','',value),node('span','',label));stats.append(cell)}info.append(stats);
if(d.limit_reached)info.append(node('p','limit-note','تم عرض النتائج المتاحة حالياً. قد توجد ملفات إضافية.'));
status.textContent=all.length?'':'لم يظهر أي محتوى متاح.';
all.forEach((i,index)=>{const c=node('article');c.style.setProperty('--delay',Math.min(index*55,440)+'ms');const h=node('div','item-title');h.append(node('b','',i.type==='video'?'فيديو':i.type==='image'?'صورة':i.type),node('span','',String(index+1).padStart(2,'0')+' / '+String(all.length).padStart(2,'0')));c.append(h);const wrap=node('div','media-wrap');
if(i.available){const m=document.createElement(i.type==='video'?'video':'img');if(i.type==='video'){m.controls=true;m.playsInline=true;m.preload='none';m.poster=i.preview.replace('/api/media/','/api/poster/');m.addEventListener('play',()=>{for(const other of results.querySelectorAll('video'))if(other!==m)other.pause()})}else{m.loading='lazy';m.alt='Story '+(index+1)}m.onerror=()=>{wrap.append(node('div','unavailable','تعذر تشغيل المعاينة'));m.hidden=true};m.src=i.preview;wrap.append(m);c.append(wrap);if(i.size_bytes)c.append(node('div','media-meta',(i.size_bytes/1048576).toFixed(2)+' MB'));const a=node('a','download','تحميل الملف ↓');a.href=i.download;c.append(a)}
else{wrap.append(node('div','unavailable',i.error||'الوسائط غير متاحة'));c.append(wrap)}results.append(c)});
requestAnimationFrame(()=>info.scrollIntoView({behavior:reduce?'auto':'smooth',block:'nearest'}));
}
form.addEventListener('submit',async e=>{e.preventDefault();const value=input.value.trim();if(busy||!token||verifiedValue!==value||!detect(value))return;
const proof=token;busy=true;clearVerify();verifyBox.hidden=true;results.replaceChildren();info.replaceChildren();info.hidden=true;status.className='';status.textContent='';btn.disabled=true;input.disabled=true;paste.disabled=true;buttonLabel.textContent='جاري البحث…';begin(value);
try{const response=await fetch('/api/resolve',{method:'POST',headers:{'Content-Type':'application/json','Accept-Language':'ar'},body:JSON.stringify({value,token:proof}),cache:'no-store'});const data=await response.json();if(!response.ok)throw Error(data.error||'تعذر الاتصال بالخدمة');await end(true);showResults(data)}catch(error){await end(false);status.className='error';status.textContent=error.message||'تعذر جلب المحتوى.'}finally{busy=false;input.disabled=false;paste.disabled=false;buttonLabel.textContent='اكتشف المحتوى';syncVerify()}});
window.addEventListener('pagehide',()=>{clearInterval(clock);cancelAnimationFrame(animationFrame)});
</script></body></html>"""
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
# Security limits are per running instance; use durable shared storage before scaling.
TURNSTILE_ACTION="media_lookup"
DAILY_CREDIT_CAP=max(0,int(os.getenv("DAILY_CREDIT_CAP","200")))
rate_window={}
inflight={}
budget_day=""
budget_spent=0
budget_reserved=0
def verify_human(token):
    secret=os.getenv("TURNSTILE_SECRET_KEY","").strip()
    host=os.getenv("TURNSTILE_HOSTNAME","").strip().lower()
    if not secret or not host or not isinstance(token,str) or not 1<=len(token)<=2048: return False
    req=urllib.request.Request("https://challenges.cloudflare.com/turnstile/v0/siteverify",
        data=urllib.parse.urlencode({"secret":secret,"response":token}).encode(),
        headers={"Content-Type":"application/x-www-form-urlencoded"},method="POST")
    try:
        with opener.open(req,timeout=10) as res: result=json.loads(res.read(65536))
        return result.get("success") is True and result.get("hostname","").lower()==host and result.get("action")==TURNSTILE_ACTION
    except Exception: return False
def current_ip(handler):
    # Render appends the direct connecting address to X-Forwarded-For.
    raw=handler.headers.get("X-Forwarded-For","").rsplit(",",1)[-1].strip() if os.getenv("RENDER")=="true" else handler.client_address[0]
    try: return str(ipaddress.ip_address(raw))
    except ValueError: return handler.client_address[0]
def allow_request(ip):
    now=time.monotonic()
    with lock:
        for k,v in list(rate_window.items()):
            v[:]=[t for t in v if now-t<600]
            if not v: rate_window.pop(k,None)
        if len(rate_window)>=5000 and ip not in rate_window: return False
        recent=rate_window.setdefault(ip,[])
        if len(recent)>=5: return False
        recent.append(now)
        return True
def reserve_budget(cost,maximum):
    global budget_day,budget_spent,budget_reserved
    day=time.strftime("%Y-%m-%d",time.gmtime())
    with lock:
        if day!=budget_day:
            budget_day=day;budget_spent=0
        allowed=min(maximum,max(0,DAILY_CREDIT_CAP-budget_spent-budget_reserved)//cost)
        budget_reserved+=allowed*cost
        return allowed
def settle_budget(reserved,used):
    global budget_reserved,budget_spent
    with lock:
        budget_reserved=max(0,budget_reserved-reserved)
        budget_spent+=used
def normalize_target(value):
    if not isinstance(value,str) or len(value)>2048: return None
    value=value.strip()
    if re.fullmatch(r"@?[a-zA-Z0-9._]{1,30}",value):
        name=value.lstrip("@").lower()
        if name in ("p","reel","reels","explore","accounts","stories","direct","highlights"): return None
        return ("instagram-story","https://www.instagram.com/stories/"+name+"/","@"+name,20,2)
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://",value): value="https://"+value
    try:
        u=urllib.parse.urlsplit(value)
        if u.scheme not in ("https","http") or u.username or u.password or u.port is not None or u.fragment: return None
        host=(u.hostname or "").lower()
        path=u.path
    except ValueError: return None
    if not re.fullmatch(r"/[a-zA-Z0-9@._/-]+/?",path) or "//" in path or any(p in (".","..") for p in path.split("/")): return None
    p=path.strip("/").split("/")
    if host in ("instagram.com","www.instagram.com","m.instagram.com"):
        base="https://www.instagram.com/"
        if len(p)==2 and p[0] in ("p","reel") and re.fullmatch(r"[a-zA-Z0-9_-]{1,100}",p[1]):
            return ("instagram",base+p[0]+"/"+p[1]+"/","Instagram "+("Reel" if p[0]=="reel" else "Post"),1 if p[0]=="reel" else 20,1)
        if len(p)==3 and p[:2]==["stories","highlights"] and p[2].isdigit():
            return ("instagram-highlight",base+"/".join(p)+"/","Instagram Highlights",20,2)
        if len(p) in (2,3) and p[0]=="stories" and (len(p)==2 or p[2].isdigit()):
            if p[1].lower() in ("highlights","stories"): return None
            name=normalize_target(p[1])
            if not name:return None
            return (name[0],name[1]+(p[2]+"/" if len(p)==3 else ""),name[2],1 if len(p)==3 else 20,2)
        if len(p)==1:return normalize_target(p[0])
    if host in ("tiktok.com","www.tiktok.com","m.tiktok.com") and len(p)==3 and p[0].startswith("@") and p[1]=="video" and p[2].isdigit():
        return ("tiktok","https://www.tiktok.com/"+"/".join(p),"TikTok",1,1)
    if host in ("x.com","www.x.com","twitter.com","www.twitter.com") and len(p)==3 and p[1]=="status" and p[2].isdigit():
        return ("x","https://x.com/"+"/".join(p),"X",20,1)
    if host in ("pinterest.com","www.pinterest.com") and len(p)==2 and p[0]=="pin" and p[1].isdigit():
        return ("pinterest","https://www.pinterest.com/"+"/".join(p)+"/","Pinterest",20,1)
    if host=="pin.it" and len(p)==1 and re.fullmatch(r"[a-zA-Z0-9]+",p[0]):
        return ("pinterest","https://pin.it/"+p[0],"Pinterest",20,1)
    if host=="t.me" and len(p)==2 and p[1].isdigit() and re.fullmatch(r"[a-zA-Z0-9_]{1,64}",p[0]):
        return ("telegram","https://t.me/"+"/".join(p),"Telegram",20,2)
    return None
def resolve_available(target,maximum):
    # Provider reserves 2 credits for each requested item. A 402 does not charge.
    for limit in range(maximum,0,-1):
        try: return provider_payload(target,limit),limit
        except urllib.error.HTTPError as e:
            if e.code!=402 or limit==1: raise
            e.close()
    raise ValueError("No credits")
def provider_payload(target, maximum):
    key=os.getenv("GIS_KEY","").strip()
    if not key: raise RuntimeError("Missing provider key")
    req=urllib.request.Request("https://developers.getinsaver.com/v1/resolve",
        data=json.dumps({"service":target[0],"url":target[1],"max_results":maximum}).encode(),
        headers={"Authorization":"Bearer "+key,"Content-Type":"application/json","Accept":"application/json","User-Agent":"StoryDrop/1.0"},
        method="POST")
    with opener.open(req,timeout=130) as response:
        raw=response.read(2*1024*1024+1)
        if len(raw)>2*1024*1024: raise ValueError("Oversize response")
        return json.loads(raw)
def stories(target):
    service,name,label,maximum,cost=target
    key=(service,name)
    with lock:
        found=lookup_cache.get(key)
        if found and found[0]>time.monotonic() and all(not i["available"] or i["preview"].rsplit("/",1)[-1] in cache for i in found[1]["items"]): return 200,found[1]
    allowed=reserve_budget(cost,maximum)
    if not allowed: return 429,{"error":"بلغت الخدمة الحد اليومي، حاول لاحقاً"}
    used=allowed*cost # conservative if upstream outcome is unknown
    try:
        data,limit=resolve_available(target,allowed)
        if data.get("ok") is not True or data.get("service")!=service or not isinstance(data.get("items"),list):
            raise ValueError("Invalid response schema")
        rows=data["items"]
        used=min(allowed*cost,max(0,int(data.get("credits_used",len(rows)*cost))))
        print("GIS_RESULT",len(rows),"credits",data.get("credits_used"),"request_limit",limit,flush=True)
        def make_item(pair):
            index,row=pair
            row=row if isinstance(row,dict) else {"value":row}
            kind=str(row.get("type","unknown"))
            url=row.get("url")
            item={"index":index+1,"type":kind,"available":False}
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
        metadata=data.get("metadata")
        author=metadata.get("author") if isinstance(metadata,dict) else None
        if not isinstance(author,str) or len(author)>150 or author.startswith(("http:","https:")): author=None
        result={"label":label,"items":items,"limit_reached":len(rows)>=limit and maximum>1}
        print("GIS_ALL_CHECK",len(rows),"ready",sum(i["available"] for i in items),"limit",limit,flush=True)
        with lock: lookup_cache[key]=(time.monotonic()+300,result)
        return 200,result
    except urllib.error.HTTPError as e:
        if e.code in (400,401,402,403,422,429): used=0
        detail="unknown"
        try:
            body=json.loads(e.read(4096))
            code=str(body.get("code",""))
            if re.fullmatch(r"[A-Z0-9_]{1,80}",code): detail=code
        except Exception: pass
        print("GIS_HTTP",e.code,"code",detail,"content_type",e.headers.get_content_type(),flush=True)
        messages={400:"تعذر قبول رابط الحساب",401:"الخدمة غير متاحة حالياً",402:"الخدمة غير متاحة حالياً، حاول لاحقاً",403:"تعذر الوصول إلى الستوري حالياً",422:"لا توجد ستوري عامة متاحة أو تعذر الوصول للحساب",429:"خدمة الستوري مشغولة حالياً"}
        return (e.code if e.code in messages else 502),{"error":messages.get(e.code,"خدمة جلب الستوري غير متاحة")}
    except Exception as e:
        print("GIS_ERROR",type(e).__name__,flush=True)
        return 502,{"error":"تعذر الاتصال بخدمة المحتوى"}
    finally:
        settle_budget(allowed*cost,used)
def startup_probe():
    # No paid lookup on restart; deterministic range/metadata smoke checks only.
    print("STORYDROP_ALL_ENABLED max_results=20",flush=True)
    try:
        import imageio_ffmpeg
        exe=imageio_ffmpeg.get_ffmpeg_exe()
        path=os.path.join(MEDIA_DIR,"poster_test.mp4")
        subprocess.run([exe,"-v","error","-f","lavfi","-i","color=c=purple:s=160x284:r=10","-t","0.5","-c:v","mpeg4","-y",path],timeout=12,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        b=make_poster("poster_test",path)
        print("POSTER_SMOKE_OK",len(b),flush=True)
        for f in (path,os.path.join(MEDIA_DIR,"poster_test.jpg")):
            try: os.unlink(f)
            except OSError: pass
    except Exception as e: print("POSTER_SMOKE_FAIL",type(e).__name__,flush=True)
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
opener=urllib.request.build_opener(NoRedirect())
poster_slots=threading.BoundedSemaphore(2)
poster_lock=threading.Lock()
def make_poster(token,path):
    target=os.path.join(MEDIA_DIR,token+".jpg")
    if os.path.isfile(target):
        with open(target,"rb") as f: return f.read(512*1024)
    if not poster_slots.acquire(timeout=12): raise TimeoutError("Poster busy")
    try:
        import imageio_ffmpeg
        exe=imageio_ffmpeg.get_ffmpeg_exe()
        cmd=[exe,"-hide_banner","-loglevel","error","-nostdin","-protocol_whitelist","file,pipe","-threads","1","-ss","0.15","-i",path,"-frames:v","1","-vf","scale=360:640:force_original_aspect_ratio=decrease","-threads","1","-q:v","4","-f","image2pipe","-vcodec","mjpeg","pipe:1"]
        result=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=12,check=True)
        b=result.stdout
        if not b:
            del cmd[cmd.index("-ss"):cmd.index("-ss")+2]
            b=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,timeout=12,check=True).stdout
        if not b.startswith(b"\xff\xd8") or len(b)>512*1024: raise ValueError("Invalid poster")
        with poster_lock:
            with open(target,"wb") as f:f.write(b)
        return b
    finally: poster_slots.release()
class Handler(BaseHTTPRequestHandler):
    def send(self, code, body, mime):
        self.send_response(code);self.send_header("Content-Type",mime);self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.send_header("X-Content-Type-Options","nosniff")
        if urllib.parse.urlsplit(self.path).path.startswith("/api/") or (mime.startswith("text/html") and not seo.index_enabled()): self.send_header("X-Robots-Tag","noindex, nofollow")
        self.end_headers()
        if self.command!="HEAD": self.wfile.write(body)
    def j(self,code,data):
        if self.headers.get("Accept-Language","").lower().split(",")[0].startswith("en"): data=i18n.response_en(data)
        self.send(code,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def do_HEAD(self):
        return self.do_GET()
    def do_POST(self):
        if self.path!="/api/resolve": return self.j(404,{"error":"غير موجود"})
        ip=current_ip(self)
        if not allow_request(ip): return self.j(429,{"error":"حاول بعد قليل"})
        try:
            length=int(self.headers.get("Content-Length","0"))
            if not 0<length<=8192 or self.headers.get_content_type()!="application/json": raise ValueError()
            payload=json.loads(self.rfile.read(length))
            target=normalize_target(payload.get("value"))
            token=payload.get("token")
        except Exception: return self.j(400,{"error":"طلب غير صالح"})
        if not target: return self.j(400,{"error":"الرابط أو اسم المستخدم غير مدعوم"})
        if not os.getenv("TURNSTILE_SECRET_KEY") or not os.getenv("TURNSTILE_SITE_KEY") or not os.getenv("TURNSTILE_HOSTNAME"):
            return self.j(503,{"error":"التحقق الأمني غير مفعّل بعد"})
        if not verify_human(token): return self.j(403,{"error":"أعد التحقق الأمني قبل البحث"})
        key=target[:2]
        with lock:
            f=inflight.get(key)
            if f is None:
                if not slots.acquire(False): return self.j(429,{"error":"الخدمة مشغولة، حاول بعد قليل"})
                f=workers.submit(stories,target)
                inflight[key]=f
                owner=True
            else: owner=False
        if owner:
            def done(future):
                with lock: inflight.pop(key,None)
                slots.release()
            f.add_done_callback(done)
        try: code,result=f.result(timeout=240)
        except Exception: return self.j(502,{"error":"تعذر تجهيز المحتوى"})
        return self.j(code,result)
    def do_GET(self):
        p=urllib.parse.urlsplit(self.path)
        q=urllib.parse.parse_qs(p.query)
        if p.path in seo.ROUTES: return self.send(200,seo.render(PAGE,p.path).encode(),"text/html; charset=utf-8")
        if p.path=="/robots.txt": return self.send(200,seo.robots().encode(),"text/plain; charset=utf-8")
        if p.path=="/sitemap.xml": return self.send(200,seo.sitemap().encode(),"application/xml; charset=utf-8")
        if p.path=="/api/config": return self.j(200,{"sitekey":os.getenv("TURNSTILE_SITE_KEY","") if os.getenv("TURNSTILE_SECRET_KEY") and os.getenv("TURNSTILE_HOSTNAME") else ""})
        if p.path=="/api/status": return self.j(200,{"service":"StoryDrop","status":"online"})
        now=time.monotonic()
        with lock:
            for k,v in list(cache.items()):
                if v[1]<now:
                    cache.pop(k,None)
                    for file in (v[0],v[0]+".jpg"):
                        try: os.unlink(file)
                        except OSError: pass
            for k,v in list(lookup_cache.items()):
                if v[0]<now: lookup_cache.pop(k,None)
            for k,v in list(last.items()):
                if now-v>60: last.pop(k,None)
        if p.path in ("/api/stories","/api/resolve"): return self.j(405,{"error":"استخدم التحقق الأمني عبر صفحة الموقع"})
        if p.path.startswith("/api/poster/"):
            token=p.path.rsplit("/",1)[-1]
            if not re.fullmatch(r"[a-f0-9]{32}",token): return self.j(404,{"error":"غير موجود"})
            with lock: item=cache.get(token)
            if not item or item[2]!="video/mp4": return self.j(404,{"error":"غير موجود"})
            try:
                b=make_poster(token,item[0])
                return self.send(200,b,"image/jpeg")
            except Exception as e:
                print("POSTER_ERROR",type(e).__name__,flush=True)
                return self.j(502,{"error":"تعذر استخراج الغلاف"})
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
            self.send_header("X-Robots-Tag","noindex, nofollow, noarchive")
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
