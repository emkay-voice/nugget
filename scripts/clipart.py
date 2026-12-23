"""Draws the paper's clip art, static/art/*.svg: cuts in one ink, our own drawings, free to use like the rest of the repo.

    python scripts/clipart.py

W is ink and K is cut away, so the paper shows through; what comes later lies on top. In an article:
![A petroleum lamp](art/lamp.svg)     All of them are shown on https://emkay.ai/nugget/art.html
"""
import math
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent/'static/art'; OUT.mkdir(exist_ok=True)
W,K='#fff','#000'
def P(d,f=W,s=None,w=0): return f'<path d="{d}" fill="{f or "none"}"'+(f' stroke="{s}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' if s else '')+'/>'
def L(d,s=W,w=5): return P(d,None,s,w)
def C(x,y,r,f=W,s=None,w=0,ry=None): return f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{ry or r}" fill="{f or "none"}"'+(f' stroke="{s}" stroke-width="{w}"' if s else '')+'/>'
def T(x,y,t,size=20,f=W): return f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="middle" fill="{f}" font-family="Georgia,serif" font-weight="700">{t}</text>'
def G(t,*a): return f'<g transform="{t}">'+''.join(a)+'</g>'
def hatch(x,y,n,dx,dy,lx,ly,s=K,w=2.4,shrink=0): return ''.join(L(f'M{x+i*dx:.1f} {y+i*dy:.1f}l{lx-i*shrink:.1f} {ly:.1f}',s,w) for i in range(n))
def save(name,about,*a,w=200,h=200):
    (OUT/f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><title>{about}</title><style>.ink{{fill:#1d180d}}@media(prefers-color-scheme:dark){{.ink{{fill:#f4efe2}}}}</style><mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{w}" height="{h}">{"".join(a)}</mask><path class="ink" d="M0 0h{w}v{h}H0z" mask="url(#m)"/></svg>\n')
ground=lambda y=184,x=20,l=160: L(f'M{x} {y}h{l}',W,4)+L(f'M{x+16} {y+7}h{l*.3:.0f}m14 0h{l*.36:.0f}',W,2.4)

# petroleum lamp
rays=''.join(L(f'M{100+math.cos(a)*r1:.1f} {74+math.sin(a)*r1:.1f}L{100+math.cos(a)*r2:.1f} {74+math.sin(a)*r2:.1f}',W,3.4) for i in range(13) for a in [math.pi*(.86+i*1.28/12)] for r1,r2 in [(58,76 if i%2 else 70)])
save('lamp','A petroleum lamp',rays,
 P('M84 34h32v8c0 8 20 22 20 42 0 16-12 24-16 34H80c-4-10-16-18-16-34 0-20 20-34 20-42z'),P('M89 38h22v6c0 10 19 22 19 40 0 14-11 22-15 30H85c-4-8-15-16-15-30 0-18 19-30 19-40z',K),
 P('M100 58c12 16 16 24 16 34 0 11-7 18-16 18s-16-7-16-18c0-10 4-18 16-34z'),P('M100 80c6 8 8 12 8 17 0 6-4 9-8 9s-8-3-8-9c0-5 2-9 8-17z',K),
 L('M76 78c1-8 5-14 9-19',W,3),
 P('M76 118h48v9H76z'),P('M72 127h56l6 10H66z'),L('M134 126h13',W,5),C(151,126,6),L('M80 131h40',K,2),
 P('M66 137h68c14 8 20 18 20 26H46c0-8 6-18 20-26z'),hatch(62,150,8,11,0,-5,9,K,2.4),L('M150 142c18-4 24 8 12 22',W,5),
 P('M42 163h116l8 18H34z'),L('M46 172h108',K,2.4))

# pick and shovel
save('tools','A pickaxe and a shovel, crossed',G('translate(16 20) scale(.84)',
 G('rotate(-42 100 100)',P('M95 34h10v140q-5 6-10 0z'),L('M98.500 60v100',K,1.8),P('M22 44C50 20 80 16 100 16s50 4 78 28c-26-12-50-16-66-16v12H88V28c-16 0-40 4-66 16z'),L('M46 30q26-10 48-10',K,2.2),C(100,30,4,K)),
 G('rotate(42 100 100)',L('M100 8v112',K,17),P('M95.500 22h9v96h-9z'),L('M102 40v70',K,1.8),P('M82 8h36v12h-8v6H90v-6h-8z'),P('M90 13h20v3H90z',K),P('M78 116h44q5 0 5 6v30q0 22-27 38-27-16-27-38v-30q0-6 5-6z'),L('M100 124v44',K,3),hatch(84,130,5,0,9,8,0,K,2.2))))

# gold pan
nug=lambda x,y,r,f=W: P('M'+'L'.join(f'{x+r*(.8+.25*math.sin(i*2.3+x))*math.cos(i*math.tau/7):.1f} {y+.8*r*(.8+.25*math.sin(i*2.3+x))*math.sin(i*math.tau/7):.1f}' for i in range(7))+'z',f)
save('pan','A gold pan with nuggets',
 P('M10 92h180l-34 56q-6 8-16 8H60q-10 0-16-8z'),C(100,92,90,W,ry=30),C(100,92,82,K,ry=24),C(100,96,66,W,ry=17),
 *[nug(x,y,r,K) for x,y,r in((72,94,8),(92,101,7),(112,93,10),(132,99,7),(98,88,5),(54,96,4),(148,95,4),(120,106,4),(80,106,4),(66,87,3))],
 hatch(30,112,6,4,8,42,0,K,2.4,2),hatch(150,124,3,-3,9,18,0,K,2.2),
 L('M52 44q8 8 0 16m48-28q8 8 0 18m48-6q8 8 0 16',W,0.01))

# nugget
save('nugget','A gold nugget',
 P('M40 118L52 78 84 52l38 4 38 26 8 40-24 34-52 10-42-12z'),
 L('M84 52l10 34-42-8M94 86l46-8-18-22M140 78l28 44M94 86l-14 40-40-8M94 86l36 34 10-42M130 120l38 2M80 126l50-6 14 36M80 126l22 40M80 126l-20 28',K,3),
 hatch(88,134,5,7,-.7,5,20,K,2.2),hatch(146,126,3,5,1,-2,18,K,2.2),
 L('M100 18v18M56 30l9 14M146 28l-9 14M24 62l14 8M178 60l-14 8',W,4),ground())

# scales
def dish(x,y): return L(f'M{x} {y-52}L{x-28} {y}M{x} {y-52}L{x+28} {y}',W,2.8)+P(f'M{x-34} {y}h68q-6 20-34 20t-34-20z')+L(f'M{x-22} {y+6}h40',K,2.2)
save('scales','An assayer\'s scales',
 L('M34 60Q100 28 166 48',W,7),C(100,42,9),C(100,42,3.5,K),C(34,60,5),C(166,48,5),P('M96 48h8l3 108H93z'),L('M100 62v84',K,2),C(100,100,8),C(100,100,3,K),
 dish(38,114),dish(162,102),nug(150,97,9),nug(168,95,10),nug(159,87,8),P('M26 101h10v13H26zM38 106h8v8h-8z'),L('M28 105h6',K,1.8),
 P('M62 156h76l12 14v12H50v-12z'),L('M60 172h80',K,2.6),L('M44 186h112',W,4))

# tent
save('tent','A prospector\'s tent',
 L('M100 22v20',W,5),P('M100 26l26 7-26 8z'),P('M100 40L176 172H24z'),P('M100 62L126 172H74z',K),P('M100 62l-6 60-20 50h9l17-42z'),P('M100 62l6 60 20 50h-9l-17-42z'),
 L('M112 62l52 98M126 80l46 86',K,2.4),L('M88 62L40 156M78 78l-36 88',K,2.4),L('M60 110l-50 62M140 110l50 62',W,2.6),L('M10 164v14M190 164v14',W,5),
 P('M36 172c0-10 6-14 12-14s12 4 12 14z',W),ground(180,8,184))

# cabin
logs=''.join(L(f'M34 {y}h132',K,2.6) for y in range(112,176,13))
save('cabin','A log cabin with smoke from the chimney',
 P('M130 34h20v44h-20z'),L('M134 44h12m-12 9h12m-12 9h12',K,2),L('M140 28c-8-8 8-12 0-20',W,4.5),
 P('M34 100h132v78H34z'),logs,*[C(x,y,5.500)+C(x,y,2,K) for x in(32,168) for y in range(106,178,13)],
 P('M100 42L190 104l-7 8L100 58 17 112l-7-8z'),P('M100 60l62 42H38z'),L('M100 68l-46 32M100 80l-28 20M100 68l46 32M100 80l28 20',K,2.4),
 P('M86 124h30v54H86z',K),P('M90 128h22v50H90z'),L('M97 130v46m8-46v46',K,1.8),C(108,154,2.4,K),P('M50 120h24v24H50zM128 120h24v24h-24z',K),L('M52 122h20v20H52zM62 122v20m-10-10h20M130 122h20v20h-20zM140 122v20m-10-10h20',W,3),ground(182,10,180))

# mine cart
def wheel(x,y,r=17): return C(x,y,r)+C(x,y,r-6,K)+L(f'M{x-r+4} {y}h{2*r-8}M{x} {y-r+4}v{2*r-8}',W,3.4)+C(x,y,4.5)
save('cart','A mine cart full of ore',
 *[nug(x,y,r) for x,y,r in((58,66,17),(84,54,19),(112,50,20),(138,62,17),(72,74,14),(100,70,16),(126,74,14))],
 L('M76 50l10 6m22-14l8 10m-58 14l8 6m72-10l8 4',K,2.6),
 P('M22 76h156l-20 66H42z'),P('M18 70h164v12H18z'),L('M24 76h152',K,2),L('M60 88l7 48M100 88v48M140 88l-7 48',K,3),*[C(x,y,1.8,K) for x in(52,68,92,108,132,148) for y in(94,)],
 wheel(66,152),wheel(134,152),L('M10 172h180',W,5),L('M22 182h12m16 0h12m16 0h12m16 0h12m16 0h12m16 0h12',W,5))

# boot
save('boot','A worn boot',
 P('M62 24h60l-2 62c0 14 10 20 30 26 20 5 32 14 32 30v14H62c-6-40-4-90 0-132z'),P('M56 156h128v16h-74l-6-8h-6l-4 10H56z'),L('M60 162h120',K,2.4),
 L('M66 38h52',K,3),L('M110 50l-16 6m18 6l-20 6m20 6l-20 6m22 6l-20 8m28 0l-18 12m30-4l-14 12',K,3.2),L('M74 60c-3 30-3 50 0 82',K,2.4),L('M150 124c12 2 22 8 26 18M142 130c10 2 20 8 24 14',K,2.2),
 P('M66 22c-4-14 10-14 14-2z'),L('M88 132l12 6m-14 2l12 4',K,2.2),ground(182))

# coffee pot over fire
save('coffee','A coffee pot over the camp fire',
 L('M100 10L38 178M100 10l62 168',W,5),L('M100 14v30',W,3),L('M74 74q0-30 26-30t26 30',W,4),
 P('M76 72h48l9 56H67z'),P('M72 68h56v8H72z'),C(100,64,5),P('M128 86l22-12 4 6-20 28z'),L('M72 84q-24 2-10 34',W,5),L('M82 84l-4 38M92 84l-2 38',K,2.6),
 P('M100 136c4 10 20 14 20 28 0 10-8 14-20 14s-20-4-20-14c0-14 16-18 20-28z'),P('M100 154c2 5 9 8 9 15s-4 7-9 7-9 0-9-7 7-10 9-15z',K),
 L('M60 182l80-12M60 170l80 12',W,8),L('M66 180l30-5M104 176l30 5',K,1.8))

# hand pointing
save('hand','A pointing hand',
 P('M8 74h34v58H8z'),L('M18 80v46',K,3),P('M42 80h16v46H42z'),L('M50 84v38',K,1.8),
 P('M58 78c14-12 30-16 46-16h76c14 0 14 20 0 20h-50c8 2 8 14 0 17 6 4 4 14-3 16 4 5 1 13-6 14 0 7-6 10-14 10H84c-12 0-20-8-26-13z'),
 L('M130 82h-26M130 99h-24M127 115h-20',K,3),L('M120 129h-14',K,3),L('M64 84c10-8 20-12 34-12',K,2.2),L('M76 104q12 2 14 16',K,2.4),L('M168 68q8 2 8 6',K,2),hatch(68,118,4,5,3,8,-4,K,2),w=200,h=190)

# steamboat
save('steamboat','A river steamboat',
 P('M112 14h16v52h-16zM84 22h12v44H84z'),L('M112 24h16M84 32h12',K,2.6),L('M116 8c-14-10-34 4-52-4M88 16c-16-6-28 6-44 0',W,5),
 P('M62 66h90v22H62z'),P('M44 88h124v26H44z'),L('M40 88h132M56 66h102',W,5),*[P(f'M{x} 73h9v10h-9z',K) for x in range(70,146,16)],*[P(f'M{x} 96h9v12h-9z',K) for x in range(54,160,16)],
 P('M10 114h166l-10 34H30z'),L('M20 124h146',K,2.6),
 C(168,128,26),C(168,128,20,K),*[L(f'M168 128L{168+24*math.cos(a):.1f} {128+24*math.sin(a):.1f}',W,4) for a in [i*math.pi/4 for i in range(8)]],C(168,128,6),
 L('M4 158q12-8 24 0t24 0 24 0 24 0 24 0 24 0 24 0 24 0M16 170q12-8 24 0t24 0 24 0 24 0 24 0 24 0M40 182q12-8 24 0t24 0 24 0 24 0',W,4))

# mountains and a line of people
import random; random.seed(4)
trail=[(28+i*7.4,172-i*6.6-(math.sin(i*.7)*3)) for i in range(15)]
save('pass','People in a line over a mountain pass',
 P('M0 180L58 70l22 30 46-78 74 158z'),P('M126 32l-15 25 8 5 8-10 9 13 6-5zM58 79L49 96l6 3 5-7 6 5z',K),
 L('M150 84l24 52M140 96l30 68M128 100l24 66M46 112l-20 42M60 112L44 150',K,2.4),
 *[C(x,y-7,2.7,K)+L(f'M{x:.1f} {y-3:.1f}v7',K,4) for x,y in trail],L('M0 182h200',W,5),L('M20 190h60m16 0h70',W,2.6))

# printing press
save('press','An old printing press',
 P('M44 176h112v10H44z'),P('M56 40h12v136H56zM132 40h12v136h-12z'),P('M46 26h108v18H46z'),L('M54 35h92',K,2.6),
 P('M94 44h12v28H94z'),L('M94 50l12 5m-12 3l12 5',K,2),P('M74 72h52v12H74z'),L('M106 60L176 44',W,6),C(178,43,7),
 P('M28 104h144v12H28z'),P('M70 92h60v12H70z'),L('M36 110h128',K,2.2),P('M84 116h32v60H84z'),L('M92 122v48m8-48v48m8-48v48',K,2.2),
 P('M14 82l42 8-4 14-42-8z'),L('M20 88l28 5m-29 0l26 5',K,2),L('M56 60h12m64 0h12',K,2.4))

# letter / telegram
save('letter','A letter with a seal',
 P('M18 50h164v106H18z'),P('M24 56h152v94H24z',K),L('M24 56l76 56 76-56',W,5),L('M24 150l54-52M176 150l-54-52',W,3.4),C(100,114,17),C(100,114,12,None,K,2),nug(100,114,7,K),
 L('M34 166h132',W,3))

# lantern of a mule? : mule replaced by a pack
save('pack','A digger\'s pack with a bedroll',
 P('M52 66q48-20 96 0l10 108q-58 14-116 0z'),P('M40 38h120v28H40z'),C(40,52,14),C(160,52,14),C(40,52,8,None,K,2.4),C(40,52,3,K),C(160,52,8,None,K,2.4),C(160,52,3,K),L('M70 40v24M130 40v24',K,4),
 P('M58 78q42-14 84 0l4 40q-46 14-92 0z',None,K,3),P('M92 112h16v22H92z',K),P('M95 115h10v14H95z'),L('M70 124v44M130 124v44',K,3),
 G('rotate(24 160 120)',P('M156 70h8v96h-8z'),P('M150 62h20v16h-20z'),),L('M44 84q-20 30-6 72',W,6),ground(184))

# a line to put between two pieces
save('rule','A line with a pickaxe on it',L('M6 20h150M244 20h150',W,3),L('M30 27h112M258 27h112',W,1.6),P('M160 23l8-7 8 7-8 7zM224 23l8-7 8 7-8 7z'),
 P('M180 19q20-14 40 0-10-5-17-5v26h-6V14q-7 0-17 5z'),w=400,h=46)
