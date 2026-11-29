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

open(P, 'w', encoding='utf-8').write(s)
print('ok map2 clean')
