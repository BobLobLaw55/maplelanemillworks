#!/usr/bin/env python3
"""Builds the v2 pages from shared pieces. Run from the v2 folder."""
import re

PHONE, TEL, SMS = "(607) 742-1107", "tel:+16077421107", "sms:+16077421107"
EMAIL = "maplelanemillworks222@gmail.com"
STORE = "https://maplelanemillworks.com/products/"

ICONS = {
 "Home": '<path d="M3 11l9-7 9 7v9h-6v-6H9v6H3z"/>',
 "Custom": '<path d="M4 20h16M6 20V8h12v12M9 12h6"/>',
 "Shop": '<path d="M5 8h14l-1 12H6zM9 8a3 3 0 016 0"/>',
 "Work": '<rect x="3" y="5" width="18" height="14"/><path d="M3 16l5-5 4 4 3-3 6 6"/>',
 "Story": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
}
PAGES = {"Home": "index.html", "Custom": "custom.html", "Shop": "shop.html", "Work": "gallery.html", "Story": "story.html"}

def head(title, desc, three=False):
    imp = ('<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",'
           '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>\n') if three else ""
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#2a221d">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
{imp}</head>
<body>
<header class="masthead"><a href="index.html"><img src="assets/logo.png" alt="Maple Lane Millworks home"></a></header>
<main>
'''

def tail(current, script=""):
    tabs = "".join(
        f'<a href="{PAGES[n]}"{" aria-current=\"page\"" if n == current else ""}><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">{ICONS[n]}</svg>{n}</a>'
        for n in PAGES)
    return f'''</main>
<footer>
  <div class="wrap">
    <h2>Start a project</h2>
    <p>Send a photo of the space and rough measurements. Jacob will get back to you with ideas and a price.</p>
    <p><a href="{TEL}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a><br>Athens, PA</p>
  </div>
</footer>
<div class="tabs"><nav aria-label="Main">{tabs}</nav></div>
{script}
</body>
</html>
'''

BA_SCRIPT = '''<script>
document.querySelectorAll('.ba').forEach(ba=>{
  const set=x=>{const r=ba.getBoundingClientRect();const p=Math.max(0,Math.min(100,(x-r.left)/r.width*100));ba.style.setProperty('--x',p+'%')};
  let on=false;
  ba.addEventListener('pointerdown',e=>{on=true;ba.setPointerCapture(e.pointerId);set(e.clientX)});
  ba.addEventListener('pointermove',e=>{if(on)set(e.clientX)});
  ba.addEventListener('pointerup',()=>on=false);ba.addEventListener('pointercancel',()=>on=false);
  ba.addEventListener('keydown',e=>{const v=parseFloat(getComputedStyle(ba).getPropertyValue('--x'))||50;
    if(e.key==='ArrowLeft')ba.style.setProperty('--x',Math.max(0,v-5)+'%');if(e.key==='ArrowRight')ba.style.setProperty('--x',Math.min(100,v+5)+'%')});
});
</script>'''

def ba(before, after, alt_b, alt_a):
    return (f'<div class="ba" tabindex="0" role="slider" aria-label="Drag to compare before and after" aria-valuemin="0" aria-valuemax="100">'
            f'<img src="{before}" alt="{alt_b}"><img class="after" src="{after}" alt="{alt_a}">'
            f'<span class="line"></span><span class="knob"></span><span class="tag l">Before</span><span class="tag r">After</span></div>')

# ---------- products ----------
BOARDS3D = [
  dict(id="lcb", name="Cherry and sapele cutting board", price="16×20 $125", h="large-cutting-board-4",
       text="Sapele and cherry strips with a juice groove all the way around. Big enough to carve a roast on.",
       spec="{size:[20,1.5,16],top:'assets/3d/lcb_top.jpg',side:'assets/3d/lcb_side.jpg',end:'assets/3d/lcb_end.jpg',dist:2.2}"),
  dict(id="emb", name="Embellished walnut cutting board", price="12×16 $160 &nbsp; 16×20 $210", h="embellished-black-walnut-cutting-board",
       text="Black walnut with hand-fitted wood plugs and arches cut through the top. Finished with a food-safe oil.",
       spec="{size:[16,1.25,12],top:'assets/3d/emb_top.jpg',side:'assets/3d/emb_side.jpg',end:'assets/3d/emb_end.jpg',dist:2.2}"),
  dict(id="chz", name="Maple and walnut cheese block", price="6½×12 $45", h="cheese-block-3",
       text="Alternating maple and black walnut strips, sanded and finished by hand. Every block comes out a little different.",
       spec="{size:[12,1.4,6.5],top:'assets/3d/chz_top.jpg',side:'assets/3d/chz_side.jpg',end:'assets/3d/chz_end.jpg',dist:2.15,yaw:0.4}"),
]
CHARC = [
  ("walnut-charcuterie", "Black walnut", "from $80", "black-walnut-charcuterie-board"),
  ("cherry-charcuterie", "Cherry", "from $60", "cherry-charcuterie-board"),
  ("curly-maple-charcuterie", "Curly maple", "from $65", "curly-maple-charcuterie-board"),
  ("sapele-charcuterie", "Ribbon-sawn sapele", "from $65", "ribbon-sawn-sapele-charcuterie-board"),
  ("hickory-charcuterie", "Rustic hickory", "from $55", "rustic-hickory-charcuterie-board"),
  ("sap-walnut-charcuterie", "Sap-stained walnut", "from $60", "rustic-sap-stained-walnut-charcuterie-board"),
]
WALL = [
  ("walnut-peg", "Walnut peg shelf", "from $40", "black-walnut-hanging-peg-shelf"),
  ("cherry-peg", "Cherry peg shelf", "from $25", "cherry-hanging-peg-shelf"),
  ("walnut-towel", "Walnut towel bar", "from $40", "black-walnut-towel-bar"),
  ("walnut-sapele-cheese", "Walnut and sapele cheese block", "$50", "cheese-block-2"),
]

def card(img, name, price, h, cls=""):
    return f'<a href="{STORE}{h}"><img src="assets/cut/{img}.webp" alt="{name}" loading="lazy"><strong>{name}</strong><span>{price}</span></a>'

def mount_script(items):
    calls = "\n".join(f"go('{b['id']}',{b['spec']});" for b in items)
    return f'''<script type="module">
