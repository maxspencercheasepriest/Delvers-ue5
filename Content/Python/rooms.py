"""Rooms behind the lit windows. The pane is as flat as ever, but the graphics card follows your line of sight through it into a room that isn't there: wallpaper, panelling,
a floor, a lamp, a cupboard, a table and chair, curtains. So it shifts as you walk past, costs no models and no lamps, and nobody can get in.
Which room it is comes from where the window stands, so two of the same front never show the same one, and it is the same for everybody.
Art/kit.py's pane() tells each window how big it is. This file has the sums, and the numbers to change. Pictures without Unreal: Art/weather_preview.py."""

GLOW = 1.1              # how bright the rooms are. The old flat glow was about as bright over a whole window
HALL = 2.6              # a window wider than this (m), or half as high again, looks into a workshop or a hall instead of a sitting room
TALL, BROAD = 8., 8.    # the biggest window there can be (m): pane() writes its size as a share of this
FADE = (14., 45.)       # small patterns melt away between these distances (m), before they could flicker
GLASS = 3.              # how wide the picture of dirty glass is (m)

#        U: where on the pane, metres from the middle of its foot. V: the way back to your eye (right, down, out). S: how high and wide the window is, and which one of its front.
#        O: where the front stands, folded into 0 to 1. Far: how far off you are (cm). Dirt: the picture of dirty glass.
ROOM = """
float High = S.x * TALL, Wide = S.y * BROAD, Id = floor(S.z * 15. + .5);
float3 o3 = floor(O * 512. + .5);
float4 r = frac(float4(o3.x, o3.y, o3.z, o3.x) * float4(.1031, .1030, .0973, .1099) + Id * float4(.317, .713, .129, .531));
r += dot(r, r.wzxy + 33.33); r = frac((r.xxyz + r.yzzw) * r.zywx);
float4 e = r; e += dot(e, e.yxwz + 19.19); e = frac((e.xxyz + e.yzzw) * e.zywx);
float hall = Wide > HALL || High > HALL * 1.5 ? 1. : 0.;
float fine = 1. - saturate((Far * .01 - FADE0) / (FADE1 - FADE0));

float3 d = float3(-V.x, V.y, max(V.z, .04)); d.xy += .012 * float2(sin(U.y * 9. + Id), sin(U.x * 11. + U.y * 3.)); d = normalize(d);
float3 o = float3(U.x, U.y, 0.);
float3 lo = float3(-Wide * .5 - lerp(.2 + 1.5 * r.x, 1.5, hall), -lerp(.62 + .3 * r.y, 1.1, hall), 0.), hi = float3(Wide * .5 + lerp(.2 + 1.5 * r.z, 1.5, hall), High + lerp(.2 + .5 * r.w, .7, hall), lerp(2.4 + 1.8 * e.x, 6.5, hall));
float3 w = max(abs(d), .0001); d = float3(d.x < 0. ? -w.x : w.x, d.y < 0. ? -w.y : w.y, w.z);
float3 side = float3(d.x > 0. ? hi.x : lo.x, d.y > 0. ? hi.y : lo.y, hi.z), t3 = (side - o) / d;
float t = min(t3.x, min(t3.y, t3.z)); float3 h = o + d * t, n = float3(0., 0., -1.);
if (t3.x <= t) n = float3(d.x > 0. ? -1. : 1., 0., 0.); else if (t3.y <= t) n = float3(0., d.y > 0. ? -1. : 1., 0.);
float up = h.y - lo.y, run = abs(n.x) > .5 ? h.z : h.x, room = hi.y - lo.y;

float3 paper = e.y < .25 ? float3(.30, .34, .22) : e.y < .5 ? float3(.42, .15, .11) : e.y < .75 ? float3(.50, .36, .18) : float3(.24, .29, .33);
paper = lerp(paper, float3(.36, .27, .20), hall);
float stripe = frac(run * 4.5) < .5 ? 1. : .72, sprig = saturate(1.6 - 9. * length(frac(float2(run, up) * 3.) - .5));
float3 col = paper * lerp(1., lerp(lerp(stripe, 1. + .7 * sprig, step(.5, e.z)), .82 + .18 * step(.12, frac(up * 6.)), hall), fine);
if (up < .95 && hall < .5) { float2 q = abs(frac(float2(run * 1.7, up / .95)) - .5); col = float3(.15, .085, .045) * lerp(1., q.x < .36 && q.y < .34 ? 1.25 : .8, fine); if (up > .89 || up < .13) col = float3(.21, .12, .065); }
if (room - up < .16) col = float3(.46, .38, .28);
if (n.y > .5) { col = float3(.20, .12, .07) * lerp(1., (.75 + .5 * frac(floor(h.x * 6.) * .618)) * (frac(h.x * 6.) < .07 ? .4 : 1.), fine); float2 q = (h.xz - float2(.5 * (lo.x + hi.x), hi.z * .55)) / float2(1.15, .85); float a = dot(q, q); if (a < 1. && hall < .5) col = a > .8 ? float3(.36, .24, .12) : float3(.27, .07, .05); }
if (n.y < -.5)
{
    float2 q = float2(h.x - lerp(lo.x, hi.x, .35 + .3 * r.w), h.z - hi.z * lerp(.5, .4, hall)); float a = length(q), beam = frac(h.z * (hall > .5 ? .8 : 1.5) + e.y);
    col = float3(.27, .21, .15) * (.72 + .28 * sin(h.x * 2.3 + 3. * sin(h.z * 1.9 + e.x * 6.)));
    if (hall > .5 || e.w > .55) { col *= beam < .24 ? .28 : beam < .32 ? .6 : 1.; }
    else if (a < .42) col *= a > .37 ? .5 : 1.12 + .22 * fine * sin(atan2(q.y, q.x) * 12.) * step(.12, a);
    if (min(min(h.x - lo.x, hi.x - h.x), hi.z - h.z) < .17) col = float3(.20, .15, .105);
}

if (n.z < -.5 && hall < .5)
{
    float at = lerp(lo.x + .75, hi.x - .75, e.w), x = h.x - at;
    if (e.z < .4) { if (abs(x) < .54 && up < 2.12) { float2 q = abs(frac(float2(x / .92 + .5, up / 1.02) * float2(2., 1.)) - .5); col = abs(x) > .46 || up > 2.04 ? float3(.24, .14, .08) : float3(.13, .07, .04) * (q.x < .33 && q.y < .38 ? 1.35 : 1.); if (length(float2(x - .38, up - 1.)) < .035) col = float3(.8, .5, .2); } }
    else if (e.z < .7) { if (abs(x) < .72 && up < 1.22) { col = up > 1.1 ? float3(.40, .32, .25) : float3(.25, .20, .16); if (abs(x) < .4 && up < .82) col = float3(.02, .012, .01) + float3(1.6, .32, .05) * saturate(1. - 2.6 * length(float2(x, up - .12))); } if (abs(x) < .5 && up > 1.4 && up < 2.15) col = abs(x) > .43 || up < 1.47 || up > 2.08 ? float3(.55, .36, .14) : float3(.10, .10, .09); }
    else if (abs(x) < .7 && up < 2.05) { float a = frac(up * 2.9), b = frac(floor(x * 17.) * .618 + floor(up * 2.9) * .37); col = a < .12 || abs(x) > .64 ? float3(.20, .115, .06) : a < .55 + .35 * b ? lerp(float3(.09, .06, .045), lerp(float3(.38, .10, .07), float3(.15, .22, .16), b), fine) : float3(.03, .02, .015); }
}
if (n.x != 0. && hall < .5) { float2 q = abs(float2(h.z - hi.z * (.35 + .3 * r.y), up - 1.62)); if (q.x < .30 && q.y < .38) col = q.x > .24 || q.y > .32 ? float3(.50, .33, .13) : lerp(float3(.12, .10, .07), float3(.34, .28, .19), saturate(1. - 4. * length(q / float2(1., 1.3)))); }

float left = r.x > r.z ? 1. : -1.;
float3 lamp = float3(lerp(lo.x, hi.x, .35 + .3 * r.w), lo.y + min(room - .75, 2.25 + 1.6 * hall), hi.z * lerp(.5, .4, hall));
for (int i = 0; i < 4; i++)
{
    float3 a, b, c; float mid = .5 * (lo.x + hi.x) + (r.y - .5) * .7;
    if (hall > .5) { float x = lerp(lo.x, hi.x, (i + .5) * .25); a = float3(x - .13, lo.y, 2.2 + 1.7 * (i % 2)); b = float3(x + .13, hi.y, a.z + .26); c = float3(.10, .075, .06); }
    else if (i == 0) { a = float3(left > 0. ? hi.x - .55 : lo.x, lo.y, hi.z * .45); b = float3(left > 0. ? hi.x : lo.x + .55, lo.y + 1.35 + .75 * e.y, a.z + 1.05); c = float3(.17, .09, .05); }
    else if (i == 1) { a = float3(mid - .62, lo.y + .70, .95); b = float3(mid + .62, lo.y + .76, 1.75); c = float3(.30, .17, .09); }
    else if (i == 2) { a = float3(mid - .52, lo.y, 1.05); b = float3(mid + .52, lo.y + .70, 1.65); c = r.w < .45 ? float3(.46, .40, .31) : float3(.07, .04, .025); }
    else { a = float3(mid + left * .95 - .22, lo.y + .3, 1.2); b = float3(mid + left * .95 + .22, lo.y + 1.12, 1.27); c = float3(.13, .07, .04); }
    float3 p = (a - o) / d, q = (b - o) / d, m = min(p, q), z = max(p, q); float in_ = max(m.x, max(m.y, m.z)), out_ = min(z.x, min(z.y, z.z));
    if (in_ < out_ && in_ > .02 && in_ < t) { t = in_; h = o + d * t; n = m.x >= in_ ? float3(d.x > 0. ? -1. : 1., 0., 0.) : m.y >= in_ ? float3(0., d.y > 0. ? -1. : 1., 0.) : float3(0., 0., -1.); col = c; }
}

float3 l = lamp - h; float far2 = dot(l, l), reach = sqrt(far2);
float shine = (.25 + .75 * saturate(dot(n, l) / reach)) * lerp(2.1, 4.2, hall) / (.5 + far2 * lerp(1.5, .4, hall)) + .07;
shine *= .62 + .38 * saturate((h.y - lo.y) * 3. + (n.y > .5 ? .7 : 0.));
float3 warm = lerp(float3(1., .42, .11), float3(1., .54, .20), e.x), light = col * shine * warm;
float along_ = dot(lamp - o, d), off = length(o + d * along_ - lamp);
if (along_ > 0. && along_ < t + .15) { light += warm * (3.2 * saturate((.105 - off) * 40.) + .16 * exp(-off * 5.)); float cord = abs(o.x + d.x * lamp.z / d.z - lamp.x); if (cord < .012 && o.y + d.y * lamp.z / d.z > lamp.y) light *= lerp(1., .25, fine); }

float3 k = o + d * (.10 / d.z);
if (hall < .5)
{
    float drop = saturate((High - k.y) / max(High, .5)), open = Wide * .5 * (.58 + .38 * e.w) + Wide * .13 * (drop - .5) * (drop - .5) * 4., fold = .62 + .38 * sin(k.x * 46. + 2.5 * sin(k.y * 1.7 + r.x * 6.));
    float3 cloth = r.w < .35 ? float3(.52, .15, .08) : r.w < .7 ? float3(.44, .33, .16) : float3(.30, .27, .15);
    if (abs(k.x + (r.y - .5) * .12 * Wide) > open) light = cloth * warm * lerp(.62, fold, fine) * (.30 + .30 * drop);
    float blind = High * (1. - .5 * saturate(e.y * 2.2 - .9)) + k.x * .05 * (e.x - .5);
    if (k.y > blind) light = float3(.62, .42, .20) * warm * (.55 + .12 * fold * fine) * (k.y < blind + .05 ? .55 : 1.);
    if (e.z > .55 && k.y < High * .46) light = lerp(light, float3(.55, .45, .30) * warm * (.42 + .2 * fold * fine), .45);
}
if (hall < .5)                                                         // what stands on the sill, dark against the light
{
    float3 j = o + d * (.05 / d.z);
    for (int i = 0; i < 4; i++)
    {
        float a = frac(r.x * 7.31 + i * .618), b = frac(e.y * 5.17 + i * .414), x = j.x - ((i + .5) * .25 - .5 + (a - .5) * .12) * Wide * .9, y = j.y - .03, wide = -1.;
        if (b < .22) wide = y < .19 ? .042 : y < .25 ? .042 - (y - .19) * .45 : y < .31 ? .014 : -1.;                                   // a bottle
        else if (b < .38) wide = y < .03 ? .055 : y < .16 ? .016 : y < .19 ? .035 : y < .29 ? .012 : -1.;                              // a candlestick
        else if (b < .52) wide = y < .13 ? .05 + y * .22 : y < .16 ? .09 : y < .46 ? .05 + .085 * abs(sin(y * 21. + a * 6.)) * (1. - (y - .16) * 1.4) : -1.;   // a dead plant in its pot
        else if (b < .64) wide = y < .05 ? .13 : y < .09 ? .105 : y < .135 ? .12 : -1.;                                                // books
        if (abs(x) < wide) light = light * .10 + warm * .012;
    }
}
float edge = saturate(8. * min(Wide * .5 - abs(U.x), min(U.y, High - U.y))); 
return light * (GLOW_ * (.7 + .6 * r.z)) * lerp(.45, 1., edge) * lerp(.55, 1.25, saturate(Dirt * 2.2));
"""


def code(s=ROOM):
    """The sums with the numbers above written into them."""
    for k, v in dict(HALL=HALL, TALL=TALL, BROAD=BROAD, FADE0=FADE[0], FADE1=FADE[1], GLOW_=GLOW).items():
        s = s.replace(k, repr(float(v)))
    return s
