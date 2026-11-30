# Map 02 clean-up (client request, 29 Nov 2026): the map was overloaded.
# Removed: walking-minute system (catchment network, minute labels, A->B routes, walk-time popup),
# proposed street trees on Map 02, PedestrianCatch box, long descriptions.
# Kept: pedestrian movement surface + moving pedestrians + corridors. No point layer on by default.
# Runs in place on template_v4.html after patch_v4.py and patch_v4_existing.py.
import re
P = r'C:\GIS\Madinah_Map\web_v4\template_v4.html'
s = open(P, encoding='utf-8').read()

def R(a, b):
    global s
    assert a in s, 'missing: ' + a[:80]
    s = s.replace(a, b, 1)

def RX(pat, b):
    global s
    s2, n = re.subn(pat, b, s, count=1, flags=re.S)
    assert n == 1, 'regex missing: ' + pat[:80]
    s = s2

# defaults: no points, no trees, no minutes / catchment
R("show={sites2:true,ctrips:true,umb2:false,stree2:true,cmin:true,trips:true,corr:true,catch:true,",
  "show={sites2:false,ctrips:true,umb2:false,stree2:false,cmin:false,trips:true,corr:true,catch:false,")

# left panel: short intro, hide walking-time tools and the PedestrianCatch box (DOM kept so scripts still run)
RX(r'<ul class="pts">\s*<li><b>Where people walk</b>, modelled from open data</li>\s*<li><b>Click</b> anywhere to see walking minutes</li>\s*</ul>',
   '<ul class="pts"><li>Where people walk, modelled from open data</li></ul>')
RX(r'(\s*)<h3>Point.to.point walking time</h3>', r'\1<div style="display:none"><h3>Point-to-point walking time</h3>')
R('<div id="d2" style="display:none"></div>', '</div><div id="d2" style="display:none"></div>')
RX(r'<h3>Cross.check · PedestrianCatch</h3>\s*<div class="card method" id="pcbox"></div>',
   '<div id="pcbox" style="display:none"></div>')

# KPI cards: drop the two walking-minute cards
RX(r",\s*\{v:fmt\(cv\.haram\['10'\],1\).*?k:'#38bdf8'\}\]\);", "]);")

# layer toggles: only movement, points and walkers
RX(r"const T2=\[.*?\['pcp','PedestrianCatch timed points'\]\];",
   "const T2=[['pmi','Pedestrian movement (colour)'],['ctrips',`People walking across the city`],['trips','Pedestrians walking to the Haram'],['corr','Busy street corridors'],['sites2','Bus stations / stops and malls']];")

# click popup: movement score only (no walking minutes, no walk-to-shade button)
RX(r"\n\s*\$\{timesHTML\(walkTimes\(e\.lngLat\)\)\}<div style=\"margin-top:8px;display:flex;gap:6px\"><button class=\"btn\" onclick=\"exploreCool.*?</button></div></div>`\)\.addTo\(map2\)",
   "</div>`).addTo(map2)")

# legend: movement ramp, corridors, walkers; points only when switched on
RX(r"\$\('lg2'\)\.innerHTML=`<h4>Pedestrian movement</h4>.*?Shopping mall</div>`;",
   """function renderLegend2(){$('lg2').innerHTML=`<h4>Pedestrian movement</h4><div class="ramp" style="background:linear-gradient(90deg,#ffd166,#ec6a4c 25%,#a3307e 45%,#5b2a86 70%,#2a2350)"></div><div class="rampl"><span>Very low</span><span>Medium</span><span>Very high</span></div><div class="sep"></div>
  ${show.corr?`<div class="lg"><span class="sw l" style="background:#fff"></span>Busy street corridor</div><div class="lg"><span class="sw l" style="background:#7dd3fc"></span>Footpath / pedestrian way</div>`:''}
  ${show.trips?`<div class="lg"><span class="sw c" style="background:#fff7d6;box-shadow:0 0 6px #ffd166"></span>Pedestrian walking to the Haram</div>`:''}${show.ctrips?`<div class="lg"><span class="sw c" style="background:#cffafe;box-shadow:0 0 6px #67e8f9"></span>Pedestrian walking in the city</div>`:''}
  ${show.sites2?`<div class="sep"></div><div class="lg"><span class="sw c" style="background:${CAT.Bus.c}"></span>Bus station / stop</div><div class="lg"><span class="sw c" style="background:${CAT.Mall.c}"></span>Shopping mall</div>`:''}`}
renderLegend2();""")
R("vis('umb2',show.umb2);vis('stree2',show.stree2)}", "vis('umb2',show.umb2);vis('stree2',show.stree2);renderLegend2()}")

# print/PNG legend: no route rows on Map 02
R(",['#22c55e','Cool route A→B'],['#f43f5e','Route in hot zone']]", "]")

