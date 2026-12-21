"""The king's articulated SVG rig. Only the timing table is needed at runtime."""
from math import sin, cos, pi

W, H = 300, 224
POSES = ('nuzzle', 'peek', 'hop', 'doze')
RUMP_POSES = ('scratch', 'rub')
ALL_POSES = (*POSES, *RUMP_POSES)
FPS = 50
COUNTS = dict(nuzzle=62, peek=56, hop=52, doze=79, scratch=82, rub=106, idle=72)
IDLE_FPS = 24

def clamp(t):
    return max(0., min(t, 1.))

def ease(t):
    u = clamp(t)
    return u*u*(3-2*u)

def bump(t, a, b):
    return sin(pi*clamp((t-a)/(b-a)))**2

def hold(t, a, b, c, d):
    return ease((t-a)/(b-a)) * (1-ease((t-c)/(d-c)))

def params(pose, t):
    p = dict(up=0., sx=1., sy=1., tilt=0., head=0., nod=0., ear=0., tuck=0.,
             effect=0., peek=0., blink=0., press=0., prop=0., lift=0., beat=0., lean=0., wag=0., crown=0.)
    if pose == 'idle':
        k = sin(2*pi*t)
        p.update(sy=1+.013*k, nod=-1.15*k, ear=2*bump(t,.60,.78), blink=bump(t,.68,.76))
    elif pose == 'scratch':
        # Brace both front feet while the hind paw sweeps up the flank.
        lift=hold(t,.06,.27,.76,.96)
        phase=clamp((t-.26)/.50)
        beat=sin(4*pi*phase)**2
        follow=sin(4*pi*clamp((t-.286)/.50))**2
        p.update(lift=lift,beat=beat,lean=-3*lift,head=-6*lift-1*follow,
                 nod=4*lift+follow,ear=4*lift-9*follow,crown=4*follow,
                 wag=-5*lift+3*follow,blink=lift,effect=hold(t,.17,.35,.72,.95))
    elif pose=='rub':
        # Brace the front paws, lean into the stump and slide the hips along it.
        press=hold(t,.055,.21,.81,.965)
        phase=clamp((t-.21)/.60)
        slide=sin(5*pi*phase)**2
        follow=sin(5*pi*clamp((t-.235)/.60))**2
        p.update(press=press,prop=hold(t,0,.15,.87,1),beat=slide,
                 lean=2*press-.8*follow,nod=2*press-1.2*follow,
                 wag=press*(5-11*slide),head=-3*press+1.3*follow,
                 blink=press,ear=-3*press+5*slide,crown=2*follow,
                 effect=hold(t,.16,.32,.78,.96))

    elif pose == 'nuzzle':
        k=hold(t,.01,.32,.62,.99)
        rub=sin(4*pi*t)*k
        p.update(blink=k,head=-10*k+5*rub, lean=-7*k, nod=3*k+4*rub, sy=1-.034*k,
                 ear=12*k-6*rub, crown=-7*rub, effect=hold(t,.13,.36,.72,1))
    elif pose == 'hop':
        u=clamp((t-.24)/.48)
        rise=4*u*(1-u)
        crouch=bump(t,.01,.24)
        land=bump(t,.72,.95)
        spring=bump(t,.20,.45)
        p.update(up=36*rise, sx=1+.108*crouch+.119*land-.045*spring,
                 sy=1-.15*crouch-.17*land+.054*spring+.022*bump(t,.91,1),
                 tilt=-4*rise, tuck=12*rise, ear=10*rise-10*land,
                 nod=5*crouch+5*land+4*rise, crown=5*rise-8*land, effect=land)
    elif pose == 'peek':
        k=hold(t,.15,.31,.66,.91)
        p.update(blink=k,peek=k, head=6*k, nod=-4*k, ear=10*k+9*bump(t,.35,.53), effect=k)
    elif pose == 'doze':
        k=hold(t,.04,.5,.72,.99)
        p.update(blink=k,head=-6*k, nod=10*k, sy=1-.085*k, ear=-10*k, crown=9*k, effect=k)
    return p

