// MAR do Ceará: superfície com ondas (geometria + mapa de ondas), céu de foto, jangada, praia com falésias e coqueiros,
// mancha de vômito boiando e nuvem de fedor.
import * as THREE from "three";
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const SOLM = V3(0.55, 0.5, 0.62).normalize();
const OND = [[0.8, 0.6, 0.16, 11, 1.0], [-0.35, 0.94, 0.10, 6.3, 1.3], [0.95, -0.3, 0.05, 3.7, 1.7], [0.2, 0.98, 0.035, 2.3, 2.1]];   // dirx, dirz, amp, comprimento, fase
export function altura(x, z, t) { let y = 0; for (const [dx, dz, a, L, f] of OND) { const k = 2 * PI / L; y += a * Math.sin(k * (dx * x + dz * z) - Math.sqrt(9.8 * k) * t * 0.8 + f); } return y; }
const semente = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647;
const CEU_GLSL = `vec3 ceu(sampler2D s, vec3 d, float lod){ float az=atan(d.x,-d.z); float tri=abs(fract(az/6.2831853+.25)*2.-1.)*2.-1.; float el=asin(clamp(d.y,0.,1.))/1.5707963; vec3 c=textureLod(s,vec2(.56+tri*.25,el*.72+.13),lod).rgb; float g=dot(c,vec3(.33)); vec3 az2=mix(vec3(.22,.52,.98),vec3(.03,.17,.68),smoothstep(0.,.55,el)); c=mix(az2*(.55+g*.8),c*1.35,smoothstep(.16,.62,g+(c.r-c.b)*.6)*.85); return c; }`;
export function criaMar(TX, op = {}) {
  const SOLM_ = op.sol ?? SOLM;
  const cena = new THREE.Scene(); cena.fog = new THREE.Fog(0xb9c4cc, 60, 420);
  const ceu = new THREE.Mesh(new THREE.SphereGeometry(500, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { s: { value: TX.ceu } },
    vertexShader: `varying vec3 v; void main(){ v=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`, fragmentShader: `uniform sampler2D s; varying vec3 v; ${CEU_GLSL} void main(){ gl_FragColor=vec4(ceu(s,normalize(v),0.),1.); }` })); ceu.renderOrder = -9; cena.add(ceu);
  const sol = new THREE.DirectionalLight(0xffe2b4, 3.6); sol.position.copy(SOLM_).multiplyScalar(14); cena.add(sol, sol.target); sol.castShadow = true; sol.shadow.mapSize.set(2048, 2048); Object.assign(sol.shadow.camera, { left: -4, right: 4, top: 5, bottom: -3, near: 1, far: 30 }); sol.shadow.bias = -0.001; sol.shadow.normalBias = 0.015; sol.shadow.radius = 1.2;
  cena.add(new THREE.HemisphereLight(0xa8c8f8, 0x5a6a62, 0.9));
  const enche = new THREE.DirectionalLight(0xfff0e0, 2.5); enche.name = "enche"; enche.position.set(-1, 1.2, 8); cena.add(enche);
  // superfície: malha polar fina perto, grossa longe
  const NR = 64, NA = 72, p = [], ix = []; for (let i = 0; i <= NR; i++) { const rr = 0.2 + 480 * Math.pow(i / NR, 3.6); for (let j = 0; j <= NA; j++) { const a = j / NA * PI * 2; p.push(Math.cos(a) * rr, 0, Math.sin(a) * rr); } }
  for (let i = 0; i < NR; i++) for (let j = 0; j < NA; j++) { const a = i * (NA + 1) + j, b = a + NA + 1; ix.push(a, a + 1, b, a + 1, b + 1, b); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix);
  const U = { t: { value: 0 }, ond: { value: TX.ondas }, ruido: { value: TX.ruido }, vom: { value: TX.vomito }, s: { value: TX.ceu }, sol: { value: SOLM_ }, rasa: { value: new THREE.Vector2(...(op.rasa ?? [-70, -55])) }, onda: { value: new THREE.Vector4(0, 40, 6, 0) },   // onda grande: amp, z, largura
    slick: { value: new THREE.Vector4(0, 1, 999, 0) }, jang: { value: V3(0, 0, 0) }, praia: { value: -70 }, massa: { value: 0 }, mac: { value: TX.macarrao }, claro: { value: 0 } };   // slick: direção xz de onde vem, distância da frente, força
  const w = OND.map(([dx, dz, a, L, f]) => { const k = 2 * PI / L, om = Math.sqrt(9.8 * k) * 0.8; return `ph=${k.toFixed(5)}*dot(vec2(${dx.toFixed(3)},${dz.toFixed(3)}),q)-${om.toFixed(5)}*t+${f.toFixed(3)}; y+=${a.toFixed(4)}*sin(ph)*at; d+=${(a * k).toFixed(5)}*vec2(${dx.toFixed(3)},${dz.toFixed(3)})*cos(ph)*at;`; }).join("\n");
  const mar = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: U, vertexShader: `uniform float t; uniform vec4 onda; varying vec3 vW; varying vec2 vD; varying float vB;
    void main(){ vec2 q=(modelMatrix*vec4(position,1.)).xz; float at=1./(1.+length(q)*.012); float y=0.,ph; vec2 d=vec2(0.); ${w}
      float zz=(q.y-onda.y-sin(q.x*.13)*1.2)/onda.z; float b=onda.x*exp(-zz*zz); y+=b; d.y+=b*-2.*zz/onda.z; vB=b; vD=d; vW=vec3(q.x,y,q.y); gl_Position=projectionMatrix*viewMatrix*vec4(vW,1.); }`,
    fragmentShader: `uniform float t,praia,massa,claro; uniform sampler2D mac; uniform vec2 rasa; uniform sampler2D ond,ruido,vom,s; uniform vec3 sol,jang; uniform vec4 slick,onda; varying vec3 vW; varying vec2 vD; varying float vB; ${CEU_GLSL}
    vec3 no(vec2 q,float e,vec2 v){ return texture2D(ond,q/e+v*t).rgb-.5; }
    void main(){ vec2 q0=vW.xz; float gr=1./max(1.,floor(length(cameraPosition-vW)/14.)); vec2 q=floor(q0*12.*gr)/(12.*gr); vec3 V=normalize(cameraPosition-vW); float dist=length(cameraPosition-vW); float f=1./(1.+dist*.018), f2=1./(1.+dist*.09);
      vec3 a=no(q,13.,vec2(.012,.02)), b=no(q.yx,5.3,vec2(-.03,.024)), c=no(q,1.9,vec2(.05,-.06)); float alto=a.b+b.b*.7;
      float n1=texture2D(ruido,q*.021+t*.002).r, n2=texture2D(ruido,q*.11-t*.004).g;
      float fr=slick.z+(n1-.5)*26.*slick.w+(n2-.5)*5.; float sj=smoothstep(0.,1.6,dot(q,slick.xy)-fr)*step(.001,slick.w); sj=max(sj,onda.w*smoothstep(.3,1.6,vB+(n2-.5)*1.2)); float bur=smoothstep(.60,.66,n2*.7+n1*.35); float g=sj*(1.-bur*.85);
      vec2 d=vD+(a.rg*.9+b.gr*.8)*f*(1.-g*.45)+c.rg*.75*f2*(1.-g*.6); vec3 N=normalize(vec3(-d.x,1.,-d.y));
      float fres=.02+.98*pow(1.-max(dot(N,V),0.),5.); fres=min(fres,.72); vec3 R=reflect(-V,N); R.y=abs(R.y)+.02; vec3 rc=ceu(s,normalize(R),3.5);
      vec3 ag=mix(vec3(.003,.045,.075),vec3(.008,.17,.20),clamp(.35+alto*1.3+vW.y*.8+vB*.12,0.,1.)); ag+=vec3(.01,.12,.09)*(1.-smoothstep(0.,1.,(q.y-rasa.x)/(rasa.y-rasa.x)))*(rasa.y<rasa.x?2.2:1.);
      float ds=max(dot(N,sol),0.); vec3 o=mix(ag*(.55+ds*.8),rc,fres); vec3 H=normalize(sol+V); o+=vec3(1.,.86,.62)*pow(max(dot(N,H),0.),mix(240.,60.,g))*mix(2.2,.35,g);
      float esp=smoothstep(.50,.60,alto*.6+c.b*.3+vW.y*.5+.18)*f*.55; esp=max(esp,(1.-smoothstep(0.,3.5,abs(q.y-praia-3.-sin(q.x*.09+t*.5)*1.5)-1.2*n2))*smoothstep(.35,.6,n2+.15));
      vec2 jq=q-jang.xz; float jd=length(jq*vec2(1.,1./2.35)); esp=max(esp,(1.-smoothstep(1.02,1.32,jd+(n2-.5)*.9))*.75*smoothstep(.35,.7,texture2D(ruido,q*.6+t*.05).g)); o=mix(o,vec3(.86,.9,.9)*(.5+ds*.5),clamp(esp,0.,1.)*(1.-g));
      if(g>.002){ vec2 vq=q*.23+vec2(t*.01,0.)+(vec2(n1,n2)-.5)*.35; vec3 v=texture2D(vom,vq).rgb; float bd=smoothstep(0.,.35,g)*(1.-smoothstep(.35,.95,g)); vec3 vc=v*(.35+ds*.95)*mix(1.,.8,f)+bd*vec3(.10,.12,.03); o=mix(o,mix(vc,rc,fres*.35)+vec3(1.,.9,.7)*pow(max(dot(N,H),0.),90.)*.5,smoothstep(0.,.3,g)*.95); }
      if(massa>.5){ vec3 mm=texture2D(mac,q0*.16).rgb; mm*=mm; o=mm*(.35+ds*1.35)+vec3(1.,.8,.5)*pow(max(dot(N,H),0.),40.)*.25; }
      o*=mix(.38,1.,smoothstep(.55,1.25,length((jq+vec2(.35,.3))*vec2(1./1.05,1./2.3))));   // sombra da jangada
      vec3 hz=ceu(s,normalize(vec3(-V.x,.03,-V.z)),2.); o=mix(o,hz,smoothstep(70.,470.,dist)*.92); gl_FragColor=vec4(o,1.); }` })); mar.frustumCulled = false; cena.add(mar);
  return { cena, U, mar, sol };
}
const L = (map, cor = 0xffffff, o = {}) => new THREE.MeshPhongMaterial({ map, color: cor, specular: 0x0c0c0a, shininess: 10, ...o });
const rep = (t, x, y) => { const c = t.clone(); c.repeat.set(x, y); c.needsUpdate = true; return c; };
const somb = (m) => { m.castShadow = m.receiveShadow = true; return m; };
export function criaJangada(TX) {
  const g = new THREE.Group(); const mad = rep(TX.Planks005, 0.3, 1.1), mad2 = rep(TX.Planks002, 0.5, 0.5);
  // casco: 6 toras (paus de piúba) afinadas e levemente erguidas na proa (+z)
  for (let i = 0; i < 8; i++) { const x = (i - 3.5) * 0.205, comp = 4.5 - Math.abs(i - 3.5) * 0.18; const c = new THREE.CylinderGeometry(0.115, 0.115, comp, 7, 6); c.rotateX(PI / 2); const p = c.attributes.position;
    for (let k = 0; k < p.count; k++) { const z = p.getZ(k), u = z / (comp / 2), s = 1 - 0.45 * Math.pow(Math.max(0, Math.abs(u) - 0.55) / 0.45, 2); p.setXYZ(k, p.getX(k) * s, p.getY(k) * s + 0.16 * Math.pow(Math.max(0, u), 3) + 0.05 * u * u, z); } c.computeVertexNormals();
    const m = somb(new THREE.Mesh(c, L(mad, [0xfff0d0, 0xe8d4b4, 0xffe8c8][i % 3]))); m.position.set(x, 0.035, 0); g.add(m); }
  for (const z of [-1.5, -0.1, 1.45]) { const m = somb(new THREE.Mesh(new THREE.BoxGeometry(1.72, 0.07, 0.16), L(mad2, 0xb89a78))); m.position.set(0, 0.17, z); g.add(m); }
  { const b = somb(new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.06, 0.32), L(mad2, 0xc8a880))); b.position.set(0, 0.55, -1.5); g.add(b); for (const s of [-1, 1]) { const q = somb(new THREE.Mesh(new THREE.BoxGeometry(0.07, 0.42, 0.26), L(mad2, 0xa88a68))); q.position.set(s * 0.42, 0.35, -1.5); g.add(q); } }
  // mastro curvo + vela triangular branca (latina) inflada
  const cm = new THREE.CatmullRomCurve3([V3(0.35, 0.1, -0.95), V3(0.33, 1.6, -1.0), V3(0.15, 3.1, -1.12), V3(-0.25, 4.5, -1.35)]); g.add(somb(new THREE.Mesh(new THREE.TubeGeometry(cm, 6, 0.042, 5), L(rep(TX.Bark002, 1, 5), 0xc0a080))));
  { // vela latina aberta: triângulo mastro (alto/pé) → ponta da retranca, com barriga de vento em poucas faces
    const NV = 5, p = [], uv = [], ix = [], A = V3(-0.22, 4.35, -1.33), B = V3(0.36, 0.85, -0.96), C = V3(2.15, 1.05, -1.75); const id = (i, j) => i * (i + 1) / 2 + j;
    for (let i = 0; i <= NV; i++) for (let j = 0; j <= i; j++) { const u = i / NV, w = i ? j / i : 0, q = A.clone().lerp(B.clone().lerp(C, w), u); const m = cm.getPoint(Math.max(0, Math.min(1, (q.y - 0.1) / 4.4))); if (j === 0) { q.x = m.x; q.z = m.z; } q.z -= 1.5 * w * (1 - w) * u * (1.1 - 0.5 * u); p.push(q.x, q.y, q.z); uv.push(w * u * 2.2, u * 3.4); }
    for (let i = 0; i < NV; i++) for (let j = 0; j <= i; j++) { ix.push(id(i, j), id(i + 1, j), id(i + 1, j + 1)); if (j < i) ix.push(id(i, j), id(i + 1, j + 1), id(i, j + 1)); }
    const q = new THREE.BufferGeometry(); q.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); q.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); q.setIndex(ix); const n = q.toNonIndexed(); n.computeVertexNormals(); const v = new THREE.Mesh(n, L(TX.Fabric019, 0xf2e6cc, { side: THREE.DoubleSide, emissive: 0x3a3428 })); v.receiveShadow = true; g.add(v);
    const rt = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.035, B.distanceTo(C), 5), L(rep(TX.Bark002, 1, 4), 0xc0a080)); rt.position.copy(B).lerp(C, 0.5); rt.quaternion.setFromUnitVectors(V3(0, 1, 0), C.clone().sub(B).normalize()); g.add(somb(rt)); }
  // cesto de peixe + corda
  const ce = somb(new THREE.Mesh(new THREE.CylinderGeometry(0.2, 0.15, 0.28, 9, 1, true), L(rep(TX.Fabric027, 5, 1.5), 0xd8b070, { side: THREE.DoubleSide }))); ce.position.set(-0.5, 0.3, 0.75); g.add(ce); const fu = new THREE.Mesh(new THREE.CircleGeometry(0.18, 16), L(rep(TX.Fabric027, 2, 2), 0x6a5030)); fu.rotation.x = -PI / 2; fu.position.set(-0.5, 0.36, 0.75); g.add(fu);
  for (let i = 0; i < 4; i++) { const c = somb(new THREE.Mesh(new THREE.TorusGeometry(0.16 - i * 0.012, 0.018, 4, 10), L(rep(TX.Bark002, 6, 1), 0xd0b890))); c.rotation.x = PI / 2; c.position.set(0.5, 0.2 + i * 0.03, 1.0); g.add(c); }
  return g;
}
export function poeChapeu(pessoa, TX, boca) {   // chapéu de palha preso no osso da cabeça
  const pr = [[0.0, 0.098], [0.045, 0.096], [0.07, 0.082], [0.082, 0.05], [0.09, 0.0], [0.105, -0.006], [0.14, -0.010], [0.176, -0.004], [0.178, 0.002], [0.15, -0.004], [0.1, 0.004]].map(([a, b]) => new THREE.Vector2(a, b));
  const g = new THREE.Group(); const m = somb(new THREE.Mesh(new THREE.LatheGeometry(pr, 10), L(rep(TX.Fabric027, 10, 3), new THREE.Color(2.3, 1.75, 1.0), { side: THREE.DoubleSide }))); m.scale.set(1.1, 1.25, 1.3); g.add(m);
  const f = somb(new THREE.Mesh(new THREE.CylinderGeometry(0.088, 0.0935, 0.026, 10, 1, true), L(null, 0x5a2a1c))); f.scale.copy(m.scale); f.position.y = 0.018; g.add(f);
  g.position.set(0, boca[1] + 0.112, boca[2] - 0.095); g.rotation.x = -0.1; const pai = pessoa.grupo; pai.add(g); pai.updateWorldMatrix(true, true); pessoa.ossos.head.attach(g); return g;
}
// COSTA: praia + falésia alaranjada + mata + coqueiros
export function criaCosta(TX, z0 = -70) {
  const g = new THREE.Group(), R = semente(11); const ns = (x, k) => Math.sin(x * 0.11 * k + k) * 0.5 + Math.sin(x * 0.27 * k + 2 * k) * 0.3 + Math.sin(x * 0.63 * k) * 0.2;
  const faixa = (perf, mat, eu, ev, cor) => { const NX = 90, p = [], uv = [], ix = [], cs = []; const M = perf(0).length - 1;
    for (let i = 0; i <= NX; i++) { const x = (i / NX - 0.5) * 420, pf = perf(x); let s = 0; for (let j = 0; j <= M; j++) { if (j) s += Math.hypot(pf[j][0] - pf[j - 1][0], pf[j][1] - pf[j - 1][1]); p.push(x, pf[j][1], pf[j][0]); uv.push(x / eu, s / ev); const c = cor ? cor(x, j / M) : [1, 1, 1]; cs.push(...c); } }
    for (let i = 0; i < NX; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); }
    const q = new THREE.BufferGeometry(); q.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); q.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2)); q.setAttribute("color", new THREE.Float32BufferAttribute(cs, 3)); q.setIndex(ix); q.computeVertexNormals(); mat.vertexColors = true; mat.side = THREE.DoubleSide; g.add(new THREE.Mesh(q, mat)); };
  const pe = (x) => z0 - 13 - ns(x, 1) * 5, alt = (x) => 13 + ns(x, 0.6) * 4.5;
  faixa((x) => [[z0 + 9, -0.8], [z0 + 2, 0.15], [z0 - 6, 1.2], [pe(x) - 4, 2.4]], L(TX.Ground010, 0xffe6c0), 5, 5);
  const jit = new Map(); const h = (x, j) => { const k = Math.round(x * 100) + ":" + j; if (!jit.has(k)) jit.set(k, R() - 0.5); return jit.get(k); };
  faixa((x) => Array.from({ length: 13 }, (_, j) => { const u = j / 12, rav = Math.pow(Math.abs(Math.sin(x * 0.21 + ns(x, 1.7) * 2)), 0.6) * 3.2; return [pe(x) - u * 5.5 - rav * (0.25 + u * 0.75) * Math.sin(u * PI * 0.62 + 0.2) - h(x, j) * 0.9, 1.8 + u * (alt(x) - 1.8)]; }), L(TX.Rock026, 0xffffff), 7, 6,
    (x, u) => { const f = 0.5 + 0.5 * Math.sin(u * 17 + ns(x, 0.8) * 2.5), k = 0.85 + h(x, 99) * 0.25; return [k * (1.15 + f * 0.25), k * (0.52 + f * 0.24), k * (0.28 + f * 0.22)]; });
  faixa((x) => [[pe(x) - 5.2, alt(x) - 0.5], [pe(x) - 8, alt(x) + 0.8], [pe(x) - 20, alt(x) + 2.5], [pe(x) - 60, alt(x) + 9 + ns(x, 0.4) * 5], [pe(x) - 130, alt(x) + 5]], L(TX.Ground003, 0x8aa060), 9, 9);
  // folha de coqueiro com folíolos recortados
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 128; { const c = cv.getContext("2d"); for (let i = 0; i < 64; i++) for (const s of [-1, 1]) { const x = 8 + i * 3.8, l = 58 * Math.sin(Math.min(1, i / 64 * 1.02 + 0.12) * PI * 0.97) ** 0.6; c.strokeStyle = `rgb(${62 + (i * 37 % 40)},${96 + (i * 53 % 40)},${30 + (i * 17 % 18)})`; c.lineWidth = 2.6; c.beginPath(); c.moveTo(x, 64); c.lineTo(x + 20, 64 + s * l); c.stroke(); } c.strokeStyle = "#a8a050"; c.lineWidth = 4; c.beginPath(); c.moveTo(0, 64); c.lineTo(250, 64); c.stroke(); }
  const tf = new THREE.CanvasTexture(cv); tf.colorSpace = THREE.SRGBColorSpace; const mf = new THREE.MeshPhongMaterial({ map: tf, alphaTest: 0.35, side: THREE.DoubleSide, specular: 0x202818, shininess: 20 }); const mt = L(rep(TX.Bark002, 1, 6), 0xd8c4a4);
  const folha = new THREE.PlaneGeometry(3.6, 1.5, 4, 2); { const p = folha.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i) + 1.8, y = p.getY(i); p.setXYZ(i, x * (1 - 0.018 * x * x), x * 0.42 - x * x * 0.2 - Math.abs(y) * 0.35, y); } folha.computeVertexNormals(); }
  const COP = []; const coq = (x, y, z, alt, inc) => { const t = new THREE.Group(); t.position.set(x, y, z); const topo = V3(inc, alt, inc * 0.3); const cur = new THREE.QuadraticBezierCurve3(V3(0, -0.5, 0), V3(inc * 0.2, alt * 0.55, 0), topo); t.add(new THREE.Mesh(new THREE.TubeGeometry(cur, 4, 0.16, 5), mt));
    const cp = new THREE.Group(); cp.position.copy(topo); t.add(cp); for (let i = 0; i < 15; i++) { const f = new THREE.Mesh(folha, mf); f.rotation.order = "YZX"; f.rotation.set(0, i * 2.399, 0.35 - (i / 15) * 0.85); f.scale.setScalar(0.85 + R() * 0.35); cp.add(f); } COP.push({ cp, f: R() * 6 }); g.add(t); };
  for (let i = 0; i < 26; i++) { const x = -80 + i * 6.4 + (R() - 0.5) * 5; coq(x, 1.0, z0 - 6 - R() * 4, 7 + R() * 4, (R() - 0.35) * 4); } for (let i = 0; i < 16; i++) { const x = -90 + i * 12 + R() * 6; coq(x, alt(x) + 0.6, pe(x) - 9 - R() * 5, 6 + R() * 3, (R() - 0.5) * 3); }
  return { g, balanca(t) { for (const c of COP) { c.cp.rotation.z = Math.sin(t * 1.3 + c.f) * 0.05; c.cp.rotation.x = Math.sin(t * 1.7 + c.f * 2) * 0.04; } } };
}
export function criaFumo(cena, TX, n, cor, op = 0.3) {
  const R = semente(77); return Array.from({ length: n }, () => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.fumo, color: cor, transparent: true, opacity: op, depthWrite: false, rotation: R() * 6.28 })); s.userData = { a: R(), b: R(), c: R(), d: R() }; s.visible = false; cena.add(s); return s; });
}