# ---------- 2nd round (29 Nov 2026): slower motion, place points incl. mosques (off by default, one tick per type) ----------
# walkers about 40 % slower; corridor flow animation half speed
R("const SPEED=60,TRAIL=50;", "const SPEED=36,TRAIL=40;")
R("const d=Math.floor(now/70)%DASH.length;", "const d=Math.floor(now/150)%DASH.length;")

# place points: mosques, bus stations / stops, malls; each type its own tick box, all off at start
R("show={sites2:false,", "show={sites2:false,sM:false,sB:false,sL:false,")
R("map2.addLayer({id:'sites2',type:'circle',source:'sites',filter:['in',['get','cat'],['literal',['Bus','Mall']]],paint:{'circle-radius':['interpolate',['linear'],['zoom'],10,3,16,8],'circle-color':['match',['get','cat'],'Bus',CAT.Bus.c,CAT.Mall.c],'circle-stroke-color':'#0b1016','circle-stroke-width':1.2}});",
  "const SCOL=['match',['get','cat'],'Mosque',CAT.Mosque.c,'Bus',CAT.Bus.c,CAT.Mall.c];"
  "map2.addLayer({id:'sites2h',type:'circle',source:'sites',filter:['in',['get','cat'],['literal',[]]],paint:{'circle-radius':['interpolate',['linear'],['zoom'],10,7,16,18],'circle-color':SCOL,'circle-opacity':0.25,'circle-blur':0.6}});"
  "map2.addLayer({id:'sites2',type:'circle',source:'sites',filter:['in',['get','cat'],['literal',[]]],paint:{'circle-radius':['interpolate',['linear'],['zoom'],10,3.2,16,8],'circle-color':SCOL,'circle-stroke-color':'#ffffff','circle-stroke-width':['interpolate',['linear'],['zoom'],10,1,16,2]}});"
  "map2.addLayer({id:'sites2t',type:'symbol',source:'sites',minzoom:14.5,filter:['in',['get','cat'],['literal',[]]],layout:{'text-field':['get','name'],'text-font':['Open Sans Semibold'],'text-size':11,'text-offset':[0,1.2],'text-anchor':'top','text-optional':true},paint:{'text-color':'#ffffff','text-halo-color':'#0b1016','text-halo-width':1.4}});")
RX(r"\['sites2','Bus stations / stops and malls'\]\];",
   "['sM','Mosques'],['sB','Bus stations / stops'],['sL','Shopping malls']];")
R("vis('hex2',false);vis('sites2',show.sites2);",
  "vis('hex2',false);{const c=[show.sM&&'Mosque',show.sB&&'Bus',show.sL&&'Mall'].filter(Boolean),f=['in',['get','cat'],['literal',c]];show.sites2=c.length>0;['sites2h','sites2','sites2t'].forEach(l=>{map2.setFilter(l,f);vis(l,c.length>0)})}")
RX(r"\$\{show\.sites2\?`<div class=\"sep\"></div>.*?Shopping mall</div>`:''\}",
   "${show.sites2?`<div class=\"sep\"></div>`:''}${show.sM?`<div class=\"lg\"><span class=\"sw c\" style=\"background:${CAT.Mosque.c};border:1.5px solid #fff\"></span>Mosque</div>`:''}${show.sB?`<div class=\"lg\"><span class=\"sw c\" style=\"background:${CAT.Bus.c};border:1.5px solid #fff\"></span>Bus station / stop</div>`:''}${show.sL?`<div class=\"lg\"><span class=\"sw c\" style=\"background:${CAT.Mall.c};border:1.5px solid #fff\"></span>Shopping mall</div>`:''}")
# click on a shown point: name + type (nearest shown point within 14 px), otherwise the movement popup
R("const p=hexAt(e.lngLat.lng,e.lngLat.lat);",
  "if(show.sites2){const on={Mosque:show.sM,Bus:show.sB,Mall:show.sL};let best=null,bd=14;for(const f of D.sites.features){if(!on[f.properties.cat])continue;const q=map2.project(f.geometry.coordinates),dd=Math.hypot(q.x-e.point.x,q.y-e.point.y);if(dd<bd){bd=dd;best=f}}"
  "if(best){const k=best.properties.cat,nm={Mosque:'Mosque',Bus:'Bus station / stop',Mall:'Shopping mall'}[k];new maplibregl.Popup({maxWidth:'260px'}).setLngLat(best.geometry.coordinates).setHTML(`<div class=\"pp\"><h5>${PI[k]} ${best.properties.name||nm}</h5><div class=\"s\" style=\"color:${CAT[k].c}\">${nm}</div></div>`).addTo(map2);return}}"
  "const p=hexAt(e.lngLat.lng,e.lngLat.lat);")