INK='#493b37'
DEFS="""<defs>
<linearGradient id="body" x2=".22" y2="1"><stop stop-color="#cab4a5"/><stop offset=".48" stop-color="#ac9488"/><stop offset="1" stop-color="#896f64"/></linearGradient>
<linearGradient id="fur" x2=".12" y2="1"><stop stop-color="#dfcdbf"/><stop offset=".55" stop-color="#c5afa3"/><stop offset="1" stop-color="#ac9386"/></linearGradient>
<linearGradient id="hind" x2="0" y2="1"><stop stop-color="#a48979" stop-opacity="0"/><stop offset=".55" stop-color="#927867"/><stop offset="1" stop-color="#735e54"/></linearGradient>
<linearGradient id="foot" x2="0" y2="1"><stop stop-color="#9c8978"/><stop offset="1" stop-color="#6f5c51"/></linearGradient>
<linearGradient id="nose" x2="0" y2="1"><stop stop-color="#695852"/><stop offset="1" stop-color="#403430"/></linearGradient>
<linearGradient id="gold" x2=".15" y2="1"><stop stop-color="#fff199"/><stop offset=".68" stop-color="#ffbd3e"/><stop offset="1" stop-color="#f89131"/></linearGradient>
<radialGradient id="pink"><stop stop-color="#fc8774"/><stop offset="1" stop-color="#ff927d" stop-opacity="0"/></radialGradient>
<radialGradient id="cheek"><stop stop-color="#f8e7cc"/><stop offset="1" stop-color="#f2debd" stop-opacity="0"/></radialGradient>
<radialGradient id="socket"><stop stop-color="#63534c" stop-opacity=".65"/><stop offset="1" stop-color="#685951" stop-opacity="0"/></radialGradient>
<linearGradient id="paw" x2="1" y2="0"><stop stop-color="#d7bfae"/><stop offset=".54" stop-color="#b99e8c"/><stop offset="1" stop-color="#b99e8c" stop-opacity="0"/></linearGradient>
</defs>"""

def star(x,y,s):
    return f'<path transform="translate({x} {y}) scale({s})" fill="#ffce55" stroke="#99512c" stroke-width="1.7" d="M0 -11 Q2 -2 9 0 Q2 2 0 11 Q-2 2 -9 0 Q-2 -2 0 -11Z"/>'

def heart(x,y,s):
    return f'<path transform="translate({x} {y}) scale({s}) rotate(13)" fill="#ff7c69" stroke="#743c39" stroke-width="2.8" d="M0 10 C-25 -3 -8 -17 0 -8 C9 -17 24 -2 0 10Z"/>'


def eye(x,y,blink,smile,glance=0):
    openness=1-blink
    return f"""<g transform="translate({x} {y})">
    <ellipse rx="25" ry="21" fill="url(#socket)" stroke="none"/>
    <g transform="scale(1 {openness})">
    <ellipse rx="5" ry="5.5" fill="#241f20" stroke-width="1.4"/>
    <circle cx="{-2+glance}" cy="-2.8" r="1.55" fill="#fff9ee" stroke="none"/></g>
    <path opacity="{blink}" fill="none" d="M-7 1 q7 {6-13*smile} 14 0"/></g>"""

