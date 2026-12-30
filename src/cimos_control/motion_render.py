"""Animated Shorts renderer (owner-approved style, 2026-12-21). Same job JSON, narration and word timings as before; the
scene data drives the motion: bars grow, steps are drawn, numbers count up, captions highlight the spoken word.
All artwork is drawn here in code: no stock footage, no paid service, nothing to license except the Inter font (OFL)."""
import math
import random
import re
import shutil
import subprocess
from pathlib import Path

import cairocffi as C
import numpy as np

W,H,FPS=1080,1920,30
TH = {
    "DAAS-LUXURY": dict(name="DAAS LUXURY", bg0=(.20, .06, .12), bg1=(.04, .02, .035), acc=(.96, .78, .42), ink=(1, .965, .90), hot=(.93, .38, .42), card=(1, .93, .82), low=(.80, .62, .50), icon="gem", dots="round"),
    "DAAS-TECH": dict(name="DAAS TECH", bg0=(.03, .13, .24), bg1=(.01, .03, .08), acc=(.33, .88, 1), ink=(.94, .99, 1), hot=(.45, .30, 1), card=(.80, .95, 1), low=(.36, .52, .86), icon="phone", dots="square"),
    "DAAS-FINANCE": dict(name="DAAS FINANCE", bg0=(.03, .19, .14), bg1=(.01, .05, .045), acc=(.55, .95, .62), ink=(.96, 1, .96), hot=(.95, .80, .35), card=(.86, 1, .90), low=(.38, .62, .52), icon="coins", dots="round"),
    "DAAS-BUSINESS": dict(name="DAAS BUSINESS", bg0=(.22, .10, .05), bg1=(.055, .025, .02), acc=(1, .63, .27), ink=(1, .97, .93), hot=(1, .36, .25), card=(1, .92, .84), low=(.74, .50, .38), icon="doc", dots="square"),
    "MONEY-SYSTEMS": dict(name="THE MONEY SYSTEMS", bg0=(.16, .08, .28), bg1=(.04, .02, .09), acc=(1, .84, .35), ink=(.99, .97, 1), hot=(.70, .42, 1), card=(.93, .88, 1), low=(.58, .46, .82), icon="card", dots="round"),
    "DAAS-FACTS": dict(name="DAAS FACTS", bg0=(.05, .15, .33), bg1=(.012, .03, .10), acc=(.62, .88, 1), ink=(.96, .99, 1), hot=(1, .55, .42), card=(.85, .94, 1), low=(.45, .60, .85), icon="bulb", dots="snow"),
}
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def eo(x): x=cl(x); return 1-(1-x)**3
def back(x):
    x=cl(x); s=1.9; return 1+(s+1)*(x-1)**3+s*(x-1)**2
def io(x): x=cl(x); return x*x*(3-2*x)
class G:
    def __init__(s,c,T): s.c=c; s.T=T
    def rgb(s,col,a=1): s.c.set_source_rgba(*col,a)
    def font(s,sz,b=True): s.c.select_font_face('Inter Display' if b else 'Inter',C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if b else C.FONT_WEIGHT_NORMAL); s.c.set_font_size(sz)
    def w(s,t): return s.c.text_extents(t)[4]
    def fit(s,t,mw,sz,mn=30,b=True):
        while True:
            s.font(sz,b)
            if s.w(t)<=mw or sz<=mn: return sz
            sz-=2
    def wrap(s,t,mw,sz,maxl=2,b=True,mn=34):
        while True:
            s.font(sz,b); L=[];cur=''
            for w in re.sub(r'(\d) (g|h|min|days?)\b','\\1\u00a0\\2',t).split(' '):
                n=(cur+' '+w).strip()
                if cur and s.w(n)>mw: L.append(cur);cur=w
                else: cur=n
            L.append(cur)
            if (len(L)<=maxl and all(s.w(l)<=mw for l in L)) or sz<=mn: return L,sz
            sz-=3
    def ctext(s,t,x,y,sz,col,a=1,b=True): s.font(sz,b); s.rgb(col,a); s.c.move_to(x-s.w(t)/2,y); s.c.show_text(t); s.c.new_path()
    def rr(s,x,y,w,h,r):
        r=min(r,w/2,h/2) if w>0 and h>0 else 0; c=s.c; c.new_sub_path()
        c.arc(x+w-r,y+r,r,-math.pi/2,0);c.arc(x+w-r,y+h-r,r,0,math.pi/2);c.arc(x+r,y+h-r,r,math.pi/2,math.pi);c.arc(x+r,y+r,r,math.pi,1.5*math.pi);c.close_path()
    def at(s,x,y,k=1,rot=0):
        c=s.c; c.translate(x,y); c.rotate(rot); c.scale(max(k,.001),max(k,.001)); c.translate(-x,-y)
