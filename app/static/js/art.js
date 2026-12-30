// One drawing for each question, square and wide. In the outline, .shade is left out and .line has no fill.
export const ART = {
  health: {
    square: `
      <path d="M0 0h300v300H0z" fill="#ff6f5e"/>
      <g transform="translate(0 0) scale(1)">
        <path d="M-220 6C-130 18-74 40-38 78-4 90 26 108 42 144c10 12 20 4 30-6 26-30 70-32 92-4 9 11 13 22 15 34 6-24 4-46-1-68h62c24 34 36 78 31 116-5 34-36 52-78 54-62 4-110 6-157-8-26 8-38 30-42 84h-214z" fill="#ffd23f"/>
        <path class="shade" d="M36 262c46 14 94 12 157 8 42-2 73-20 78-54 2-18 0-36-5-54-6 46-32 70-80 72-58 2-110 6-150-8-34 2-58 30-66 120H-6c4-54 16-76 42-84z" fill="#f0a52b"/>
        <path d="M-220 6C-150 14-112 28-84 48-70 120-66 200-68 346h-152z" fill="#12324a"/>
        <path d="M168 50q0-22 22-22h42q22 0 22 22v30q0 24-24 24h-38q-24 0-24-24z" fill="#ffd23f"/>
        <path class="line" d="M190 30v24M211 29v25M232 30v24" stroke="#12324a" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M159 67q0-12 12-12h40q12 0 12 12t-12 12h-40q-12 0-12-12z" fill="#ffd23f"/>
        <path class="line" d="M168 80h43q13-1 13-13t-13-13h-36M178 170q0 18-12 28M42 144q10 14 8 32" stroke="#12324a" stroke-width="4.5" stroke-linecap="round"/>
        <g transform="translate(112 192) scale(0.47)">
          <path d="M0 62C-70 14-92-14-92-46c0-28 21-48 47-48 19 0 35 10 45 28 10-18 26-28 45-28 26 0 47 20 47 48 0 32-22 60-92 108z" fill="#ff6f5e"/>
        </g>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#ff6f5e"/>
      <g transform="translate(114.5 0) scale(0.75)">
        <path d="M-220 6C-130 18-74 40-38 78-4 90 26 108 42 144c10 12 20 4 30-6 26-30 70-32 92-4 9 11 13 22 15 34 6-24 4-46-1-68h62c24 34 36 78 31 116-5 34-36 52-78 54-62 4-110 6-157-8-26 8-38 30-42 84h-214z" fill="#ffd23f"/>
        <path class="shade" d="M36 262c46 14 94 12 157 8 42-2 73-20 78-54 2-18 0-36-5-54-6 46-32 70-80 72-58 2-110 6-150-8-34 2-58 30-66 120H-6c4-54 16-76 42-84z" fill="#f0a52b"/>
        <path d="M-220 6C-150 14-112 28-84 48-70 120-66 200-68 346h-152z" fill="#12324a"/>
        <path d="M168 50q0-22 22-22h42q22 0 22 22v30q0 24-24 24h-38q-24 0-24-24z" fill="#ffd23f"/>
        <path class="line" d="M190 30v24M211 29v25M232 30v24" stroke="#12324a" stroke-width="4.5" stroke-linecap="round"/>
        <path d="M159 67q0-12 12-12h40q12 0 12 12t-12 12h-40q-12 0-12-12z" fill="#ffd23f"/>
        <path class="line" d="M168 80h43q13-1 13-13t-13-13h-36M178 170q0 18-12 28M42 144q10 14 8 32" stroke="#12324a" stroke-width="4.5" stroke-linecap="round"/>
        <g transform="translate(112 192) scale(0.47)">
          <path d="M0 62C-70 14-92-14-92-46c0-28 21-48 47-48 19 0 35 10 45 28 10-18 26-28 45-28 26 0 47 20 47 48 0 32-22 60-92 108z" fill="#ff6f5e"/>
        </g>
      </g>`,
  },
  hobbies: {
    square: `
      <path d="M0 0h300v300H0z" fill="#ffa92e"/>
      <path d="M56-10C24 46 58 72 42 116 22 160-24 190-24 310h348c0-120-46-150-66-194-16-44 18-70-14-126z" fill="#d9722b"/>
      <path class="shade" d="M244-10c32 56-2 82 14 126 20 44 66 74 66 194h-46c0-110-40-142-60-188-16-42 8-80 2-132z" fill="#bf5d1f"/>
      <circle cx="150" cy="140" r="76" fill="#ffd9a0"/>
      <circle cx="150" cy="140" r="64" fill="#d9722b"/>
      <circle cx="150" cy="140" r="56" fill="#12324a"/>
      <rect x="118" y="-10" width="64" height="104" fill="#4a2a1c"/>
      <path class="line" d="M118 14h64M118 40h64M118 68h64" stroke="#ffd9a0" stroke-width="4"/>
      <rect x="86" y="246" width="128" height="22" fill="#4a2a1c"/>
      <path class="line" d="M125-10v266M135-10v266M145-10v266M155-10v266M165-10v266M175-10v266" stroke="#fff3df" stroke-width="2.2"/>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#ffa92e"/>
      <path d="M410-34C350-40 336 6 290 0 236-8 178-30 150 24c-16 34-16 142 0 176 28 54 86 32 140 24 46-6 60 40 120 34z" fill="#d9722b"/>
      <path class="shade" d="M150 200c28 54 86 32 140 24 46-6 60 40 120 34v-44c-56 4-76-26-120-22-52 4-100 34-140 8z" fill="#bf5d1f"/>
      <circle cx="236" cy="112" r="66" fill="#ffd9a0"/>
      <circle cx="236" cy="112" r="56" fill="#d9722b"/>
      <circle cx="236" cy="112" r="49" fill="#12324a"/>
      <rect x="-10" y="84" width="206" height="56" fill="#4a2a1c"/>
      <path class="line" d="M22 84v56M66 84v56M106 84v56M142 84v56M174 84v56" stroke="#ffd9a0" stroke-width="4"/>
      <rect x="346" y="58" width="20" height="108" fill="#4a2a1c"/>
      <path class="line" d="M-10 90h366M-10 98.8h366M-10 107.6h366M-10 116.4h366M-10 125.2h366M-10 134h366" stroke="#fff3df" stroke-width="2.2"/>`,
  },
  learning: {
    square: `
      <path d="M0 0h300v300H0z" fill="#3f7df0"/>
      <rect class="shade" x="0" y="18" width="300" height="22" fill="#2f63c9"/>
      <rect x="0" y="0" width="300" height="18" fill="#12324a"/>
      <path d="M-10 87q0-5 5-5h34q5 0 5 5V268H-10z" fill="#ffa92e"/>
      <rect class="shade" opacity=".18" x="27" y="85" width="7" height="183" fill="#12324a"/>
      <rect x="-10" y="97" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="107" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="238" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="248" width="44" height="5" fill="#12324a"/>
      <path class="line" d="M12 126V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M34 105q0-5 5-5h24q5 0 5 5V268H34z" fill="#fff"/>
      <rect class="shade" opacity=".18" x="61" y="103" width="7" height="165" fill="#12324a"/>
      <rect x="34" y="115" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="125" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="238" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="248" width="34" height="5" fill="#12324a"/>
      <path class="line" d="M51 144V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M68 79q0-5 5-5h40q5 0 5 5V268H68z" fill="#ff6f5e"/>
      <rect class="shade" opacity=".18" x="111" y="77" width="7" height="191" fill="#12324a"/>
      <rect x="68" y="89" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="99" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="238" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="248" width="50" height="5" fill="#12324a"/>
      <path class="line" d="M93 118V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M118 97q0-5 5-5h18q5 0 5 5V268H118z" fill="#ffd23f"/>
      <rect class="shade" opacity=".18" x="139" y="95" width="7" height="173" fill="#12324a"/>
      <rect x="118" y="107" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="117" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="238" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="248" width="28" height="5" fill="#12324a"/>
      <path class="line" d="M132 136V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M146 83q0-5 5-5h34q5 0 5 5V268H146z" fill="#12324a"/>
      <rect class="shade" opacity=".18" x="183" y="81" width="7" height="187" fill="#12324a"/>
      <rect x="146" y="93" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="103" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="238" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="248" width="44" height="5" fill="#ffd23f"/>
      <path class="line" d="M168 122V224" stroke="#ffd23f" stroke-width="5" stroke-linecap="round"/>
      <path d="M190 109q0-5 5-5h20q5 0 5 5V268H190z" fill="#86e0cf"/>
      <rect class="shade" opacity=".18" x="213" y="107" width="7" height="161" fill="#12324a"/>
      <rect x="190" y="119" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="129" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="238" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="248" width="30" height="5" fill="#12324a"/>
      <path class="line" d="M205 148V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M220 77q0-5 5-5h42q5 0 5 5V268H220z" fill="#fff"/>
      <rect class="shade" opacity=".18" x="265" y="75" width="7" height="193" fill="#12324a"/>
      <rect x="220" y="87" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="97" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="238" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="248" width="52" height="5" fill="#12324a"/>
      <path class="line" d="M246 116V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M272 101q0-5 5-5h24q5 0 5 5V268H272z" fill="#ff6f5e"/>
      <rect class="shade" opacity=".18" x="299" y="99" width="7" height="169" fill="#12324a"/>
      <rect x="272" y="111" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="121" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="238" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="248" width="34" height="5" fill="#12324a"/>
      <path class="line" d="M289 140V224" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <rect x="0" y="268" width="300" height="32" fill="#12324a"/>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#3f7df0"/>
      <rect class="shade" x="0" y="18" width="400" height="22" fill="#2f63c9"/>
      <rect x="0" y="0" width="400" height="18" fill="#12324a"/>
      <path d="M-10 69q0-5 5-5h34q5 0 5 5V193H-10z" fill="#ffa92e"/>
      <rect class="shade" opacity=".18" x="27" y="67" width="7" height="126" fill="#12324a"/>
      <rect x="-10" y="79" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="89" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="163" width="44" height="5" fill="#12324a"/>
      <rect x="-10" y="173" width="44" height="5" fill="#12324a"/>
      <path class="line" d="M12 108V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M34 87q0-5 5-5h24q5 0 5 5V193H34z" fill="#fff"/>
      <rect class="shade" opacity=".18" x="61" y="85" width="7" height="108" fill="#12324a"/>
      <rect x="34" y="97" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="107" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="163" width="34" height="5" fill="#12324a"/>
      <rect x="34" y="173" width="34" height="5" fill="#12324a"/>
      <path class="line" d="M51 126V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M68 61q0-5 5-5h40q5 0 5 5V193H68z" fill="#ff6f5e"/>
      <rect class="shade" opacity=".18" x="111" y="59" width="7" height="134" fill="#12324a"/>
      <rect x="68" y="71" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="81" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="163" width="50" height="5" fill="#12324a"/>
      <rect x="68" y="173" width="50" height="5" fill="#12324a"/>
      <path class="line" d="M93 100V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M118 79q0-5 5-5h18q5 0 5 5V193H118z" fill="#ffd23f"/>
      <rect class="shade" opacity=".18" x="139" y="77" width="7" height="116" fill="#12324a"/>
      <rect x="118" y="89" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="99" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="163" width="28" height="5" fill="#12324a"/>
      <rect x="118" y="173" width="28" height="5" fill="#12324a"/>
      <path class="line" d="M132 118V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M146 65q0-5 5-5h34q5 0 5 5V193H146z" fill="#12324a"/>
      <rect class="shade" opacity=".18" x="183" y="63" width="7" height="130" fill="#12324a"/>
      <rect x="146" y="75" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="85" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="163" width="44" height="5" fill="#ffd23f"/>
      <rect x="146" y="173" width="44" height="5" fill="#ffd23f"/>
      <path class="line" d="M168 104V149" stroke="#ffd23f" stroke-width="5" stroke-linecap="round"/>
      <path d="M190 91q0-5 5-5h20q5 0 5 5V193H190z" fill="#86e0cf"/>
      <rect class="shade" opacity=".18" x="213" y="89" width="7" height="104" fill="#12324a"/>
      <rect x="190" y="101" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="111" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="163" width="30" height="5" fill="#12324a"/>
      <rect x="190" y="173" width="30" height="5" fill="#12324a"/>
      <path class="line" d="M205 130V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M220 59q0-5 5-5h42q5 0 5 5V193H220z" fill="#fff"/>
      <rect class="shade" opacity=".18" x="265" y="57" width="7" height="136" fill="#12324a"/>
      <rect x="220" y="69" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="79" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="163" width="52" height="5" fill="#12324a"/>
      <rect x="220" y="173" width="52" height="5" fill="#12324a"/>
      <path class="line" d="M246 98V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M272 83q0-5 5-5h24q5 0 5 5V193H272z" fill="#ff6f5e"/>
      <rect class="shade" opacity=".18" x="299" y="81" width="7" height="112" fill="#12324a"/>
      <rect x="272" y="93" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="103" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="163" width="34" height="5" fill="#12324a"/>
      <rect x="272" y="173" width="34" height="5" fill="#12324a"/>
      <path class="line" d="M289 122V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M306 71q0-5 5-5h18q5 0 5 5V193H306z" fill="#ffd23f"/>
      <rect class="shade" opacity=".18" x="327" y="69" width="7" height="124" fill="#12324a"/>
      <rect x="306" y="81" width="28" height="5" fill="#12324a"/>
      <rect x="306" y="91" width="28" height="5" fill="#12324a"/>
      <rect x="306" y="163" width="28" height="5" fill="#12324a"/>
      <rect x="306" y="173" width="28" height="5" fill="#12324a"/>
      <path class="line" d="M320 110V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M334 63q0-5 5-5h36q5 0 5 5V193H334z" fill="#86e0cf"/>
      <rect class="shade" opacity=".18" x="373" y="61" width="7" height="132" fill="#12324a"/>
      <rect x="334" y="73" width="46" height="5" fill="#12324a"/>
      <rect x="334" y="83" width="46" height="5" fill="#12324a"/>
      <rect x="334" y="163" width="46" height="5" fill="#12324a"/>
      <rect x="334" y="173" width="46" height="5" fill="#12324a"/>
      <path class="line" d="M357 102V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <path d="M380 85q0-5 5-5h30q5 0 5 5V193H380z" fill="#ffa92e"/>
      <rect class="shade" opacity=".18" x="413" y="83" width="7" height="110" fill="#12324a"/>
      <rect x="380" y="95" width="40" height="5" fill="#12324a"/>
      <rect x="380" y="105" width="40" height="5" fill="#12324a"/>
      <rect x="380" y="163" width="40" height="5" fill="#12324a"/>
      <rect x="380" y="173" width="40" height="5" fill="#12324a"/>
      <path class="line" d="M400 124V149" stroke="#12324a" stroke-width="5" stroke-linecap="round"/>
      <rect x="0" y="193" width="400" height="32" fill="#12324a"/>`,
  },
  culture: {
    square: `
      <path d="M0 0h300v300H0z" fill="#3a1f86"/>
      <rect x="0" y="234" width="300" height="66" fill="#12324a"/>
      <path d="M124 0h52l72 250h-196z" fill="#ffe89a"/>
      <ellipse cx="150" cy="250" rx="98" ry="21" fill="#fff6d2"/>
      <path d="M0 0h24v234q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M276 0h24v234q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M24 0h24v234q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M252 0h24v234q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M48 0h24v234q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M228 0h24v234q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M72 0h24v234q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M204 0h24v234q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M0 0h50v32a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M50 0h50v32a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <path d="M100 0h50v32a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M150 0h50v32a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <path d="M200 0h50v32a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M250 0h50v32a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <g transform="translate(150 246) scale(1.12)">
        <rect x="-3" y="-116" width="6" height="116" fill="#12324a"/>
        <rect x="-24" y="-4" width="48" height="8" rx="3" fill="#12324a"/>
        <rect x="-18" y="-172" width="36" height="60" rx="18" fill="#12324a"/>
        <path class="line" d="M-16-150h32M-16-139h32" stroke="#9fb4c4" stroke-width="3"/>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#3a1f86"/>
      <rect x="0" y="175.5" width="400" height="49.5" fill="#12324a"/>
      <path d="M180.5 0h39l54 187.5h-147z" fill="#ffe89a"/>
      <ellipse cx="200" cy="187.5" rx="73.5" ry="15.75" fill="#fff6d2"/>
      <path d="M0 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M376 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M24 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M352 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M48 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M328 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M72 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M304 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M96 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M280 0h24v175.5q-12 12-24 0z" fill="#9a6cf0"/>
      <path d="M120 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M256 0h24v175.5q-12 12-24 0z" fill="#7a4bd8"/>
      <path d="M0 0h50v25a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M50 0h50v25a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <path d="M100 0h50v25a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M150 0h50v25a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <path d="M200 0h50v25a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M250 0h50v25a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <path d="M300 0h50v25a25 20 0 0 1-50 0z" fill="#e4543f"/>
      <path d="M350 0h50v25a25 20 0 0 1-50 0z" fill="#ff6f5e"/>
      <g transform="translate(200 184.5) scale(0.84)">
        <rect x="-3" y="-116" width="6" height="116" fill="#12324a"/>
        <rect x="-24" y="-4" width="48" height="8" rx="3" fill="#12324a"/>
        <rect x="-18" y="-172" width="36" height="60" rx="18" fill="#12324a"/>
        <path class="line" d="M-16-150h32M-16-139h32" stroke="#9fb4c4" stroke-width="3"/>
      </g>`,
  },
  travel: {
    square: `
      <path d="M0 0h300v300H0z" fill="#22a7dc"/>
      <g transform="translate(-198 0) scale(1)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
      </g>
      <g transform="translate(302 0) scale(1)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
      </g>
      <g transform="translate(52 0) scale(1)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
        <clipPath id="window-square">
          <rect x="18" y="34" width="160" height="232" rx="72"/>
        </clipPath>
        <g clip-path="url(#window-square)">
          <circle cx="118" cy="104" r="32" fill="#ffd23f"/>
          <path d="M0 196l52-46 38 30 44-54 70 70v90H0z" fill="#5b7fd1"/>
          <path d="M0 218l70-26 60 20 70-24v90H0z" fill="#12324a"/>
          <path d="M0 262L148 176l16 4L64 300H0z" fill="#fff"/>
          <path d="M148 176l16 4-13 16-19-10z" fill="#ff6f5e"/>
        </g>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#22a7dc"/>
      <g transform="translate(-61 0) scale(0.75)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
      </g>
      <g transform="translate(314 0) scale(0.75)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
      </g>
      <g transform="translate(126.5 0) scale(0.75)">
        <rect x="0" y="16" width="196" height="268" rx="88" fill="#fff"/>
        <rect x="18" y="34" width="160" height="232" rx="72" fill="#9be1f8"/>
        <clipPath id="window-wide">
          <rect x="18" y="34" width="160" height="232" rx="72"/>
        </clipPath>
        <g clip-path="url(#window-wide)">
          <circle cx="118" cy="104" r="32" fill="#ffd23f"/>
          <path d="M0 196l52-46 38 30 44-54 70 70v90H0z" fill="#5b7fd1"/>
          <path d="M0 218l70-26 60 20 70-24v90H0z" fill="#12324a"/>
          <path d="M0 262L148 176l16 4L64 300H0z" fill="#fff"/>
          <path d="M148 176l16 4-13 16-19-10z" fill="#ff6f5e"/>
        </g>
      </g>`,
  },
  home: {
    square: `
      <path d="M0 0h300v300H0z" fill="#1f5673"/>
      <circle cx="261" cy="51" r="24" fill="#fff3df"/>
      <rect x="0" y="264" width="300" height="36" fill="#143f56"/>
      <g transform="translate(-11.16 -7.32) scale(1.02)">
        <rect x="34" y="176" width="170" height="90" rx="2" fill="#fff"/>
        <rect x="92" y="92" width="190" height="88" rx="2" fill="#ff8f6e"/>
        <rect x="84" y="84" width="206" height="12" rx="2" fill="#fff"/>
        <rect x="108" y="110" width="104" height="54" rx="2" fill="#ffd23f"/>
        <path class="line" d="M160 110v54" stroke="#ff8f6e" stroke-width="5"/>
        <rect x="228" y="110" width="38" height="54" rx="2" fill="#ffd23f"/>
        <rect x="50" y="194" width="84" height="72" rx="2" fill="#ffd23f"/>
        <path class="line" d="M92 194v72" stroke="#fff" stroke-width="5"/>
        <rect x="154" y="204" width="34" height="62" rx="2" fill="#12324a"/>
        <rect x="262" y="176" width="10" height="90" fill="#fff"/>
        <circle cx="236" cy="228" r="22" fill="#2aa187"/>
        <path class="line" d="M236 266v-34" stroke="#143f56" stroke-width="5"/>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#1f5673"/>
      <circle cx="352" cy="38.25" r="18" fill="#fff3df"/>
      <path d="M20 198c0-50 8-84 22-104 14 20 22 54 22 104zM346 198c0-34 6-56 16-70 10 14 16 36 16 70z" fill="#2aa187"/>
      <rect x="0" y="198" width="400" height="27" fill="#143f56"/>
      <g transform="translate(48.32 -57.36) scale(0.96)">
        <rect x="34" y="176" width="170" height="90" rx="2" fill="#fff"/>
        <rect x="92" y="92" width="190" height="88" rx="2" fill="#ff8f6e"/>
        <rect x="84" y="84" width="206" height="12" rx="2" fill="#fff"/>
        <rect x="108" y="110" width="104" height="54" rx="2" fill="#ffd23f"/>
        <path class="line" d="M160 110v54" stroke="#ff8f6e" stroke-width="5"/>
        <rect x="228" y="110" width="38" height="54" rx="2" fill="#ffd23f"/>
        <rect x="50" y="194" width="84" height="72" rx="2" fill="#ffd23f"/>
        <path class="line" d="M92 194v72" stroke="#fff" stroke-width="5"/>
        <rect x="154" y="204" width="34" height="62" rx="2" fill="#12324a"/>
        <rect x="262" y="176" width="10" height="90" fill="#fff"/>
        <circle cx="236" cy="228" r="22" fill="#2aa187"/>
        <path class="line" d="M236 266v-34" stroke="#143f56" stroke-width="5"/>
      </g>`,
  },
  social: {
    square: `
      <path d="M0 0h300v300H0z" fill="#ffd23f"/>
      <g transform="translate(58 168) scale(0.98)">
        <g transform="rotate(18)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#86e0cd"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#58bfa9"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#ff6f5e"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#e2513f"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#ff6f5e"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(13)">
          <g transform="scale(1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#86e0cd"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#f0921a"/>
          <path d="M-36-70C-46-86-34-104-20-100-14-114 10-114 16-101 32-106 46-86 36-70 30-60 18-62 12-66 4-58-10-58-16-66-22-60-32-60-36-70z" fill="#fff"/>
          <g transform="scale(1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#86e0cd"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#58bfa9"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(242 168) scale(0.98)">
        <g transform="rotate(-18)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#ffa27f"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#ee7f58"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#3f7df0"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#2f63c8"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#3f7df0"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(-13)">
          <g transform="scale(-1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#ffa27f"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#ff5f6d"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(-1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#ffa27f"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#ee7f58"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(150 142) scale(0.98)">
        <g transform="rotate(0)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#c5adff"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#a084ec"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#12324a"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#0b2436"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#12324a"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(0)">
          <g transform="scale(1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#c5adff"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#2aa187"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#c5adff"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#a084ec"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(150 0) scale(1)">
        <g transform="translate(-44 34) rotate(-24)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(44 34) rotate(24)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(-20 18) rotate(-8)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(20 18) rotate(8)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#ffd23f"/>
      <g transform="translate(46.25 147) scale(0.73)">
        <g transform="rotate(30)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#8fc4ff"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#639fe8"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#fff"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#d3e0e8"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#fff"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(24)">
          <g transform="scale(1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#8fc4ff"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#3f7df0"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#8fc4ff"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#8fc4ff"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#8fc4ff"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#8fc4ff"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#639fe8"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(353.75 147) scale(0.73)">
        <g transform="rotate(-30)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#c98a6b"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#a96a4c"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#8a5be6"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#6f43c9"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#8a5be6"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(-24)">
          <g transform="scale(-1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#c98a6b"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#2aa187"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(-1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#c98a6b"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#c98a6b"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#c98a6b"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#c98a6b"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#a96a4c"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(122 118.5) scale(0.73)">
        <g transform="rotate(16)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#86e0cd"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#58bfa9"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#ff6f5e"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#e2513f"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#ff6f5e"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(12)">
          <g transform="scale(1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#86e0cd"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#f0921a"/>
          <path d="M-36-70C-46-86-34-104-20-100-14-114 10-114 16-101 32-106 46-86 36-70 30-60 18-62 12-66 4-58-10-58-16-66-22-60-32-60-36-70z" fill="#fff"/>
          <g transform="scale(1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#86e0cd"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#86e0cd"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#58bfa9"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(278 118.5) scale(0.73)">
        <g transform="rotate(-16)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#ffa27f"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#ee7f58"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#3f7df0"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#2f63c8"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#3f7df0"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(-12)">
          <g transform="scale(-1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#ffa27f"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#ff5f6d"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(-1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#ffa27f"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#ffa27f"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#ee7f58"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(200 106.5) scale(0.73)">
        <g transform="rotate(0)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#c5adff"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#a084ec"/>
          <path d="M-33 118L-40 340H40L33 118z" fill="#12324a"/>
          <path class="shade" d="M12 118L15 340H40L33 118z" fill="#0b2436"/>
          <rect x="-37" y="104" width="74" height="24" rx="9" fill="#12324a"/>
          <path class="line" d="M-28 130H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="rotate(0)">
          <g transform="scale(1 1)">
            <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#c5adff"/>
          </g>
          <path d="M-34-92H34L28 62Q27 70 19 70H-19Q-27 70-28 62z" fill="#fff"/>
          <path d="M-27-64H27L22 56Q22 63 16 63H-16Q-22 63-22 56z" fill="#8a5be6"/>
          <path class="shade" d="M10-64H27L22 56Q22 63 16 63H8z" fill="#12324a" opacity=".14"/>
          <g transform="scale(1 1)">
            <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#c5adff"/>
            <rect x="-42" y="20" width="68" height="22" rx="11" fill="#c5adff"/>
            <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#a084ec"/>
            <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
          </g>
        </g>
      </g>
      <g transform="translate(200 0) scale(0.75)">
        <g transform="translate(-44 34) rotate(-24)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(44 34) rotate(24)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(-20 18) rotate(-8)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
        <g transform="translate(20 18) rotate(8)">
          <path d="M0-13C7-3 8 1 8 4A8 8 0 0 1-8 4C-8 1-7-3 0-13z" fill="#fff"/>
        </g>
      </g>`,
  },
  personal: {
    square: `
      <path d="M0 0h300v300H0z" fill="#12a582"/>
      <path class="shade" d="M150 108L442.48 174.76L420.29 238.17zM150 108L384.55 295.05L337.05 342.55zM150 108L280.17 378.29L216.76 400.48zM150 108L150 408L83.24 400.48zM150 108L19.83 378.29L-37.05 342.55zM150 108L-84.55 295.05L-120.29 238.17zM150 108L-142.48 174.76L-150 108zM150 108L-142.48 41.24L-120.29 -22.17zM150 108L-84.55 -79.05L-37.05 -126.55zM150 108L19.83 -162.29L83.24 -184.48zM150 108L150 -192L216.76 -184.48zM150 108L280.17 -162.29L337.05 -126.55zM150 108L384.55 -79.05L420.29 -22.17zM150 108L442.48 41.24L450 108z" fill="#22b592"/>
      <g transform="translate(150 210) scale(1)">
        <g transform="rotate(0)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#ffa27f"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#ee7f58"/>
          <path d="M-33 76L-40 340H40L33 76z" fill="#fff"/>
          <path class="shade" d="M12 76L15 340H40L33 76z" fill="#d3e0e8"/>
          <rect x="-37" y="62" width="74" height="24" rx="9" fill="#fff"/>
          <path class="line" d="M-28 88H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="scale(1 1)">
          <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#ffa27f"/>
        </g>
        <path class="line" d="M-54-160C-104-166-100-92-46-92M54-160C104-166 100-92 46-92" stroke="#f0a52b" stroke-width="13"/>
        <path d="M-64-182H64C64-104 44-70 14-60L12 48H-12L-14-60C-44-70-64-104-64-182z" fill="#ffd23f"/>
        <path class="shade" d="M26-182H64C64-104 44-70 14-60L12 48H2V-60C22-88 28-130 26-182z" fill="#f0a52b"/>
        <rect x="-72" y="-194" width="144" height="20" rx="10" fill="#ffd23f"/>
        <path class="shade" d="M28-194H62a10 10 0 0 1 0 20H28z" fill="#f0a52b"/>
        <rect x="-34" y="42" width="68" height="18" rx="6" fill="#12324a"/>
        <path d="M-4-156L4.5-138 24-136 9.5-122.5 13.5-103-4-113-21.5-103-17.5-122.5-32-136-12.5-138z" fill="#fff"/>
        <g transform="scale(1 1)">
          <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="20" width="68" height="22" rx="11" fill="#ffa27f"/>
          <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#ee7f58"/>
          <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
      </g>
      <g transform="translate(30 48) scale(1)">
        <g transform="rotate(20)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ff6f5e"/>
        </g>
      </g>
      <g transform="translate(39 186) scale(1)">
        <g transform="rotate(-30)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#fff"/>
        </g>
      </g>
      <g transform="translate(270 60) scale(1)">
        <g transform="rotate(35)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#fff"/>
        </g>
      </g>
      <g transform="translate(264 198) scale(1)">
        <g transform="rotate(-20)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ff6f5e"/>
        </g>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#12a582"/>
      <path class="shade" d="M200 81L589.97 170.01L560.39 254.55zM200 81L512.73 330.4L449.4 393.73zM200 81L373.55 441.39L289.01 470.97zM200 81L200 481L110.99 470.97zM200 81L26.45 441.39L-49.4 393.73zM200 81L-112.73 330.4L-160.39 254.55zM200 81L-189.97 170.01L-200 81zM200 81L-189.97 -8.01L-160.39 -92.55zM200 81L-112.73 -168.4L-49.4 -231.73zM200 81L26.45 -279.39L110.99 -308.97zM200 81L200 -319L289.01 -308.97zM200 81L373.55 -279.39L449.4 -231.73zM200 81L512.73 -168.4L560.39 -92.55zM200 81L589.97 -8.01L600 81z" fill="#22b592"/>
      <g transform="translate(200 157.5) scale(0.75)">
        <g transform="rotate(0)">
          <path d="M-21 10L-27 330H27L21 10z" fill="#ffa27f"/>
          <path class="shade" d="M8 10L10 330H27L21 10z" fill="#ee7f58"/>
          <path d="M-33 76L-40 340H40L33 76z" fill="#fff"/>
          <path class="shade" d="M12 76L15 340H40L33 76z" fill="#d3e0e8"/>
          <rect x="-37" y="62" width="74" height="24" rx="9" fill="#fff"/>
          <path class="line" d="M-28 88H28" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
        <g transform="scale(1 1)">
          <rect x="-45" y="-42" width="52" height="86" rx="22" fill="#ffa27f"/>
        </g>
        <path class="line" d="M-54-160C-104-166-100-92-46-92M54-160C104-166 100-92 46-92" stroke="#f0a52b" stroke-width="13"/>
        <path d="M-64-182H64C64-104 44-70 14-60L12 48H-12L-14-60C-44-70-64-104-64-182z" fill="#ffd23f"/>
        <path class="shade" d="M26-182H64C64-104 44-70 14-60L12 48H2V-60C22-88 28-130 26-182z" fill="#f0a52b"/>
        <rect x="-72" y="-194" width="144" height="20" rx="10" fill="#ffd23f"/>
        <path class="shade" d="M28-194H62a10 10 0 0 1 0 20H28z" fill="#f0a52b"/>
        <rect x="-34" y="42" width="68" height="18" rx="6" fill="#12324a"/>
        <path d="M-4-156L4.5-138 24-136 9.5-122.5 13.5-103-4-113-21.5-103-17.5-122.5-32-136-12.5-138z" fill="#fff"/>
        <g transform="scale(1 1)">
          <rect x="-42" y="-43" width="74" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="-22" width="80" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="-1" width="78" height="22" rx="11" fill="#ffa27f"/>
          <rect x="-42" y="20" width="68" height="22" rx="11" fill="#ffa27f"/>
          <path class="shade" d="M-42 31a11 11 0 0 0 11 11H16a11 11 0 0 0 10-11 11 11 0 0 0-1-4H-42z" fill="#ee7f58"/>
          <path class="line" d="M-14-21.5H24M-14-.5H28M-14 20.5H22" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
        </g>
      </g>
      <g transform="translate(48 45) scale(0.75)">
        <g transform="rotate(20)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ff6f5e"/>
        </g>
      </g>
      <g transform="translate(80 139.5) scale(0.75)">
        <g transform="rotate(-30)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ffd23f"/>
        </g>
      </g>
      <g transform="translate(32 180) scale(0.75)">
        <g transform="rotate(50)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#fff"/>
        </g>
      </g>
      <g transform="translate(108 67.5) scale(0.75)">
        <g transform="rotate(-12)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#fff"/>
        </g>
      </g>
      <g transform="translate(352 49.5) scale(0.75)">
        <g transform="rotate(35)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ffd23f"/>
        </g>
      </g>
      <g transform="translate(312 135) scale(0.75)">
        <g transform="rotate(-20)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#fff"/>
        </g>
      </g>
      <g transform="translate(372 171) scale(0.75)">
        <g transform="rotate(12)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ff6f5e"/>
        </g>
      </g>
      <g transform="translate(292 54) scale(0.75)">
        <g transform="rotate(60)">
          <rect x="-13" y="-6" width="26" height="12" rx="4" fill="#ff6f5e"/>
        </g>
      </g>`,
  },
  "each-other": {
    square: `
      <path d="M0 0h300v300H0z" fill="#5f9f3a"/>
      <g transform="translate(150 150) scale(0.86) translate(-200 -200)">
        <g>
        <g transform="translate(200 200) rotate(-24)">
        <g transform="scale(1 1)">
        <g transform="translate(-65 0)">
        <g transform="translate(-52 0) rotate(90) scale(1 1)">
        <path d="M-36 -20C-38 40 -48 80 -50 700H50C48 80 38 40 36 -20z" fill="#86e0cd"/>
        <path class="shade" d="M22 -20C28 60 32 90 34 700H50C48 80 38 40 36 -20z" fill="#58bfa9"/>
        <path d="M-50 74L-62 700H62L50 74z" fill="#fff"/>
        <path class="shade" d="M24 74L30 700H62L50 74z" fill="#d3e0e8"/>
        <rect x="-55" y="62" width="110" height="28" rx="10" fill="#fff"/>
        <path d="M-44 92H44" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
        <rect x="-66" y="-58" width="104" height="118" rx="34" fill="#86e0cd"/>
        <rect x="-30" y="-60" width="88" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="-30" width="94" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="0" width="92" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="30" width="80" height="31" rx="15.5" fill="#86e0cd"/>
        <path class="shade" d="M-66 22v4a34 34 0 0 0 34 34H36a15 15 0 0 0 15-15 14 14 0 0 0-2-7H-38c-15 0-25-6-28-16z" fill="#58bfa9"/>
        <path d="M22-30H52M24 0H56M20 30H50" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <path class="shade" d="M-58 -30L-22 -58a19 19 0 0 1 28 24L-26 6z" fill="#58bfa9"/>
        <path d="M-66 -34L-26 -66a18 18 0 0 1 26 25L-34 -4z" fill="#86e0cd"/>
        </g>
        </g>
        </g>
        </g>
        <g>
        <g transform="translate(200 200) rotate(-24)">
        <g transform="scale(-1 1)">
        <g transform="translate(-65 0)">
        <g transform="translate(-52 0) rotate(90) scale(1 1)">
        <path d="M-36 -20C-38 40 -48 80 -50 700H50C48 80 38 40 36 -20z" fill="#ffa27f"/>
        <path class="shade" d="M22 -20C28 60 32 90 34 700H50C48 80 38 40 36 -20z" fill="#ee7f58"/>
        <path d="M-50 74L-62 700H62L50 74z" fill="#3f7df0"/>
        <path class="shade" d="M24 74L30 700H62L50 74z" fill="#2f63c8"/>
        <rect x="-55" y="62" width="110" height="28" rx="10" fill="#3f7df0"/>
        <path d="M-44 92H44" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
        <rect x="-66" y="-58" width="104" height="118" rx="34" fill="#ffa27f"/>
        <rect x="-30" y="-60" width="88" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="-30" width="94" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="0" width="92" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="30" width="80" height="31" rx="15.5" fill="#ffa27f"/>
        <path class="shade" d="M-66 22v4a34 34 0 0 0 34 34H36a15 15 0 0 0 15-15 14 14 0 0 0-2-7H-38c-15 0-25-6-28-16z" fill="#ee7f58"/>
        <path d="M22-30H52M24 0H56M20 30H50" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <path class="shade" d="M-58 -30L-22 -58a19 19 0 0 1 28 24L-26 6z" fill="#ee7f58"/>
        <path d="M-66 -34L-26 -66a18 18 0 0 1 26 25L-34 -4z" fill="#ffa27f"/>
        </g>
        </g>
        </g>
        </g>
        <g transform="translate(200 200) rotate(-24)">
        <path d="M0-84V-116M-34-80L-48-106M34-80L48-106M0 84V116M-34 80L-48 106M34 80L48 106" class="line" stroke="#12324a" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
      </g>`,
    wide: `
      <path d="M0 0h400v225H0z" fill="#5f9f3a"/>
      <g transform="translate(200 112.5) scale(0.8) translate(-200 -200)">
        <g>
        <g transform="translate(200 200) rotate(-24)">
        <g transform="scale(1 1)">
        <g transform="translate(-65 0)">
        <g transform="translate(-52 0) rotate(90) scale(1 1)">
        <path d="M-36 -20C-38 40 -48 80 -50 700H50C48 80 38 40 36 -20z" fill="#86e0cd"/>
        <path class="shade" d="M22 -20C28 60 32 90 34 700H50C48 80 38 40 36 -20z" fill="#58bfa9"/>
        <path d="M-50 74L-62 700H62L50 74z" fill="#fff"/>
        <path class="shade" d="M24 74L30 700H62L50 74z" fill="#d3e0e8"/>
        <rect x="-55" y="62" width="110" height="28" rx="10" fill="#fff"/>
        <path d="M-44 92H44" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
        <rect x="-66" y="-58" width="104" height="118" rx="34" fill="#86e0cd"/>
        <rect x="-30" y="-60" width="88" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="-30" width="94" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="0" width="92" height="31" rx="15.5" fill="#86e0cd"/>
        <rect x="-30" y="30" width="80" height="31" rx="15.5" fill="#86e0cd"/>
        <path class="shade" d="M-66 22v4a34 34 0 0 0 34 34H36a15 15 0 0 0 15-15 14 14 0 0 0-2-7H-38c-15 0-25-6-28-16z" fill="#58bfa9"/>
        <path d="M22-30H52M24 0H56M20 30H50" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <path class="shade" d="M-58 -30L-22 -58a19 19 0 0 1 28 24L-26 6z" fill="#58bfa9"/>
        <path d="M-66 -34L-26 -66a18 18 0 0 1 26 25L-34 -4z" fill="#86e0cd"/>
        </g>
        </g>
        </g>
        </g>
        <g>
        <g transform="translate(200 200) rotate(-24)">
        <g transform="scale(-1 1)">
        <g transform="translate(-65 0)">
        <g transform="translate(-52 0) rotate(90) scale(1 1)">
        <path d="M-36 -20C-38 40 -48 80 -50 700H50C48 80 38 40 36 -20z" fill="#ffa27f"/>
        <path class="shade" d="M22 -20C28 60 32 90 34 700H50C48 80 38 40 36 -20z" fill="#ee7f58"/>
        <path d="M-50 74L-62 700H62L50 74z" fill="#3f7df0"/>
        <path class="shade" d="M24 74L30 700H62L50 74z" fill="#2f63c8"/>
        <rect x="-55" y="62" width="110" height="28" rx="10" fill="#3f7df0"/>
        <path d="M-44 92H44" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
        <rect x="-66" y="-58" width="104" height="118" rx="34" fill="#ffa27f"/>
        <rect x="-30" y="-60" width="88" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="-30" width="94" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="0" width="92" height="31" rx="15.5" fill="#ffa27f"/>
        <rect x="-30" y="30" width="80" height="31" rx="15.5" fill="#ffa27f"/>
        <path class="shade" d="M-66 22v4a34 34 0 0 0 34 34H36a15 15 0 0 0 15-15 14 14 0 0 0-2-7H-38c-15 0-25-6-28-16z" fill="#ee7f58"/>
        <path d="M22-30H52M24 0H56M20 30H50" class="line" stroke="#12324a" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        <path class="shade" d="M-58 -30L-22 -58a19 19 0 0 1 28 24L-26 6z" fill="#ee7f58"/>
        <path d="M-66 -34L-26 -66a18 18 0 0 1 26 25L-34 -4z" fill="#ffa27f"/>
        </g>
        </g>
        </g>
        </g>
        <g transform="translate(200 200) rotate(-24)">
        <path d="M0-84V-116M-34-80L-48-106M34-80L48-106M0 84V116M-34 80L-48 106M34 80L48 106" class="line" stroke="#12324a" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
        </g>
      </g>`,
  },
};
