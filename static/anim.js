"use strict";
/* Line drawings of the appliances. The page stands them on one floor line; the chosen one is painted,
   and it "works" (drum turns, door opens ...) while the answer is being prepared. Styling is in style.css. */
const DRAWINGS = {
  washer: { w: 100, svg: `<svg viewBox="0 0 100 120" aria-hidden="true">
    <path class="ln" d="M12 114v5M88 114v5"/><rect class="body" x="1.5" y="1.5" width="97" height="113" rx="5"/>
    <path class="ln" d="M1.5 25h97"/><rect class="ln none" x="9" y="8" width="28" height="10" rx="2"/>
    <circle class="ln none" cx="82" cy="13" r="6"/><path class="ln" d="M82 13V7M52 13h16"/>
    <circle class="pale" cx="50" cy="69" r="34"/><circle class="glass" cx="50" cy="69" r="25"/>
    <g class="drum"><path fill="#fff" d="M34 72q6-9 15-5l3 10q-9 8-17 2z"/><path fill="#c43d2b" d="M52 60q10-6 16 4l-5 11-11-4z"/>
      <path fill="#7fb4d6" d="M44 80q10-6 19-2-5 10-14 9z"/></g></svg>` },
  fridge: { w: 90, svg: `<svg viewBox="0 0 90 200" aria-hidden="true">
    <path class="ln" d="M12 194v5M78 194v5"/><rect class="inside" x="1.5" y="1.5" width="87" height="193" rx="7"/>
    <path class="ln" d="M4 92h82M4 126h82M4 160h82"/>
    <circle fill="#c43d2b" cx="22" cy="84" r="7"/><circle fill="#c43d2b" cx="37" cy="84" r="7"/><path fill="#fff" class="ln" d="M58 91V74l5-6h6l5 6v17z"/>
    <path fill="#4c8a4a" d="M14 125q2-18 16-16 14-3 16 16z"/><rect fill="#7fb4d6" x="56" y="140" width="22" height="19" rx="2"/>
    <g class="door left"><path class="body" d="M1.5 62V8.500q0-7 7-7h73q7 0 7 7V62z"/><path class="ln thick" d="M78 28v22"/></g>
    <g class="door left"><path class="body" d="M1.500 62h87v125.500q0 7-7 7h-73q-7 0-7-7z"/><path class="ln thick" d="M78 76v40"/></g></svg>` },
  oven: { w: 100, svg: `<svg viewBox="0 0 100 124" aria-hidden="true">
    <path class="ln thick" d="M14 4h26M60 4h26"/><path class="ln" d="M12 118v5M88 118v5"/>
    <rect class="body" x="1.500" y="8" width="97" height="110" rx="4"/><path class="ln" d="M1.500 32h97M1.500 100h97"/>
    <circle class="ln none" cx="17" cy="20" r="5.500"/><circle class="ln none" cx="39" cy="20" r="5.500"/><circle class="ln none" cx="61" cy="20" r="5.500"/><circle class="ln none" cx="83" cy="20" r="5.500"/>
    <path class="ln" d="M17 20v-5M39 20l4-3M61 20v-5M83 20v-5"/><path class="ln thick" d="M20 41h60"/>
    <rect class="glass" x="13" y="50" width="74" height="42" rx="3"/><rect class="glow" x="13" y="50" width="74" height="42" rx="3"/>
    <path fill="none" stroke="#fff" stroke-width="1.500" d="M17 80h66"/><path fill="#e0a458" d="M30 79q2-16 20-16t20 16z"/></svg>` },
  wardrobe: { w: 128, svg: `<svg viewBox="0 0 128 200" aria-hidden="true">
    <path class="ln" d="M12 192v7M116 192v7"/><rect class="inside" x="1.500" y="1.500" width="125" height="191" rx="3"/>
    <path class="ln" d="M4 26h120"/>
    <path fill="#c43d2b" d="M14 46l14-10 14 10-4 8v50H18V54z"/><path fill="#1d4f8f" d="M48 46l14-10 14 10-3 8 5 74H46l5-74z"/><path fill="#4c8a4a" d="M84 46l14-10 14 10-4 8v56H88V54z"/>
    <path class="ln" d="M28 36V26M62 36V26M98 36V26"/>
    <g class="door left"><rect class="body" x="1.500" y="1.500" width="62.500" height="158" rx="3"/><path class="ln thick" d="M56 74v18"/><rect class="ln none" x="11" y="12" width="36" height="136"/></g>
    <g class="door right"><rect class="body" x="64" y="1.500" width="62.500" height="158" rx="3"/><path class="ln thick" d="M72 74v18"/><rect class="ln none" x="81" y="12" width="36" height="136"/></g>
    <rect class="body" x="1.500" y="159.500" width="125" height="33" rx="2"/><path class="ln thick" d="M54 176h20"/></svg>` },
  plants: { w: 78, svg: `<svg viewBox="0 0 78 130" aria-hidden="true">
    <g class="leaves"><path class="stem" d="M39 90V34M39 74Q28 66 20 62M39 66q12-8 20-10M39 50Q30 42 24 36"/>
      <path class="leaf" d="M39 36Q28 18 39 3q11 15 0 33zM24 38Q6 36 4 20q17 0 20 18zM20 64Q4 66 1 52q14-4 19 12zM58 58q2-17 18-18 0 17-18 18zM40 48q4-17 20-18-2 17-20 18z"/></g>
    <path class="body" d="M14 90h50l-5 38H19z"/><path class="body" d="M10 82h58v11H10z"/></svg>` },
};