# ---------- 3rd round: Quba <-> Masjid an-Nabawi walkway, many walkers both ways at random spacing ----------
# paths from quba_walk.py (two parallel footways of Quba Avenue); speed 0.8-1.2 x walking speed, 3-4 m side jitter
R("const TR=D.trips.map((t,i)=>({p:t.p,t:t.t,dur:t.t[t.t.length-1],off:(i*137.5)%900,h:0}));",
  "const TR=D.trips.map((t,i)=>({p:t.p,t:t.t,dur:t.t[t.t.length-1],off:(i*137.5)%900,h:0}));\n"
  "if(D.quba)D.quba.forEach(p0=>[0,1].forEach(dir=>{const base=dir?p0.slice().reverse():p0;for(let k=0;k<110;k++){const sp=SPEED_MS*(0.8+0.4*Math.random()),jx=(Math.random()-0.5)*0.00007,jy=(Math.random()-0.5)*0.00006,p=base.map(c=>[c[0]+jx,c[1]+jy]),t=[0];"
  "for(let i=1;i<p.length;i++)t.push(t[i-1]+Math.hypot((p[i][0]-p[i-1][0])*101200,(p[i][1]-p[i-1][1])*110900)/sp);const dur=t[t.length-1];TR.push({p,t,dur,off:Math.random()*(dur+120),h:0})}}));")

# ---------- Map 01: CSV button removed; "All layers off" button (map + panel) ----------
R('<h3>Tree plan <button class="btn" id="bcsv" style="padding:4px 8px;font-size:11px">⤓ CSV</button></h3>', '<h3>Tree plan</h3>')
RX(r"\$\('bcsv'\)\.onclick=\(\)=>\{.*?a\.click\(\)\};", "")
R('<div class="seg mopt mopt3" id="opt3"><button data-e="1">🌲 Existing trees</button></div>',
  '<div class="seg mopt mopt3" id="opt3"><button data-e="1">🌲 Existing trees</button></div>\n'
  '  <div class="seg mopt mopt4" id="opt4"><button id="boff1">⊘ All layers off</button></div>')
R('.mopt3{top:62px!important}', '.mopt3{top:62px!important}.mopt4{top:110px!important}')
R('<div class="kpis" id="k1"></div>', '<button class="btn" id="boff1b" style="margin:4px 0 10px">⊘ All layers off</button>\n    <div class="kpis" id="k1"></div>')
R("function toggle1(k,on){",
  "function allOff1(){layerOn=null;renderSteps();applyLayer();shadeOpt='none';syncShadeUI();applyShade();etOn=false;applyET();"
  "cat1On.clear();$('cat1').querySelectorAll('.chip').forEach(c=>c.classList.add('off'));applyCat1();"
  "$('t1').querySelectorAll('input').forEach(i=>{i.checked=false;toggle1(i.dataset.k,false)});"
  "document.querySelectorAll('.maplibregl-popup').forEach(x=>x.remove());renderLegend1();toast('All layers off')}\n"
  "$('boff1').onclick=allOff1;$('boff1b').onclick=allOff1;\n"
  "function toggle1(k,on){")

# ---------- Map 02: every street in Madinah + walkers on all streets (streets_walk.py) ----------
R("const TRC=(D.ctrips||[]).map(", "const TRC=(D.ctrips||[]).concat(D.swalk||[]).map(")
# visible-walker cap kept at 1600 (performance)
R("show={sites2:false,", "show={str:true,sites2:false,")
R("    map2.addLayer({id:'corr-base',",
  "    if(D.streets){const o=D.streets.o,F=D.streets.l.map(r=>{const c=[];for(let i=1;i<r.length;i+=2)c.push([o[0]+r[i]/1e5,o[1]+r[i+1]/1e5]);return{type:'Feature',properties:{p:r[0]},geometry:{type:'LineString',coordinates:c}}});\n"
  "      map2.addSource('streets2',{type:'geojson',data:{type:'FeatureCollection',features:F}});\n"
  "      map2.addLayer({id:'streets2',type:'line',source:'streets2',layout:{'line-join':'round','line-cap':'round'},paint:{'line-color':'#ffffff','line-opacity':['interpolate',['linear'],['get','p'],0,0.22,60,0.5,100,0.7],'line-width':['interpolate',['linear'],['zoom'],10,0.35,13,0.9,16,2.4]}},'lbl')}\n"
  "    map2.addLayer({id:'corr-base',")
R("vis('umb2',show.umb2);vis('stree2',show.stree2);renderLegend2()}",
  "vis('umb2',show.umb2);vis('stree2',show.stree2);if(map2.getLayer('streets2'))vis('streets2',show.str);renderLegend2()}")
R("['corr','Busy street corridors'],", "['str','All streets of Madinah'],['corr','Busy street corridors'],")
R("${show.corr?`<div class=\"lg\"><span class=\"sw l\" style=\"background:#fff\"></span>Busy street corridor</div>",
  "${show.str?`<div class=\"lg\"><span class=\"sw l\" style=\"background:#ffffff88;height:1px\"></span>Street (all of Madinah)</div>`:''}${show.corr?`<div class=\"lg\"><span class=\"sw l\" style=\"background:#fff\"></span>Busy street corridor</div>")

open(P, 'w', encoding='utf-8').write(s)
print('ok map2 clean')