import {{mountBoard}} from './turn3d.js';
const go=(id,spec)=>{{const el=document.getElementById(id);if(!el)return;el.addEventListener('pointerdown',()=>el.classList.add('touched'),{{once:true}});
  new IntersectionObserver((e,o)=>{{if(e[0].isIntersecting){{o.disconnect();try{{window[id]=mountBoard(el,spec)}}catch(err){{el.innerHTML='<img src="'+spec.top+'" alt="" style="width:100%;height:100%;object-fit:cover">'}}}}}},{{rootMargin:'300px'}}).observe(el)}};
{calls}
</script>'''

REELS_SCRIPT = """<script>
const vids=[...document.querySelectorAll('.clips video')];
const io=new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;if(e.isIntersecting){v.play().catch(()=>{})}else v.pause()}),{threshold:.5});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches)vids.forEach(v=>io.observe(v));
const P=document.getElementById('player'),PV=document.getElementById('pv');
document.getElementById('fullreel').onclick=()=>{P.classList.add('open');document.body.style.overflow='hidden';PV.play().catch(()=>{})};
const shut=()=>{PV.pause();P.classList.remove('open');document.body.style.overflow=''};
document.getElementById('pclose').onclick=shut;document.addEventListener('keydown',e=>{if(e.key==='Escape'&&P.classList.contains('open'))shut()});
</script>"""
# ---------- home ----------
home = head("Maple Lane Millworks | Custom cabinets and millwork, Athens, PA",
            "Custom kitchens, vanities, bars and built-ins, plus handmade cutting boards, from Jacob Brennan's shop in Athens, Pennsylvania.", three=True)
home += f'''<section class="hero"><div class="hero-in">
  <video src="assets/hero.mp4" poster="assets/hero-poster.jpg" autoplay muted loop playsinline aria-label="Jacob cutting and fitting parts in the shop"></video>
  <div class="wrap intro">
    <h1>Cabinets and millwork, built in our shop in Athens, PA</h1>
    <p>Kitchens, vanities, bars, mudrooms and pantries, made to fit your house. We build it, finish it and install it.</p>
    <a class="call" href="{TEL}">{PHONE}<small>Call or text Jacob about your project</small></a>
    <p class="or">Or email <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  </div>