def flute(g,cx,by,h,fill,t,seed,grains=0,gt=0):
    """champagne flute; by = foot baseline; fill 0..1; grains = one sugar grain per gram"""
    c=g.c; T=g.T; bh=h*.62; top=by-h; bw=h*.115
    def bowl():
        c.move_to(cx-bw*.82,top); c.curve_to(cx-bw*1.25,top+bh*.45,cx-bw*.95,top+bh*.88,cx,top+bh); c.curve_to(cx+bw*.95,top+bh*.88,cx+bw*1.25,top+bh*.45,cx+bw*.82,top); c.close_path()
    c.save(); bowl(); c.clip(); lv=top+bh-(bh*.86)*fill
    if fill>0.01:
        gr=C.LinearGradient(0,lv,0,top+bh); gr.add_color_stop_rgba(0,1,.87,.50,.95); gr.add_color_stop_rgba(1,.86,.58,.18,.95); c.set_source(gr)
        c.move_to(cx-bw*2,lv+math.sin(t*3)*3)
        for i in range(21): c.line_to(cx-bw*2+i*bw*.2,lv+math.sin(t*3+i*.7)*4)
        c.line_to(cx+bw*2,by); c.line_to(cx-bw*2,by); c.close_path(); c.fill()
        R=random.Random(seed)
        for i in range(26):
            sp=.25+R.random()*.35; ph=R.random(); x=cx+(R.random()-.5)*bw*1.3; r=2+R.random()*4
            u=(t*sp+ph)%1; y=top+bh*.95-u*(top+bh*.95-lv)
            g.rgb((1,1,.93),.75*(1-u*.4)); c.arc(x+math.sin(t*4+i)*4,y,r,0,7); c.fill()
        for i in range(grains):
            u=cl((gt-i*.13)/.55)
            if u<=0: continue
            x=cx+((i%2)-.5)*bw*.72; ty=top+bh*.76-(i//2)*30; y=top-60+(ty-top+60)*(u*u)
            g.rgb((1,1,1),1); g.rr(x-10,y-10,20,20,5); c.fill()
    c.restore(); c.save(); bowl(); g.rgb((1,1,1),.12); c.fill_preserve(); g.rgb((1,1,1),.85); c.set_line_width(5); c.stroke()
    c.move_to(cx,top+bh); c.line_to(cx,by-8); c.stroke(); c.set_line_cap(1); c.set_line_width(9); c.move_to(cx-bw*.95,by); c.line_to(cx+bw*.95,by); c.stroke()
    g.rgb((1,1,1),.45); c.set_line_width(6); c.move_to(cx-bw*.72,top+bh*.12); c.curve_to(cx-bw*.95,top+bh*.4,cx-bw*.8,top+bh*.6,cx-bw*.6,top+bh*.7); c.stroke(); c.restore()
ICON_RULES = (("flute", r"champagne|brut|demi-sec|sparkling wine|prosecco"), ("pipe", r"pipe|clog|faucet|trapped water|\bplug\b"), ("cable", r"hdmi|cable|usb|gbps|charger"),
              ("drone", r"drone|faa"), ("clock", r"\bmin\b|minute|hour|\bdays?\b|years?|deadline|month"), ("snow", r"\bice|frost|freez|winter|cold|salt"), ("drop", r"water|humid|rain|moist"),
              ("doc", r"w-9|form|tax|withh|label|permit|nexus|contract|report"), ("card", r"card|payment|bank|balance|account"), ("globe", r"country|abroad|transfer|world|planet|earth"),
              ("coins", r"\$|savings?|roth|ira|529|income|interest|money|price|cost|fund"), ("phone", r"phone|app\b|screen|tv\b|device"), ("house", r"home|house|attic|room"), ("person", r"beneficiary|owner|employee|you\b"), ("gem", r"diamond|gold|silver|platinum|jewel|watch"))
def pick_icon(text, default):
    for name, pat in ICON_RULES:
        if re.search(pat, text, re.I): return name
    return default
def icon(g,name,cx,cy,r,t,hot=True,burst=False):
    c=g.c;A=g.T['acc'] if hot else g.T['low'];I=g.T['ink'];D=g.T['bg1'];c.save();c.set_line_cap(1);c.set_line_join(1);L=r*.09;c.set_line_width(L)
    line=lambda *p:[(c.move_to if q==0 else c.line_to)(cx+x*r,cy+y*r) for q,(x,y) in enumerate(p)]
    if name=='clock':
        g.rgb(A,.18);c.arc(cx,cy,r,0,7);c.fill_preserve();g.rgb(A);c.stroke()
        for k in range(12):a=k*math.pi/6;c.move_to(cx+math.cos(a)*r*.80,cy+math.sin(a)*r*.80);c.line_to(cx+math.cos(a)*r*.88,cy+math.sin(a)*r*.88)
        c.stroke();g.rgb(I);a=t*2.2-math.pi/2;c.move_to(cx,cy);c.line_to(cx+math.cos(a)*r*.68,cy+math.sin(a)*r*.68);a=t*.18-math.pi/2;c.move_to(cx,cy);c.line_to(cx+math.cos(a)*r*.42,cy+math.sin(a)*r*.42);c.stroke()
    elif name=='coins':
        n=5
        for k in range(n):
            u=back((t-.1*k)/.4);
            if u<=0:continue
            y=cy+r*.72-k*r*.30-(1-u)*r*.6;g.rr(cx-r*.78,y-r*.13,r*1.56,r*.26,r*.13);g.rgb(A,1 if k%2==0 else .72);c.fill_preserve();g.rgb(D,.55);c.set_line_width(L*.5);c.stroke()
        y=cy+r*.72-n*r*.30-r*.05;k=abs(math.cos(t*2.4));c.save();c.translate(cx,y-r*.12);c.scale(max(k,.12),1);g.rgb(A);c.arc(0,0,r*.36,0,7);c.fill();c.restore()
        if k>.55:g.ctext('$',cx,y+r*.04,r*.44,D)
    elif name=='doc':
        g.rr(cx-r*.68,cy-r*.92,r*1.36,r*1.84,r*.12);g.rgb(I,.96);c.fill();g.rr(cx-r*.68,cy-r*.92,r*1.36,r*.34,r*.12);g.rgb(A);c.fill()
        g.rgb(D,.45)
        for k in range(4):
            u=eo((t-.3-.18*k)/.4)
            if u>0:line((-.46,-.34+k*.27),(-.46+(.92 if k%2==0 else .62)*u,-.34+k*.27));c.stroke()
        u=cl((t-1.2)/.6)
        if u>0:g.rgb(A if hot else D);c.set_line_width(L*1.1);c.move_to(cx-r*.4,cy+r*.68);[c.line_to(cx-r*.4+r*.8*u*q/14,cy+r*.68+math.sin(q*1.3)*r*.07) for q in range(1,15)];c.stroke()
    elif name=='card':
        c.translate(cx,cy);c.rotate(math.sin(t*1.5)*.06-.08);g.rr(-r,-r*.64,2*r,1.28*r,r*.14);g.rgb(A);c.fill();g.rgb(D,.85);c.rectangle(-r,-r*.36,2*r,r*.24);c.fill();g.rr(-r*.78,r*.08,r*.36,r*.26,r*.05);g.rgb(I);c.fill();g.rgb(D,.6);c.set_line_width(L);c.move_to(-r*.2,r*.36);c.line_to(r*.75,r*.36);c.stroke()
    elif name=='globe':
        g.rgb(A,.2);c.arc(cx,cy,r*.92,0,7);c.fill_preserve();g.rgb(A);c.stroke();c.save();c.arc(cx,cy,r*.92,0,7);c.clip()
        for k in range(4):
            w=math.cos((t*.5+k*math.pi/4)%math.pi);c.save();c.translate(cx,cy);c.scale(max(abs(w),.02),1);c.new_sub_path();c.arc(0,0,r*.92,0,7);c.restore();c.set_line_width(L*.55);c.stroke()
        for y in(-.45,0,.45):line((-1,y),(1,y));c.stroke()
        c.restore();a=t*1.6;g.rgb(I);c.arc(cx+math.cos(a)*r*1.12,cy+math.sin(a)*r*.42,r*.11,0,7);c.fill()
    elif name=='phone':
        g.rr(cx-r*.52,cy-r*.98,r*1.04,r*1.96,r*.18);g.rgb(I);c.fill();g.rr(cx-r*.43,cy-r*.80,r*.86,r*1.54,r*.06);g.rgb(D);c.fill()
        for k in range(3):
            u=back((t-.4-.35*k)/.4)
            if u>0:g.rr(cx-r*.35,cy-r*.66+k*r*.46,r*.70*min(u,1),r*.34,r*.08);g.rgb(A,1-.25*k);c.fill()
    elif name=='cable':
        x=r*.18*math.sin(t*2);g.rgb(A);c.set_line_width(r*.17);c.move_to(cx-r*1.1,cy+r*.6);c.curve_to(cx-r*.5,cy+r*1.0,cx-r*.9,cy,cx-r*.25+x,cy);c.stroke();g.rr(cx-r*.3+x,cy-r*.34,r*.62,r*.68,r*.1);g.rgb(I);c.fill();g.rr(cx+r*.30+x,cy-r*.21,r*.34,r*.42,r*.05);g.rgb(A);c.fill()
        for k in range(3):
            u=(t*1.4+k/3)%1;g.rgb(A,1-u);c.set_line_width(L*.8);c.arc(cx+r*.7+x,cy,r*(.15+.5*u),-.7,.7);c.stroke()
    elif name=='drone':
        y=cy+math.sin(t*2.4)*r*.08;g.rgb(I);line((-.62,-.2+math.sin(t*2.4)*.08),(.62,-.2+math.sin(t*2.4)*.08));c.stroke();g.rr(cx-r*.3,y-r*.34,r*.6,r*.42,r*.14);g.rgb(A);c.fill();g.rgb(D);c.arc(cx,y-r*.06,r*.1,0,7);c.fill()
        for q in(-1,1):w=r*.42*abs(math.sin(t*23+q));g.rgb(A,.85);c.move_to(cx+q*r*.62-w,y-r*.32);c.line_to(cx+q*r*.62+w,y-r*.32);c.stroke();g.rgb(I);c.move_to(cx+q*r*.62,y-r*.2);c.line_to(cx+q*r*.62,y-r*.32);c.move_to(cx+q*r*.2,y+r*.08);c.line_to(cx+q*r*.36,y+r*.36);c.stroke()
    elif name=='snow':
        c.translate(cx,cy);c.rotate(t*.35);g.rgb(A);c.set_line_width(L)
        for k in range(6):
            c.save();c.rotate(k*math.pi/3);u=eo((t-.06*k)/.6);c.move_to(0,0);c.line_to(0,-r*.95*u);c.stroke()
            for q in(.45,.68):
                if u>q:c.move_to(0,-r*q);c.line_to(-r*.2,-r*(q+.18));c.move_to(0,-r*q);c.line_to(r*.2,-r*(q+.18));c.stroke()
            c.restore()
    elif name=='drop':
        k=1+.03*math.sin(t*3);g.at(cx,cy+r*.3,k);c.move_to(cx,cy-r*.95);c.curve_to(cx+r*.25,cy-r*.45,cx+r*.68,cy,cx+r*.68,cy+r*.32);c.arc(cx,cy+r*.32,r*.68,0,math.pi);c.curve_to(cx-r*.68,cy,cx-r*.25,cy-r*.45,cx,cy-r*.95);g.rgb(A);c.fill();g.rgb(I,.8);c.arc(cx,cy+r*.3,r*.44,math.pi*.62,math.pi*.95);c.stroke()
    elif name=='pipe':
        g.rr(cx-r*1.05,cy-r*.40,r*2.1,r*.80,r*.08);g.rgb(I,.22);c.fill_preserve();g.rgb(I,.9);c.stroke();c.save();c.rectangle(cx-r*1.0,cy-r*.33,r*2.0,r*.66);c.clip()
        g.rgb((.30,.62,1),.9);c.rectangle(cx-r,cy-r*.33,r*2,r*.66);c.fill();w=r*(.35+.55*eo(t/2.2));g.rgb((.93,.98,1),1);c.rectangle(cx-r*.75,cy-r*.33,w,r*.66);c.fill();g.rgb(D,.25);c.set_line_width(L*.5)
        for k in range(4):line((-.68+k*.2,-.33),(-.56+k*.2,.33))
        c.save();c.rectangle(cx-r*.75,cy-r*.33,w,r*.66);c.clip_preserve();c.restore();c.stroke();c.restore()
        if burst:
            x=cx+r*.62;s=.5+.5*math.sin(t*9);g.rgb(g.T['hot'],.5+.5*s);c.set_line_width(L)
            for q in(-1,0,1):c.move_to(x+q*r*.16,cy-r*.52);c.line_to(x+q*r*.32,cy-r*(.74+.12*s));c.move_to(x+q*r*.16,cy+r*.52);c.line_to(x+q*r*.32,cy+r*(.74+.12*s))
            c.stroke()
    elif name=='house':
        g.rgb(A);line((-1,-.05),(0,-.9),(1,-.05));c.close_path();c.fill();g.rgb(I);c.rectangle(cx-r*.72,cy-r*.05,r*1.44,r*.95);c.fill();g.rgb(D);c.rectangle(cx-r*.17,cy+r*.32,r*.34,r*.58);c.fill();g.rgb(A,.6+.4*math.sin(t*3));c.rectangle(cx+r*.28,cy+r*.15,r*.27,r*.27);c.fill()
    elif name=='person':
        g.rgb(A);c.arc(cx,cy-r*.42+math.sin(t*2)*4,r*.38,0,7);c.fill();c.arc(cx,cy+r*.86,r*.78,math.pi,0);c.close_path();c.fill()
    elif name=='gem':
        k=.5+.5*math.sin(t*2);P=[(-.55,-.6),(.55,-.6),(.95,-.15),(0,.9),(-.95,-.15)];g.rgb(A);line(*P);c.close_path();c.fill();g.rgb(I,.35+.4*k);line((-.55,-.6),(-.3,-.15),(0,.9),(.3,-.15),(.55,-.6));c.stroke();line((-.95,-.15),(.95,-.15));c.stroke()
    else:
        g.rgb(A,.25+.2*math.sin(t*3));c.arc(cx,cy-r*.15,r*.95,0,7);c.fill();g.rgb(A);c.arc(cx,cy-r*.2,r*.6,0,7);c.fill();g.rr(cx-r*.26,cy+r*.42,r*.52,r*.42,r*.08);g.rgb(I);c.fill();g.rgb(D);line((-.18,-.05),(0,-.32),(.18,-.05));c.stroke()
    c.restore();c.new_path()
Y0,Y1=520,1210
def k_compare(g,v,t,d,ev):
    sides=[v['left'],v['right']]; nums=[]
    import re
    for s in sides:
        m=re.search(r'(\d+) g per glass',s['points'][0]); nums.append(int(m.group(1)) if m else 0)
    for i,s in enumerate(sides):
        a=back((t-.15-.25*i)/.55); cx=300 if i==0 else 780; off=(1-a)*(-700 if i==0 else 700); hot=(nums[i]==max(nums) and nums[i]>0) or (not any(nums) and (i==0 or ev['icons'][i]!='flute'))
        c=g.c; c.save(); c.translate(off,math.sin(t*1.6+i*2)*7)
        g.rr(cx-215,Y0,430,Y1-Y0,44); g.rgb(g.T['card'],.10); c.fill_preserve(); g.rgb(g.T['acc'] if hot else (1,1,1),.95 if hot else .28); c.set_line_width(6 if hot else 3); c.stroke()
        row_text(g,s['title'],cx,Y0+72,370,g.T['ink'],64,True)
        ic=ev['icons'][i]
        if ic=='flute': flute(g,cx,Y0+545,425,.8*eo((t-.6-.25*i)/1.3),t,i+3,nums[i],t-1.7-.3*i)
        else:
            u=back((t-.45-.25*i)/.5)
            if u>0: c.save(); g.at(cx,Y0+320,u); icon(g,ic,cx,Y0+320,128,max(0,t-.5-.25*i),hot,bool(re.search(r'damage|ruptur|burst|split',s['title']+' '+' '.join(s['points']),re.I))); c.restore()
        al=eo((t-1.3-.3*i)/.4); txt=s['points'][0]
        L,sz=g.wrap(txt,370,54,2)
        for q,l in enumerate(L): g.ctext(l,cx,Y1-(len(L)-1-q)*sz*1.08-36,sz,g.T['acc'] if hot else g.T['ink'],al)
        c.restore()
    p=back((t-.75)/.4)
    if p>0:
        c=g.c; c.save(); g.at(540,Y0+300,p); g.rgb(g.T['acc']); c.arc(540,Y0+300,52,0,7); c.fill(); g.ctext('VS',540,Y0+318,48,g.T['bg1']); c.restore()
def row_text(g,t,x,y,mw,col,sz=56,center=False):
    L,z=g.wrap(t,mw,sz,1) if g.fit(t,mw,sz)>=44 else g.wrap(t,mw,46,2,mn=30)
    for q,l in enumerate(L):
        yy=y+z*.35+(q-(len(L)-1)/2)*z*1.08; g.font(z); g.rgb(col); g.c.move_to(x-g.w(l)/2 if center else x,yy); g.c.show_text(l); g.c.new_path()
def fmt(now, full, unit):
    n=f'{round(now):,}' if float(full).is_integer() else f'{now:.{min(3,len(str(full).split(".")[-1]))}f}'
    return (unit+n) if unit in('$','£','€') else n+unit if unit=='%' else f'{n} {unit}'.strip()
def k_bars(g,v,t,d,ev):
    it=v['items']; mx=max(x[1] for x in it); n=len(it); rh=(Y1-Y0-70)/n; c=g.c
    g.ctext(v.get('title',''),540,Y0+22,46,g.T['ink'],.75*eo(t/.4),False)
    for i,(l,x) in enumerate(it):
        s=.35+i*.55; a=eo((t-s)/.35); gr=eo((t-s-.1)/.9); y=Y0+70+i*rh; hot=i==v.get('highlight'); 
        if a<=0: continue
        c.save(); c.translate((1-a)*-120,0)
        g.fit(l,860,54); g.rgb(g.T['ink'],a); c.move_to(110,y+52); (c.show_text(l),c.new_path())
        g.font(62); room=max(g.w(fmt(q[1],q[1],v.get('unit',''))) for q in it)+30; w=max(50,(860-room)*x/mx*gr); bh=rh-100
        g.rr(110,y+74,860,bh,bh/2); g.rgb((1,1,1),.07); c.fill()
        lg=C.LinearGradient(110,0,110+w,0); A=g.T['acc'] if hot else g.T['low']; lg.add_color_stop_rgba(0,A[0]*.62,A[1]*.55,A[2]*.5,1); lg.add_color_stop_rgba(1,*A,1)
        g.rr(110,y+74,w,bh,bh/2); c.set_source(lg); c.fill_preserve(); c.save(); c.clip()
        R=random.Random(i)
        for q in range(12):
            u=(t*(.2+R.random()*.3)+R.random())%1; g.rgb((1,1,.95),.35*(1-u)); c.arc(110+R.random()*w,y+74+bh*(1-u),3+R.random()*7,0,7); c.fill()
        c.restore(); g.font(62); g.rgb(g.T['acc'] if hot else g.T['ink'],a); c.move_to(110+w+22,y+74+bh/2+23); (c.show_text(fmt(x*gr,x,v.get('unit',''))),c.new_path()); c.restore()
def k_flow(g,v,t,d,ev):
    st=v['steps']; n=len(st); gap=(Y1-Y0)/n; c=g.c; bh=min(150,gap*.62); ys=[Y0+gap*(i+.5) for i in range(n)]; step=max(.7,d*.5/n)
    for i in range(n-1):
        u=eo((t-.45-i*step)/.45)
        if u>0: g.rgb(g.T['acc'],.9); c.set_line_width(9); c.set_line_cap(1); c.move_to(540,ys[i]+bh/2+10); c.line_to(540,ys[i]+bh/2+10+(gap-bh-20)*u); c.stroke()
    act=int(cl((t-.1)/step,0,n-1))
    for i,s in enumerate(st):
        a=back((t-.1-i*step)/.45)
        if a<=0: continue
        hot=i==act; k=a*(1+.025*math.sin(t*5) if hot else 1); c.save(); g.at(540,ys[i],k)
        g.rr(130,ys[i]-bh/2,820,bh,bh/2); g.rgb(g.T['acc'] if hot else g.T['card'],1 if hot else .13); c.fill_preserve(); g.rgb(g.T['acc'],.9); c.set_line_width(4); c.stroke()
        g.rgb(g.T['bg1'] if hot else g.T['acc']); c.arc(130+bh/2,ys[i],bh*.32,0,7); c.fill(); g.ctext(str(i+1),130+bh/2,ys[i]+18,50,g.T['acc'] if hot else g.T['bg1'])
        row_text(g,s,130+bh+(820-bh)/2-20,ys[i],620,g.T['bg1'] if hot else g.T['ink'],58,True); c.restore()
    u=(t*.55)%1; q=u*(n-1); j=int(q)
    if t>.6+(n-1)*step:
        y=ys[j]+bh/2+(gap-bh)*(q-j); g.rgb((1,1,1),.95); c.arc(540,y,11,0,7); c.fill(); g.rgb(g.T['acc'],.3); c.arc(540,y,24,0,7); c.fill()
def k_checklist(g,v,t,d,ev):
    it=v['items']; n=len(it); rh=min(210,(Y1-Y0)/n); y0=(Y0+Y1)/2-rh*n/2; c=g.c; step=max(.7,d*.5/n)
    for i,s in enumerate(it):
        a=back((t-.15-i*step)/.5)
        if a<=0: continue
        y=y0+rh*(i+.5); c.save(); c.translate((1-a)*500,0); g.rr(90,y-rh*.4,900,rh*.8,34); g.rgb(g.T['card'],.11); c.fill()
        g.rgb(g.T['acc']); c.arc(180,y,46,0,7); c.fill(); u=cl((t-.45-i*step)/.3); g.rgb(g.T['bg1']); c.set_line_width(12); c.set_line_cap(1); c.set_line_join(1)
        if u>0:
            c.move_to(159,y+2); u1=cl(u*2.5); c.line_to(159+16*u1,y+2+16*u1)
            if u>.4: u2=(u-.4)/.6; c.line_to(175+28*u2,y+18-34*u2)
            c.stroke()
        row_text(g,s,262,y,695,g.T['ink'],58); c.restore()
def k_number(g,v,t,d,ev):
    import re
    m=re.match(r'(\D*)([\d,.]+)(.*)',v['value']); c=g.c; u=eo(t/1.1); a=back(t/.5); s=v['value']
    if m and '.' not in m[2]: s=f"{m[1]}{round(int(m[2].replace(',',''))*u):,}{m[3]}"
    c.save(); g.at(540,775,a*(1+.01*math.sin(t*3))); g.rgb(g.T['acc'],.16); c.arc(540,775,285,0,7); c.fill(); g.rgb(g.T['acc']); c.set_line_width(16); c.set_line_cap(1); c.arc(540,775,285,-math.pi/2,-math.pi/2+2*math.pi*u); c.stroke()
    sz=g.fit(v['value'],470,165); g.ctext(s,540,815+sz*.22,sz,g.T['ink']); icon(g,ev['icons'][0],540,622,64,t); c.restore(); L,sz=g.wrap(v['label'],860,56,2)
    for q,l in enumerate(L): g.ctext(l,540,1150+q*sz*1.12,sz,g.T['ink'],eo((t-.6)/.4),False)
def k_formula(g,v,t,d,ev):
    for i,l in enumerate(v['lines']):
        a=back((t-.2-i*.8)/.45); y=(Y0+Y1)/2+(i-(len(v['lines'])-1)/2)*190
        if a>0: g.c.save(); g.at(540,y,a); g.rr(80,y-75,920,150,36); g.rgb(g.T['card'],.13); g.c.fill(); sz=g.fit(l,840,64); g.ctext(l,540,y+sz*.35,sz,g.T['acc'] if i==len(v['lines'])-1 else g.T['ink']); g.c.restore()
def k_timeline(g,v,t,d,ev):
    k_flow(g,{'steps':[x if isinstance(x,str) else f'{x[0]}: {abs(x[1])} days' for x in v['segments']]},t,d,ev)
K=dict(formula=k_formula,timeline=k_timeline,compare=k_compare,bars=k_bars,flow=k_flow,checklist=k_checklist,number=k_number)
def ensure_fonts(src=Path(__file__).resolve().parents[2]/'assets/fonts'):
    """Install the bundled Inter files for this user, so every machine draws the same letters."""
    dst=Path.home()/'.local/share/fonts/omega'; new=[f for f in Path(src).glob('*.otf') if not (dst/f.name).is_file()]
    if new:
        dst.mkdir(parents=True,exist_ok=True); [shutil.copy(f,dst) for f in new]; subprocess.run(['fc-cache','-f',str(dst)],check=False)
def make_bg(T):
    yy,xx=np.mgrid[0:H//4,0:(W+240)//4].astype(np.float32); f=(yy/(H/4))[...,None]; b=np.array(T['bg0'])*(1-f)+np.array(T['bg1'])*f
    for x,y,r,col,k in ((70,110,150,T['acc'],.16),(260,330,190,T['hot'],.13)): b+=np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))[...,None]*np.array(col)*k
    b+=np.random.default_rng(1).normal(0,.004,b.shape[:2]+(1,)); s=C.ImageSurface(C.FORMAT_RGB24,b.shape[1],b.shape[0]); a=np.zeros(b.shape[:2]+(4,),np.uint8); a[...,:3]=(b.clip(0,1)*255)[...,::-1]
    buf=np.frombuffer(s.get_data(),np.uint8).reshape(b.shape[0],s.get_stride()); buf[:,:b.shape[1]*4]=a.reshape(b.shape[0],-1); s.mark_dirty(); return s