def face(p):
    e,blink,peek=p['ear'],p['blink'],p['peek']
    smile=max(p['lift'],p['press'])
    return f"""<g transform="translate({p['lean']} {p['nod']}) rotate({p['head']} 104 133)">
    <g transform="rotate({-.65*e} 53 87) translate(54 89) scale(.73 .66) translate(-53 -87)">
    <path fill="url(#fur)" d="M43 102 Q31 82 38 55 Q56 59 71 80Z"/>
    <path fill="#96776c" stroke="none" d="M45 88 Q39 78 42 64 L60 81Z"/></g>
    <g transform="rotate({.65*e} 137 86) translate(134 88) scale(.73 .66) translate(-137 -86)">
    <path fill="url(#fur)" d="M113 81 Q130 63 151 54 Q158 78 146 103Z"/>
    <path fill="#92726a" stroke="none" d="M124 82 L147 64 Q146 84 138 90Z"/></g>
    <path fill="url(#fur)" d="M37 98 Q48 79 71 76 L67 73 Q77 71 84 73 L81 70 Q103 68 117 77
      Q149 86 158 117 L162 115 L161 126 Q167 134 166 143 L161 140
      Q160 152 151 159 L151 154 Q140 168 117 172 Q96 184 63 179
      Q40 176 31 160 L31 165 Q18 153 21 138 L17 141 Q17 131 24 122 L21 121 Q24 110 37 98Z"/>
    <path fill="#eee1c8" stroke="none" d="M36 107 Q45 87 68 81 L65 85 L81 80 Q57 89 48 100 L49 96Z"/>
    <path fill="none" stroke="#867365" stroke-width="2.6" d="M133 107l5 5 M144 111l4 6 M143 143l-6 5 M39 147l4 4"/>
    <path fill="none" stroke="#eadac1" stroke-width="3.4" d="M39 109l8 -4 M106 103l10 3"/>
    <ellipse cx="76" cy="151" rx="60" ry="36" fill="url(#cheek)" stroke="none"/>
    <ellipse cx="39" cy="138" rx="17" ry="10" opacity=".31" fill="url(#pink)" stroke="none"/>
    <ellipse cx="125" cy="137" rx="21" ry="11" opacity=".31" fill="url(#pink)" stroke="none"/>
    {eye(39,122,blink,smile)}{eye(118,120,blink*(1-peek),smile,2*peek)}
    <path fill="none" stroke="#ffe2bf" stroke-width="2.4" d="M36 138l2 -3 M42 138l2 -3 M120 136l2 -3 M126 136l2 -3"/>
    <path stroke-width="2.5" fill="none" d="M75 155v5 M68 160q7 6 14 -1"/>
    <path fill="url(#nose)" stroke="#312827" stroke-width="3.5" d="M49 136 C50 124 62 121 76 121 C94 121 104 126 102 137
      C100 147 86 158 76 158 C65 158 48 146 49 136Z"/>
    <path stroke="none" fill="#362b29" d="M54 136q6 -6 10 5q-7 -4 -10 -5 M97 135q-7 -5 -10 6q6 -4 10 -6"/>
    <path fill="none" stroke="#948379" stroke-width="4" d="M60 133 Q64 127 74 128"/>
    <path fill="none" stroke="#201c1b" stroke-width="4.2" d="M58 141q0 4 7 6 M92 140q0 4 -7 7"/>
    <g transform="translate(88 72) rotate({-8+p['crown']})">
    <path fill="url(#gold)" stroke-width="3.6" d="M-19 4 L-25 -20 L-10 -12 L0 -29 L10 -12 L25 -20 L19 4 Q0 0 -19 4Z"/>
    <path stroke="#fffaac" stroke-width="2.8" d="M-14 -2l28 0"/>
    <path fill="#ed6444" stroke-width="1.6" d="M0 -16l4 5 -4 4 -4 -4Z"/>
    </g></g>"""

def grip(y,angle):
    return f"""<g transform="translate(68 {y}) rotate({angle})" stroke-width="2.1">
      <path d="M8 -10 C-2 -9 -10 -14 -16 -8 Q-20 -5 -18 -3 Q-22 0 -18 4 Q-18 11 -7 11 L8 10" fill="url(#fur)"/>
      <path d="M-15 -3 q4 -2 7 0 M-15 4 q4 -2 7 0" fill="none" stroke="#866b59" stroke-width="1.2"/>
      <g fill="#100e10" stroke="none">
        <ellipse cx="-17.3" cy="-6" rx="3.7" ry="2.15" transform="rotate(-19 -17.3 -6)"/>
        <ellipse cx="-19" cy=".5" rx="3.9" ry="2.25"/>
        <ellipse cx="-16.6" cy="7" rx="3.6" ry="2.15" transform="rotate(19 -16.6 7)"/>
      </g>
    </g>"""