</div></section>

<section class="band reels">
  <div class="wrap">
    <h2>In the shop</h2>
    <div class="clips">
      <figure><video src="assets/clip-cut.mp4" poster="assets/clip-cut.jpg" muted loop playsinline preload="none" aria-label="Milling and measuring parts"></video><figcaption>Milling</figcaption></figure>
      <figure><video src="assets/clip-build.mp4" poster="assets/clip-build.jpg" muted loop playsinline preload="none" aria-label="Clamping and routing door panels"></video><figcaption>Assembly</figcaption></figure>
      <figure><video src="assets/clip-door.mp4" poster="assets/clip-door.jpg" muted loop playsinline preload="none" aria-label="Close-up of a finished oak door and its hardware"></video><figcaption>Finished doors</figcaption></figure>
    </div>
    <button type="button" class="textlink" id="fullreel">Watch the full video with sound</button>
  </div>
</section>

<section class="band">
  <div class="wrap">
    <h2>Recent work</h2>
    <div class="mosaic"><a href="gallery.html#farm"><img src="assets/k1.jpg" alt="Farm style kitchen" loading="lazy"><span>Farm style kitchen</span></a><a href="gallery.html#refacing"><img src="assets/k12.jpg" alt="Kitchen refacing" loading="lazy"><span>Kitchen refacing</span></a><a href="gallery.html#walnut-bar"><img src="assets/b3.jpg" alt="Black walnut bar" loading="lazy"><span>Black walnut bar</span></a><a href="gallery.html#maple"><img src="assets/k7.jpg" alt="Maple kitchen" loading="lazy"><span>Maple kitchen</span></a><a href="gallery.html#lockers"><img src="assets/i2.jpg" alt="Locker cabinet" loading="lazy"><span>Locker cabinet</span></a><a href="gallery.html#cherry-vanity"><img src="assets/h1.jpg" alt="Cherry vanity" loading="lazy"><span>Cherry vanity</span></a><a href="gallery.html#mantel"><img src="assets/i4.jpg" alt="Mantel and built-ins" loading="lazy"><span>Mantel and built-ins</span></a><a href="gallery.html#table"><img src="assets/f1.jpg" alt="Mid-century table" loading="lazy"><span>Mid-century table</span></a><a href="gallery.html#pantry"><img src="assets/i3.jpg" alt="Pantry" loading="lazy"><span>Pantry</span></a></div>
    <p style="margin-top:22px"><a href="gallery.html">See every project and the story behind it</a></p>
  </div>
</section>

<section class="band">
  <div class="wrap split">
    <div class="stage" id="lcb"><span class="hint">Drag to turn</span></div>
    <div>
      <h2 style="margin-top:20px">Boards and shelves</h2>
      <p class="quiet">Cutting boards, charcuterie boards and shelves from the same shop.</p>
      <a class="buy" href="shop.html">Visit the shop</a>
    </div>
  </div>
</section>

<div class="player" id="player" role="dialog" aria-modal="true" aria-label="Shop video">
  <video id="pv" src="assets/reel-full.mp4" playsinline controls preload="none"></video>
  <button type="button" id="pclose">Close</button>
</div>
'''
home += tail("Home", REELS_SCRIPT + mount_script(BOARDS3D[:1]))
open("index.html", "w").write(home)

# ---------- shop ----------
shop = head("Shop | Maple Lane Millworks", "Handmade cutting boards, charcuterie boards, cheese blocks, shelves and towel bars from Athens, PA.", three=True)
shop += '<section class="wrap pagehead"><h1>Shop</h1><p class="measure">Cutting boards, serving boards and shelves, made in the shop between cabinet jobs. Every purchase goes through our online store.</p></section>\n'
for b in BOARDS3D:
    shop += f'''<article class="piece"><div class="wrap split">
  <div class="stage" id="{b["id"]}"><span class="hint">Drag to turn</span></div>
  <div><h2>{b["name"]}</h2><p class="price">{b["price"]}</p><p class="quiet">{b["text"]}</p><a class="buy" href="{STORE}{b["h"]}">Buy on our store</a></div>
