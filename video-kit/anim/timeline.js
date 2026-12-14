// Deterministic GSAP timeline; window.seekTo(t) renders a frame. C = cue times, CAPS = caption windows.
const tl = gsap.timeline({ paused: true });
const ft = (sel, from, to, at) => tl.fromTo(sel, from, Object.assign({ immediateRender: false }, to), at);
const WIPE0 = 'inset(-30% 100% -30% -4%)', WIPE1 = 'inset(-30% -4% -30% -4%)';

// entrances (same vocabulary as the Face RESULT edits)
const slap = (s, t) => { gsap.set(s, { autoAlpha: 0 }); ft(s, { autoAlpha: 0, scale: 1.28, rotation: -4 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.16, ease: 'power4.in' }, t); };
const drop = (s, t) => { gsap.set(s, { autoAlpha: 0 }); ft(s, { autoAlpha: 0, y: -420, rotation: -14 }, { autoAlpha: 1, y: 0, rotation: 0, duration: 0.5, ease: 'back.out(1.4)' }, t); };
const toss = (s, t, dir = 1) => { gsap.set(s, { autoAlpha: 0 }); ft(s, { autoAlpha: 0, x: -340 * dir, y: -260, rotation: 38 * dir, scale: 0.7 }, { autoAlpha: 1, x: 0, y: 0, rotation: 0, scale: 1, duration: 0.46, ease: 'power3.out' }, t); };
const out = (s, t) => ft(s, { autoAlpha: 1 }, { autoAlpha: 0, y: '+=0', duration: 0.22 }, t);
const write = (s, t, d = 0.45) => { gsap.set(s, { clipPath: WIPE0 }); ft(s, { clipPath: WIPE0 }, { clipPath: WIPE1, duration: d, ease: 'power1.out' }, t); };
const draw = (s, t, d = 0.35, to = 0) => { gsap.set(s, { strokeDashoffset: 1 }); ft(s, { strokeDashoffset: 1 }, { strokeDashoffset: to, duration: d, ease: 'power1.inOut' }, t); };
const stamp = (s, t, rot = -10) => { gsap.set(s, { autoAlpha: 0 }); ft(s, { autoAlpha: 0, scale: 2.3, rotation: rot - 8 }, { autoAlpha: 0.92, scale: 1, rotation: rot, duration: 0.18, ease: 'power4.in' }, t); };
const pop = (s, t) => { gsap.set(s, { autoAlpha: 0 }); ft(s, { autoAlpha: 0, scale: 1.7, rotation: 8 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.2, ease: 'back.out(2)' }, t); };
const grow = (s, t, to, d = 0.6) => ft(s, { scaleX: 0 }, { scaleX: to, duration: d, ease: 'power2.out' }, t);
const nudge = (s, t) => ft(s, { scale: 1 }, { scale: 1.04, duration: 0.12, yoyo: true, repeat: 1, ease: 'power2.out' }, t); // tiny 'thud' on the prop when something lands