def groups(words):
    out=[];cur=[]
    for w in words:
        cur.append(w)
        if len(cur)>=4 or w['w'][-1] in '.,?!:;' : out.append(cur);cur=[]
    if cur: out.append(cur)
    return out
def headline(g,txt,t):
    L,sz=g.wrap(txt,880,92,2); i=0; y=330 if len(L)==2 else 380
    for l in L:
        g.font(sz); x=540-g.w(l)/2
        for w in l.split(' '):
            g.font(sz); ww=g.w(w); a=back((t-.05-i*.08)/.35)
            if a>0: c=g.c; c.save(); g.at(x+ww/2,y-sz*.3,a); g.rgb(g.T['ink'],cl(a)); c.move_to(x,y); (c.show_text(w),c.new_path()); c.restore()
            g.font(sz); x+=ww+g.w(' ' ) if g.w(' ')>1 else ww+sz*.27; i+=1
        y+=sz*1.08
def captions(g,GR,t):
    for n,gr in enumerate(GR):
        s=gr[0]['start']; e=GR[n+1][0]['start'] if n+1<len(GR) else gr[-1]['end']+.4
        if s-.05<=t<e-.05:
            txt=' '.join(w['w'] for w in gr); sz=g.fit(txt,900,70,40); g.font(sz); sp=sz*.28; tw=sum(g.w(w['w']) for w in gr)+sp*(len(gr)-1); x=540-tw/2; p=.92+.08*eo((t-s)/.12); c=g.c; c.save(); g.at(540,1370,p); act=([q for q in gr if q['start']-.03<=t] or gr)[-1]
            for w in gr:
                ww=g.w(w['w']); on=w is act
                if on: g.rr(x-12,1370-sz*.86,ww+24,sz*1.2,16); g.rgb(g.T['acc']); c.fill()
                c.move_to(x,1370); 
                if not on: c.text_path(w['w']); g.rgb((0,0,0),.75); c.set_line_width(9); c.set_line_join(1); c.stroke(); c.move_to(x,1370)
                g.rgb(g.T['bg1'] if on else (1,1,1)); (c.show_text(w['w']),c.new_path()); x+=ww+sp
            c.restore(); return