</div></article>
'''
shop += f'''<section class="band"><div class="wrap"><h2>Charcuterie boards</h2><p class="lede">Each board comes with two metal handles. Sizes and finishes are on the store page.</p>
<div class="grid">{"".join(card(*c) for c in CHARC)}</div></div></section>
<section class="band"><div class="wrap"><h2>Shelves, bars and blocks</h2>
<div class="grid">{"".join(card(*c) for c in WALL)}</div>
<p style="margin-top:28px">Serving trays, mirrors, picture frames and lumber are on the store too. <a href="https://maplelanemillworks.com/collections/all">See all 108 pieces</a></p></div></section>
'''
shop += tail("Shop", mount_script(BOARDS3D))
open("shop.html", "w").write(shop)

# ---------- custom ----------
KINDS = [("Kitchens","assets/k7.jpg","maple"),("Vanities","assets/h1.jpg","cherry-vanity"),("Bars","assets/b3.jpg","walnut-bar"),
         ("Mudrooms and lockers","assets/i2.jpg","lockers"),("Pantries","assets/i3.jpg","pantry"),("Tables","assets/f1.jpg","table")]
custom = head("Custom work | Maple Lane Millworks", "Custom kitchens, vanities, bars, mudrooms, pantries and tables built in Athens, PA.")
custom += f'''<section class="wrap pagehead"><h1>Built for your house</h1><p class="measure">Cabinets and furniture sized to your room, built and finished in our shop, then installed.</p></section>
<section class="band" style="border-top:0;padding-top:20px"><div class="wrap">
<div class="grid">{"".join(f'<a href="gallery.html#{a}"><img class="photo" src="{i}" alt="{n}" loading="lazy"><strong>{n}</strong></a>' for n,i,a in KINDS)}</div>
</div></section>
<section class="band"><div class="wrap split">
  <div>
    <h2>How a project goes</h2>
    <ol class="steps">
      <li><strong>Send photos and rough measurements</strong>Text or email the space and what you have in mind.</li>
      <li><strong>Talk it through with Jacob</strong>Wood, finish, layout and a price.</li>
      <li><strong>We build it in the shop</strong>Cut, assembled and finished in Athens.</li>
      <li><strong>Delivery and install</strong>“The last step was installing everything.”</li>
    </ol>
  </div>
  <div>
    <h3 style="font-size:28px;margin:24px 0 10px">Get started</h3>
    <p class="quiet">The fastest way is a text with a couple of photos.</p>
    <div class="actions">
      <a class="main" href="{SMS}">Text photos to Jacob</a>
      <a href="{TEL}">Call {PHONE}</a>
      <a href="mailto:{EMAIL}?subject=Custom%20project">Email us</a>
    </div>
  </div>
</div></section>
<section class="band"><div class="wrap">
  <h2>Have old cabinets?</h2>
  <p class="lede">If the boxes are still in decent shape, we can build new doors and drawer fronts and paint the rest. Drag the line.</p>
  {ba("assets/k13.jpg","assets/k12.jpg","Kitchen before refacing","Kitchen after refacing")}
</div></section>
'''
custom += tail("Custom", BA_SCRIPT)
open("custom.html", "w").write(custom)

# ---------- story ----------
story = head("Our shop | Maple Lane Millworks", "Maple Lane Millworks is Jacob Brennan's cabinet and millwork shop in Athens, Pennsylvania.")
story += f'''<section class="wrap pagehead"><h1>The shop in Athens</h1><p class="measure">Maple Lane Millworks is a cabinet-making and architectural millwork shop run by Jacob Brennan in Athens, Pennsylvania.</p></section>
<section class="band" style="border-top:0;padding-top:16px"><div class="wrap">
  <figure><img src="assets/shop2.jpg" alt="Cabinet boxes and parts in progress on the shop floor" style="width:100%;aspect-ratio:3/2;object-fit:cover"></figure>
  <p class="said" style="margin-top:18px">“Sometimes our shop seems big. Sometimes not so much.”</p>
  <p class="by">Jacob, on Facebook</p>