// B1 progress
slap('#b1', C.b1_in); write('#b1a', C.b1_in + 0.15, 0.35); grow('#b1ba', C.b1_in + 0.4, 0.92, 0.9);
write('#b1b', C.b1_you - 0.1, 0.3); grow('#b1bb', C.b1_you + 0.15, 0.18, 0.5);
stamp('#b1s', C.b1_stamp, -8); nudge('#b1 .pw', C.b1_stamp + 0.18); out('#b1', C.b1_out);
// B2 phone feed: posts slide up into the feed as he names them
toss('#b2', C.b2_in, 1);
['p1', 'p2', 'p3'].forEach(p => { gsap.set('#' + p, { autoAlpha: 0 }); ft('#' + p, { autoAlpha: 0, y: 40, scale: 0.92 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.3, ease: 'back.out(1.6)' }, C[p]); });
ft('#feed', { y: 0 }, { y: -14, duration: 0.3, ease: 'power2.out' }, C.p3); out('#b2', C.b2_out);
// B3 sticky question
drop('#b3', C.b3_in); write('#b3a', C.b3_in + 0.25, 0.4); write('#b3b', C.b3_l2, 0.45); draw('#b3u', C.b3_l2 + 0.45, 0.35); out('#b3', C.b3_out);
// B4 full-screen flip
gsap.set('#b4', { autoAlpha: 0, y: 1920 }); gsap.set('#b4n', { autoAlpha: 0, scale: 1.8, y: -10 });
ft('#b4', { autoAlpha: 0, y: 1920 }, { autoAlpha: 1, y: 0, duration: 0.26, ease: 'power3.out' }, C.b4_in);
ft('#b4 > .sp', { scale: 1 }, { scale: 1.05, duration: C.b4_out - C.b4_in, ease: 'none' }, C.b4_in);
ft('#b4n', { autoAlpha: 0, scale: 1.8 }, { autoAlpha: 1, scale: 1, duration: 0.2, ease: 'back.out(2)' }, C.b4_not); draw('#b4c', C.b4_not - 0.1, 0.25);
ft('#b4', { y: 0 }, { y: -1920, duration: 0.24, ease: 'power3.in' }, C.b4_out); tl.set('#b4', { autoAlpha: 0 }, C.b4_out + 0.25);
// B5 notebook
slap('#b5', C.b5_in); [1, 2, 3].forEach(i => { write('#l' + i, C['l' + i], 0.35); draw('#t' + i, C['l' + i] + 0.35, 0.25); }); out('#b5', C.b5_out);
// B6 gap
toss('#b6', C.b6_in, -1); draw('#b6a', C.b6_gap, 0.45); write('#b6w', C.b6_w, 0.6); nudge('#b6 .pw', C.b6_w + 0.6); out('#b6', C.b6_out);
// B7 ticket
toss('#b7', C.b7_in, 1); stamp('#b7s', C.b7_stamp, -12); nudge('#b7 .pw', C.b7_stamp + 0.18); out('#b7', C.b7_out);
// B8 you don't need
slap('#b8', C.b8_in); [1, 2, 3].forEach(i => { write('#x' + i + 'w', C['x' + i] - 0.05, 0.35); pop('#x' + i + 'm', C['x' + i] + 0.4); }); out('#b8', C.b8_out);
// B9 basics
slap('#b9', C.b9_in); [1, 2, 3, 4].forEach(i => { write('#k' + i + 'w', C['k' + i], 0.35); draw('#k' + i + 't', C['k' + i] + 0.35, 0.22); }); out('#b9', C.b9_out);
// B10 blocks
gsap.set('#b10', { autoAlpha: 0 }); ft('#b10', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.01 }, C.b10_in);
['blk1', 'blk2', 'blk3'].forEach(b => { gsap.set('#' + b, { autoAlpha: 0 }); ft('#' + b, { autoAlpha: 0, y: -420 }, { autoAlpha: 1, y: 0, duration: 0.42, ease: 'bounce.out' }, C[b]); });
stamp('#b10s', C.b10_stamp, -8); write('#b10f', C.b10_fall - 0.1, 0.45); out('#b10', C.b10_out);
// B11 sticky: already winning
drop('#b11', C.b11_in); write('#b11a', C.b11_l, 0.45); write('#b11b', C.b11_l + 0.9, 0.45); write('#b11c', C.b11_win, 0.4);
ft('#b11s', { autoAlpha: 0, scale: 0.2, rotation: -90 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 0.35, ease: 'back.out(2.2)' }, C.b11_win + 0.35);
out('#b11', C.b11_out);
// B12 the guide
toss('#b12', C.b12_in, -1); stamp('#b12s', C.b12_dm - 0.1, -10); write('#b12u', C.b12_used, 0.45); out('#b12', C.b12_out);
// end card
gsap.set('#endc', { autoAlpha: 0 }); gsap.set('#endt', { autoAlpha: 0, y: 14 });
ft('#endc', { autoAlpha: 0 }, { autoAlpha: 1, duration: 0.2 }, C.end); draw('#endu', C.end + 0.25, 0.4);
ft('#endt', { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: 0.25, ease: 'power2.out' }, C.end + 0.5);
// captions: each pill pops in, swaps out at the next
CAPS.forEach((c, i) => {
  const s = '#c' + i; gsap.set(s, { autoAlpha: 0, y: 12, scale: 0.96 });
  ft(s, { autoAlpha: 0, y: 12, scale: 0.96 }, { autoAlpha: 1, y: 0, scale: 1, duration: 0.12, ease: 'power2.out' }, c.a);
  ft(s, { autoAlpha: 1 }, { autoAlpha: 0, duration: 0.01 }, Math.min(c.b, C.end) - 0.01);
});
window.seekTo = t => { tl.seek(t, false); };
window.__ready = document.fonts.ready.then(() => true);
