# Motion recipes (extracted from the reference template)

Each recipe says **what it is for**, the code, and the knobs. All of them are pure functions of time.

## Table of contents
1. [Helpers: clamp, lerp, easing](#1-helpers-clamp-lerp-easing)
2. [Damped spring](#2-damped-spring)
3. [Precomputed chase physics (240 Hz table)](#3-precomputed-chase-physics-240-hz-table)
4. [Goo / metaball](#4-goo--metaball)
5. [Squash and stretch](#5-squash-and-stretch)
6. [Drop and bounce](#6-drop-and-bounce)
7. [Letters that spill out and land](#7-letters-that-spill-out-and-land)
8. [Star twinkle](#8-star-twinkle)
9. [Icon glide with overshoot](#9-icon-glide-with-overshoot)
10. [Outro: draw everything back in](#10-outro-draw-everything-back-in)

## 1. Helpers: clamp, lerp, easing

```js
const cl = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));   // progress 0..1 of t inside [a, b]
const lp = (a, b, k) => a + (b - a) * k;                                // linear interpolation
const E = {
  o:  k => 1 - (1 - k) ** 3,                                            // ease-out: fast start, gentle stop
  io: k => k < .5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2,             // ease-in-out
  b:  k => 1 + 2.70158 * (k - 1) ** 3 + 1.70158 * (k - 1) ** 2,         // back-out: overshoots 1, then returns
};
// usage: a thing grows between 600 and 1400 ms with a slight overshoot
const size = 40 * E.b(cl(t, 600, 1400));
```

Pick by feel: `o` for arrivals, `io` for transformations, `b` for "pop". Never use linear for anything organic.

## 2. Damped spring

Closed-form step response of a damped oscillator. `w` = stiffness (higher = faster), `z` = damping (0.2 bouncy, 0.55 lively, 0.8 gentle).

```js
const spr = (u, w = 13, z = .55) => {            // u = seconds since the trigger; returns [position 0..1, velocity]
  if (u <= 0) return [0, 0];
  const d = w * Math.sqrt(1 - z * z), e = Math.exp(-z * w * u);
  return [1 - e * (Math.cos(d * u) + z * w / d * Math.sin(d * u)), w * w / d * e * Math.sin(d * u)];
};
const [p, v] = spr((t - LIFT) / 1000);           // icon glide; v can drive a tiny stretch
```

## 3. Precomputed chase physics (240 Hz table)

When a body *chases* a moving target, its position depends on its history, so it is not a closed-form function of `t`. Simulate once at load with a fixed step, store the result, and let `render(t)` read it:

```js
const DT = 1 / 240, N = Math.ceil(END / 1000 / DT) + 1, D = new Float32Array(N * 12 * 6);
// for each step n and each dot i: s.vx += (k*k*(target - s.x) - 2*z*k*s.vx) * DT; s.x += s.vx * DT; ...
D.set([s.x, s.y, s.squash, s.angle, s.trailX, s.trailY], (n * 12 + i) * 6);
// render(t): const n = Math.round(t / 1000 / DT); const x = D[(n * 12 + i) * 6];
```

Three coupled springs per dot in the template: position (`k1=15, z1=.5`, overshoots), squash (`k2=22, z2=.35`, wobbles), trailing droplet (`k3=13, z3=.8`, lags). Why a fixed step: it makes the result identical on every machine and lets you seek to any time.

## 4. Goo / metaball

Blur the shapes, then threshold the alpha channel: nearby blobs fuse into one, edges stay crisp.

```html
<filter id="goo" filterUnits="userSpaceOnUse" x="0" y="0" width="1254" height="1254" color-interpolation-filters="sRGB">
  <feGaussianBlur stdDeviation="13"/>
  <feColorMatrix values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 24 -10.5"/>
</filter>
```

The last matrix row (`24`, `-10.5`) maps blurred alpha `a` to `24a - 10.5`: below about 0.44 it is transparent, above about 0.48 it is opaque. A larger `stdDeviation` makes blobs reach further to join; a larger multiplier makes the edge sharper. Reveal the finished logo by growing a circular `<mask>` and then clipping the goo group to the final shape (`#sh`).

## 5. Squash and stretch

An ellipse whose long axis follows the velocity: stretch while moving fast, squash on stopping.

```js
d.setAttribute('rx', r * (1 + q)); d.setAttribute('ry', r / (1 + q));
d.setAttribute('transform', `rotate(${angleDeg} ${x} ${y})`);   // angle = atan2(vy, vx) of the dot
```

`q` comes from the squash spring in recipe 3 (clamped to -0.4..0.9). Keep area roughly constant (`rx * ry = r^2`): it is what makes it read as soft matter.

## 6. Drop and bounce

Free fall under gravity `GR`, optional upward toss `u`, restitution `re`, squash on impact.

```js
const GR = 4600;                                  // stage units / s^2
function drop(t, H, u = 0, re = .45) {            // t seconds since release, H start height -> [height, speed down, squash]
  /* free fall, then up to 8 bounces, each keeping `re` of the speed; see the template for the body */
}
const hits = (H, u, re) => { /* returns [[impactTime, impactSpeed], ...] */ };
```

`hits()` returns the exact impact times and speeds with the same maths. **Use it for sound.** Restitution: 0.3 (heavy, wooden), 0.45 (rubber), 0.6 (lively). A tiny squash (`<= 0.3`) on impact sells weight.

## 7. Letters that spill out and land

Each letter is a round-capped monoline glyph (`GL`). For every letter: spawn at a pile near the centre (`ox` pulls it towards the centre), pop in with `E.b`, tumble (`r0` rotation decays by a spring), then `drop()` onto its baseline. Order: outer letters first, centre last (`s = s0 + min(i, n-1-i) * ds`). Variety per letter comes from the seeded `rnd(i)`, never `Math.random()`.

Why strokes instead of a font: no loading, no fallback fonts, one file, and glyphs can be squashed and rotated cleanly.

## 8. Star twinkle

Drop in (recipe 6) with a quarter-turn spin that unwinds, then a decaying oscillation of scale and tilt:

```js
const sk = (t - SK[k]) / 1000;
const tw = (sk > 0 ? Math.exp(-3.2 * sk) : 0) * Math.sin(11.3 * sk);   // twinkle: decays in about a second
// scale(1 + .35*tw), rotate(14*tw); small companion stars pop with a sin(pi*u) envelope
```

The sound uses the same `tw` formula for its gain curve, which is why the shimmer breathes with the star.

## 9. Icon glide with overshoot

Move and scale the finished icon with `spr()` (recipe 2): `translate(CX, CY + DY * p)` and `scale(1 + (SC - 1) * p)`. Add `sq = .0055 * v` to stretch slightly along the motion when velocity `v` is high.

## 10. Outro: draw everything back in

A `loop` flag adds an exit: letters shrink out in reverse order, the stars and the crisp mark shapes scale to zero, and the plate's circular mask closes. All of it is gated by `loop ? ... : 0`, so the default (non-loop) version holds on the logo. The outro sound is a separate offline render (`score(c, 'outro')`) mixed in 1.15 s before the end.