def icons_for(scene, title, theme):
    v=scene['visual']; side=lambda q: ' '.join([q.get('title','')]+list(q.get('points',[])))
    if v['kind']=='compare':
        d=pick_icon(scene['text']+' '+title, theme['icon']); return [pick_icon(side(v[k]), d) for k in ('left','right')]
    return [pick_icon(' '.join([str(v.get('value','')),str(v.get('label','')),scene['text']]), pick_icon(title, theme['icon']))]


def render(scenes, voice, out, *, channel_key, title, durations, words, total, stills=None):
    """scenes need a structured `visual`; words: [{w,start,end}] on the narration clock. Raises on anything it cannot draw."""
    bad=[s.get('text') for s in scenes if (s.get('visual') or {}).get('kind') not in K]
    if bad: raise ValueError(f'MOTION_UNSUPPORTED_SCENE {bad[:2]}')
    ensure_fonts(); T=TH[channel_key]; durs=list(durations); IC=[icons_for(s,title,T) for s in scenes]; cuts=[0]
    for d in durs: cuts.append(cuts[-1]+d)
    bg=make_bg(T); GR=groups(words); R=random.Random(7); P=[(R.random()*W,R.random(),.02+R.random()*.05,3+R.random()*9,R.random()*6) for _ in range(46)]
    sf=C.ImageSurface(C.FORMAT_RGB24,W,H); c=C.Context(sf); g=G(c,T); N=round(total*FPS)
    def frame(t):
        c.identity_matrix(); c.reset_clip(); c.save(); c.scale(4,4); c.set_source_surface(bg,-(30+26*math.sin(t*.25)),0); c.paint(); c.restore()
        for x,p,s,r,q in P:
            u=(p+t*s)%1; g.rgb(T['acc'],.22*math.sin(u*math.pi)); yy=H*(u if T['dots']=='snow' else 1-u); xx=x+math.sin(t*.8+q)*18
            if T['dots']=='square': c.rectangle(xx-r,yy-r,2*r,2*r)
            else: c.arc(xx,yy,r,0,7)
            c.fill()
        i=max(k for k in range(len(durs)) if cuts[k]<=t+1e-6); lt=t-cuts[i]; tr=.32
        if lt<tr and i>0:
            u=io(lt/tr); c.push_group(); c.save(); c.translate(-W*.5*u,0); draw(i-1,durs[i-1]+lt); c.restore(); c.pop_group_to_source(); c.paint_with_alpha(1-u)
        draw(i,lt)
        if lt<tr*1.5 and i>0:
            u=lt/(tr*1.5); x=W*1.35-(W*1.9)*io(u); c.save(); g.rgb(T['acc'],.9*(1-u)); c.move_to(x,0);c.line_to(x+90,0);c.line_to(x-160,H);c.line_to(x-250,H);c.close_path();c.fill(); c.restore()
        captions(g,GR,t); n=len(durs); pw=(860-10*(n-1))/n
        for k in range(n):
            x=110+k*(pw+10); g.rr(x,176,pw,9,4.5); g.rgb((1,1,1),.2); c.fill(); f=cl((t-cuts[k])/durs[k])
            if f>.02: g.rr(x,176,pw*f,9,4.5); g.rgb(T['acc']); c.fill()
        g.font(34); g.ctext(T['name'],540,1500,34,T['acc'],.8)
    def draw(i,lt):
        s=scenes[i]; c.save(); z=1+.02*cl(lt/durs[i]); g.at(540,860,z); headline(g,s['text'],lt); K[s['visual']['kind']](g,s['visual'],lt,durs[i],{'icons':IC[i]}); c.restore()
    if stills:
        for q,t in enumerate(stills): frame(t); sf.write_to_png(f'{out}{q}.png')
        return
    wide=max((g.fit(' '.join(w['w'] for w in q),900,70,40),g.font(g.fit(' '.join(w['w'] for w in q),900,70,40)),sum(g.w(w['w']) for w in q))[2] for q in GR)
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr0','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',str(voice),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','-movflags','+faststart',str(out)],stdin=subprocess.PIPE)
    for n in range(N): frame(n/FPS); sf.flush(); p.stdin.write(sf.get_data())
    p.stdin.close(); assert p.wait()==0
    return {'output': str(out), 'scenes': len(scenes), 'target_duration_s': round(total, 2), 'scene_seconds': [round(d, 2) for d in durs], 'motion': 'animated',
            'status': 'HOLD_EDITORIAL_REVIEW_REQUIRED', 'caption_safe_zone': 'PASS' if wide<=940 else 'FAIL'}