const malha = (V, F, mat) => { const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(V.flat(), 3)); g.setIndex(F.flat()); const n = g.toNonIndexed(); n.computeVertexNormals(); return somb(new THREE.Mesh(n, mat)); };
// gaivota: corpo torneado + asas em 2 segmentos que batem. bate(t, k): k = 0 desmaiada (asas moles pra cima)
export function criaGaivota() {
  const g = new THREE.Group(), br = L(null, 0xf4f4f0), cz = L(null, 0x9aa4ac, { side: THREE.DoubleSide }), am = L(null, 0xe8a020), pt = L(null, 0x18181a, { side: THREE.DoubleSide });
  const c = somb(new THREE.Mesh(new THREE.LatheGeometry([[0, -0.3], [0.03, -0.26], [0.075, -0.12], [0.09, 0], [0.075, 0.12], [0.05, 0.19], [0.055, 0.25], [0.04, 0.3], [0, 0.32]].map(([a, b]) => new THREE.Vector2(a, b)), 7), br)); c.rotation.x = PI / 2; g.add(c);
  const b = somb(new THREE.Mesh(new THREE.ConeGeometry(0.016, 0.08, 8), am)); b.rotation.x = PI / 2; b.position.z = 0.35; g.add(b); for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.01, 8, 6), pt); o.position.set(s * 0.045, 0.02, 0.265); g.add(o); }
  g.add(malha([[-0.03, 0, -0.27], [0.03, 0, -0.27], [0.08, 0, -0.44], [-0.08, 0, -0.44]], [[0, 1, 2], [0, 2, 3]], br));
  const seg = (s, x1, z0, z1, a0, b0, a1, b1, mt) => malha([[0, 0, a0], [0, 0.022, (a0 + b0) / 2], [0, 0, b0], [0, -0.012, (a0 + b0) / 2], [s * x1, 0, a1], [s * x1, 0.014, (a1 + b1) / 2], [s * x1, 0, b1], [s * x1, -0.008, (a1 + b1) / 2]], (s > 0 ? [[0, 4, 1], [4, 5, 1], [1, 5, 2], [5, 6, 2], [2, 6, 3], [6, 7, 3], [3, 7, 0], [7, 4, 0], [4, 6, 5], [4, 7, 6]] : [[0, 1, 4], [4, 1, 5], [1, 2, 5], [5, 2, 6], [2, 3, 6], [6, 3, 7], [3, 0, 7], [7, 0, 4], [4, 5, 6], [4, 6, 7]]), mt);
  const asas = [-1, 1].map((s) => { const a = new THREE.Group(); a.position.set(s * 0.05, 0.04, 0.03); a.add(seg(s, 0.36, 0, 0, 0.12, -0.12, 0.15, -0.10, cz)); const q = new THREE.Group(); q.position.x = s * 0.36; q.add(seg(s, 0.30, 0, 0, 0.15, -0.10, 0.05, -0.12, cz)); const r = seg(s, 0.17, 0, 0, 0.05, -0.12, -0.10, -0.15, pt); r.position.x = s * 0.30; q.add(r); a.add(q); g.add(a); return { a, q, s }; });
  return { g, bate(t, k) { const f = Math.sin(t * 15) * 0.55 * k; for (const { a, q, s } of asas) { a.rotation.z = s * (f + 0.15 + (1 - k) * 0.9); q.rotation.z = s * (Math.sin(t * 15 - 0.9) * 0.4 * k - 0.2 + (1 - k) * 0.4); } } };
}
export function criaPeixe() {   // tainha prateada
  const cv = document.createElement("canvas"); cv.width = 256; cv.height = 256; { const x = cv.getContext("2d"), gr = x.createLinearGradient(0, 0, 0, 256); gr.addColorStop(0, "#ece8da"); gr.addColorStop(0.5, "#aab4b4"); gr.addColorStop(0.72, "#5c7480"); gr.addColorStop(1, "#2c3c48"); x.fillStyle = gr; x.fillRect(0, 0, 256, 256);   // escamas, guelra (v=1 é o dorso; canvas com flipY=false)
    for (let r = 0; r < 26; r++) for (let k = 0; k < 26; k++) { const px = 66 + k * 7 + (r % 2) * 3.5, py = r * 9; x.strokeStyle = "rgba(25,35,40,0.33)"; x.beginPath(); x.arc(px, py, 5, -1.3, 1.3); x.stroke(); x.fillStyle = "rgba(255,255,255,0.10)"; x.fillRect(px, py - 2, 3, 3); }
    x.strokeStyle = "rgba(60,30,30,0.7)"; x.lineWidth = 4; x.beginPath(); x.arc(30, 128, 34, -1.1, 1.1); x.stroke(); } const tp = new THREE.CanvasTexture(cv); tp.flipY = false; tp.colorSpace = THREE.SRGBColorSpace;
  const g = new THREE.Group(), N = 8, M = 8, p = [], ix = [], c = []; for (let i = 0; i <= N; i++) { const u = i / N, r = 0.075 * Math.pow(Math.sin(Math.pow(u, 0.75) * PI * 0.93 + 0.12), 0.8); for (let j = 0; j <= M; j++) { const a = j / M * PI * 2, y = Math.cos(a); p.push(Math.sin(a) * r * 0.55, y * r, 0.22 - u * 0.44); c.push(u, (y + 1) / 2); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; ix.push(a, a + 1, b, a + 1, b + 1, b); } const q = new THREE.BufferGeometry(); q.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); q.setAttribute("uv", new THREE.Float32BufferAttribute(c, 2)); q.setIndex(ix); q.computeVertexNormals();
  g.add(somb(new THREE.Mesh(q, new THREE.MeshPhongMaterial({ map: tp, specular: 0x70787c, shininess: 50, side: THREE.DoubleSide })))); const nd = L(null, 0x6a7880, { side: THREE.DoubleSide }); const ca = new THREE.Group(); ca.position.z = -0.2; ca.add(malha([[0, 0, 0.03], [0, 0.1, -0.13], [0, 0, -0.07], [0, -0.1, -0.13]], [[0, 1, 2], [0, 2, 3]], nd)); g.add(ca); g.add(malha([[0, 0.06, 0.08], [0, 0.12, -0.02], [0, 0.05, -0.07]], [[0, 1, 2]], nd));
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.013, 8, 6), L(null, 0xf0e8c0)); o.position.set(s * 0.027, 0.015, 0.165); g.add(o); const i = new THREE.Mesh(new THREE.SphereGeometry(0.008, 8, 6), L(null, 0x080808)); i.position.set(s * 0.036, 0.015, 0.167); g.add(i); }
  return { g, ca };
}