def resting():
    p=params('idle',0)
    p['blink']=1
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="68" height="93" viewBox="0 0 68 93">
      {DEFS}<g stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">
      <path fill="url(#body)" d="M76 24 Q51 16 48 46 Q34 86 73 89Z" stroke-width="2"/>
      <path fill="#f46b46" d="M40 66 Q52 62 68 49 L74 65 Q55 81 42 75Z" stroke-width="2"/>
      <g transform="translate(44 44) rotate(-19) scale(.48) translate(-100 -115)">
      {face(p)}</g>
      {grip(21,-8)}{grip(76,7)}
      </g></svg>"""

def toes(lift=0):
    # Align the staggered tips with the sole while bearing weight.
    contact=1-lift
    return f"""<path fill="url(#foot)" d="M-13 -12 Q-15 -7 -21 -5 Q-28 -1 -23 4 Q-21 8 -11 8 L6 8 Q17 8 14 -10"/>
      <path stroke="#c7aa94" stroke-width="2" fill="none" d="M-18 -2l4 -2 M-11 0l4 -2"/>
      <g fill="#100e10" stroke="none">
        <path transform="translate(0 {4.6*contact})" d="M-22 -3 Q-29 -3 -30 5 Q-27 3 -22 2 Q-19 0 -22 -3"/>
        <path transform="translate(0 {2.6*contact})" d="M-16 -1 Q-23 0 -23 7 Q-19 4 -15 4 Q-12 1 -16 -1"/>
        <path transform="translate(0 {1.6*contact})" d="M-9 0 Q-16 2 -15 8 Q-12 5 -8 5 Q-5 2 -9 0"/>
      </g>"""

def foot(x,y,angle=0):
    return f"""<g transform="translate({x} {y}) rotate({angle})">
      <path fill="url(#foot)" d="M-18 -40 Q-19 -29 -21 -23 L-17 -26 Q-18 -17 -14 -10 L-17 -12 L-14 -5 Q0 4 14 -6 L19 -17 L15 -15 Q21 -25 18 -38"/>
      {toes()}</g>"""

def arm(p):
    return foot(141,191-p['tuck'], -p['tuck']*.6)

def hind_pose(p):
    # Draw the hock inwards and shorten the projected shin as the paw lifts.
    lift,beat=p['lift'],p['beat']
    return (232+6*lift, 151+p['wag']*.55-lift*(12+9*beat),
            40-p['tuck']-.55*p['wag']-lift*(8+5*beat),
            lift*(42+22*beat))

def haunch(p):
    x,y,length,angle=hind_pose(p)
    return f"""<g transform="translate({x} {y}) rotate({angle})">
      <path fill="url(#hind)" d="M19 -10 Q30 1 27 17 L24 13 Q24 {length-14} 14 {length-7}
        Q0 {length+7} -14 {length-7} L-21 {length-15} L-20 {length-9}
        C-33 {length-19} -35 -6 -14 -17"/>
      <path fill="none" stroke="#d5bca6" stroke-width="2.7" d="M-22 1 l4 -6 M-16 3l3 -4 M16 13l-2 5"/>
      <g transform="translate({5*p["lift"]} {length-6*p["lift"]}) rotate({-angle*.26})">{toes(p["lift"])}</g></g>"""

def stump(amount):
    if amount==0:
        return ''
    return f"""<g transform="translate(279 197) scale({amount})" stroke-width="3.4">
      <path fill="#946046" d="M-16 -74 L12 -74 Q11 -17 16 0 L-21 0 Q-14 -19 -16 -74Z"/>
      <path fill="none" stroke="#624032" stroke-width="2.7" d="M-7 -38l-1 19 M3 -62l1 17 M5 -30l2 20"/>
      <ellipse cy="-74" cx="-2" rx="14.4" ry="6.4" fill="#efc289"/>
      <path fill="#9bb782" d="M4 -77 Q3 -94 14 -96 Q18 -82 4 -77Z"/>
      </g>"""

def art(pose,t):
    p=params(pose,t)
    up,sy,sx=p['up'],p['sy'],p['sx']
    h,beat,k=p['wag'],p['beat'],p['effect']
    tuck,press=p['tuck'],p['press']
    # The contact surface stays fixed while the pelvis slides and compresses.

    out=f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 300 224">
    {DEFS}<g stroke="{INK}" stroke-width="3.3" stroke-linejoin="round" stroke-linecap="round">
    <ellipse cx="154" cy="199" rx="{112-up*.9}" ry="{8-up*.1}" fill="#d8ad88" stroke="none" opacity="{1-.006*up}"/>
    {stump(p['prop'])}
    <g transform="translate(150 {197-up}) rotate({p['tilt']}) scale({sx} {sy}) translate(-150 -197)">
    {foot(91,190-tuck)}{foot(188,190-tuck)}
    <path fill="url(#body)" d="M86 109 Q112 77 147 {73+h*.3}
      L141 {69+h*.3} Q155 {71+h*.3} 171 {67+h*.6} L164 {63+h*.6}
      C216 {55+h} 250 {66+h} 266 {96+h} L267 {91+h}
      Q277 {110+h} 275 {126+h} L279 {123+h}
      Q278 {157+h} 259 {170+h} L263 {170+h}
      Q244 {184+h} 215 {182+h*.6} L219 {185+h*.6}
      Q195 {182+h*.5} 172 184 L176 187 Q141 186 105 173Z"/>
    <g transform="translate(0 {h*.8})">
    <path stroke="#e2ceb9" stroke-width="3.4" opacity=".7" fill="none" d="M172 75 Q192 68 207 71 M214 72l9 2 M231 76l6 3"/>
    <path stroke="#594a40" stroke-width="3.1" opacity=".6" fill="none" d="M212 89l-4 5 M222 91l-4 5 M244 108l-5 6 M235 106l-3 3 M189 83l-4 3"/>
    <path stroke="#e2d6c1" opacity=".54" stroke-width="2.8" d="M202 80l5 -3 M238 84l4 3 M230 94l-3 3"/>
    </g>

    <path fill="#c74e34" d="M151 121 Q177 100 198 109 L186 120 L196 129 Q171 136 154 138Z"/>
    <path fill="#f46b46" d="M112 162 Q161 151 161 103 Q183 111 175 138 Q170 166 135 178 Q124 178 112 162Z"/>
    <circle cx="161" cy="159" r="9" fill="url(#gold)" stroke-width="3"/>
    <path d="M160 164v3" stroke-width="3"/>
    {arm(p)}{haunch(p)}{face(p)}</g>"""
    if pose in RUMP_POSES:
        out+=heart(228+12*t,53-25*t,k)+heart(252,70-22*t,.57*k)
        x,y=(250,119) if pose=='scratch' else (264,94)
        out+=f'<path transform="translate({x} {y+h})" opacity="{beat}" stroke="#ffbe53" stroke-width="4" fill="none" d="M0 -9l8 -6 M2 0l11 -1 M0 8l9 5"/>'
    if pose=='nuzzle':
        out+=heart(34-9*t,69-35*t,k)+heart(61-7*t,42-24*t,k*.54)
    if pose=='peek':
        out+=star(186,60,k)+star(199,43,k*.55)
    if pose=='hop':
        out+=star(23,176,k)+star(285,179,k)
    if pose=='doze':
        for i in range(2):
            out+=f'<path transform="translate({172+16*i} {71-18*i-14*t}) scale({k*(1+i*.3)})" d="M-5 -4h10l-10 10h10" stroke-width="3" fill="none"/>'
    return out+'</g></svg>'