</div></section>
<section class="band"><div class="wrap crewrow">
  <figure class="crew"><img src="assets/maker-shop.jpg" alt="Jacob cutting a panel on the table saw" loading="lazy"></figure>
  <div><h2>Built by hand</h2><p class="measure">Kitchens, vanities, bars, built-ins, doors and smaller pieces like cutting boards and shelves. Most of it is built here and sent out, so Jacob doesn't always see the finished room.</p>
  <p class="said">“Luckily, I have some customers who have been kind enough to send me pictures after their project is finished.”</p></div>
</div></section>
<section class="band"><div class="wrap">
  <h2>Wood from home</h2>
  <p class="lede">The barn boards on the back of this kitchen island came off a barn on our property.</p>
  <img src="assets/k1.jpg" alt="Farm kitchen island with barn wood back panel" loading="lazy" style="width:100%;aspect-ratio:3/2;object-fit:cover">
</div></section>
'''
story += tail("Story")
open("story.html", "w").write(story)

# ---------- gallery (reuse project markup) ----------
g = open("gallery.html").read()
projects = re.findall(r'<article class="project".*?</article>', g, re.S)
fixed = []
for p in projects:
    if 'id="refacing"' in p:
        p = re.sub(r'<div class="ba".*?</div><div class="toggle".*?</div>',
                   ba("assets/k13.jpg","assets/k12.jpg","Before: orange oak cabinets","After: painted cabinets and new doors"), p, flags=re.S)
    fixed.append(p)
walk = '''<div class="walk" id="walk" role="dialog" aria-modal="true" aria-label="Project photos">
<div class="stage-w" id="stage"></div>
<div class="head"><span id="wtitle"></span><button type="button" id="wclose">Close</button></div>
<div class="foot"><button type="button" id="wprev">Back</button><span id="wcount"></span><button type="button" id="wnext">Next</button></div>
</div>'''
wscript = '''<script>
const W=document.getElementById('walk'),S=document.getElementById('stage'),C=document.getElementById('wcount'),T=document.getElementById('wtitle');let list=[],i=0,opener=null;
function draw(){[...S.children].forEach((im,k)=>im.classList.toggle('on',k===i));C.textContent=(list[i].label?list[i].label+', ':'')+'photo '+(i+1)+' of '+list.length}
function open(items,title,el){opener=el;list=items;i=0;S.innerHTML='';items.forEach(it=>{const im=new Image();im.src=it.src;im.alt=title+(it.label?' ('+it.label.toLowerCase()+')':'');S.appendChild(im)});T.textContent=title;W.classList.add('open');document.body.style.overflow='hidden';draw();document.getElementById('wclose').focus()}
function step(d){i=(i+d+list.length)%list.length;draw()}
function close(){W.classList.remove('open');document.body.style.overflow='';opener&&opener.focus()}
document.querySelectorAll('[data-walk]').forEach(el=>el.addEventListener('click',()=>open(JSON.parse(el.dataset.walk),el.dataset.title,el)));
wnext.onclick=()=>step(1);wprev.onclick=()=>step(-1);wclose.onclick=close;
document.addEventListener('keydown',e=>{if(!W.classList.contains('open'))return;if(e.key==='Escape')close();if(e.key==='ArrowRight')step(1);if(e.key==='ArrowLeft')step(-1)});
let x0=null;S.addEventListener('touchstart',e=>x0=e.touches[0].clientX,{passive:true});S.addEventListener('touchend',e=>{if(x0===null)return;const dx=e.changedTouches[0].clientX-x0;if(Math.abs(dx)>40)step(dx<0?1:-1);x0=null});
</script>'''
gal = head("Our work | Maple Lane Millworks", "Kitchens, bars, vanities and built-ins from Maple Lane Millworks, with Jacob's notes on each one.")
gal += '<section class="wrap pagehead"><h1>Our work</h1><p class="measure">Kitchens, bars, vanities and built-ins from the shop, with Jacob\'s own notes from Facebook. Tap a photo to see the rest.</p></section>\n'
gal += "\n".join(fixed) + "\n" + walk
gal += tail("Work", BA_SCRIPT + wscript)
open("gallery.html", "w").write(gal)
print("built")
