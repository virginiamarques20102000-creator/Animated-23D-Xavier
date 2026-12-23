// ESPAÇO: só a Terra (Natural Earth / NASA) + estrelas; mancha de vômito recortada pelo continente; jato líquido.
import * as THREE from "three";
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const LL = (lon, lat) => { const p = (lon + 180) * PI / 180, l = lat * PI / 180; return V3(-Math.cos(p) * Math.cos(l), Math.sin(l), Math.sin(p) * Math.cos(l)); };
export const SOL = V3(0.5, 0.5, 0.95).normalize();
export function criaTerra(TX) {
  const cena = new THREE.Scene(); cena.background = new THREE.Color(0x010207);
  { // estrelas: pontos pequenos de brilhos diferentes
    let s = 7; const R = () => (s = (s * 16807) % 2147483647) / 2147483647; const n = 2600, p = new Float32Array(n * 3), c = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) { const v = V3(R() - 0.5, R() - 0.5, R() - 0.5).normalize().multiplyScalar(200); p.set([v.x, v.y, v.z], i * 3); const b = 0.25 + Math.pow(R(), 5) * 1.6, q = R(); c.set([b * (0.85 + q * 0.15), b * 0.92, b * (1.1 - q * 0.2)], i * 3); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("color", new THREE.BufferAttribute(c, 3)); cena.add(new THREE.Points(g, new THREE.PointsMaterial({ vertexColors: true, size: 2.0, sizeAttenuation: false }))); }
  { // fundo: névoa azul bem fraca (dá recorte pro cabelo preto)
    const m = new THREE.Mesh(new THREE.SphereGeometry(190, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { ruido: { value: TX.ruido } }, vertexShader: `varying vec3 v; void main(){ v=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `uniform sampler2D ruido; varying vec3 v; void main(){ vec2 u=v.xy*.55; float n=texture2D(ruido,u).r*.6+texture2D(ruido,u*2.3+.3).b*.4; float k=smoothstep(.42,.8,n); vec3 c=mix(vec3(.004,.006,.016),vec3(.022,.03,.085),k)+vec3(.05,.022,.06)*pow(k,3.)*.8; c+=vec3(.010,.018,.045)*exp(-dot(v.xy-vec2(0.,.12),v.xy-vec2(0.,.12))*9.); gl_FragColor=vec4(c,1.); }` })); m.renderOrder = -5; cena.add(m); }
  const U = { cor: { value: TX.terra }, masc: { value: TX.terra_masc }, ruido: { value: TX.ruido }, vom: { value: TX.vomito }, sol: { value: SOL }, hit: { value: LL(-22, 2) }, mancha: { value: 0 }, t: { value: 0 }, nuv: { value: 0 }, nuvForca: { value: 0.75 },
    ao: { value: Array.from({ length: 6 }, () => new THREE.Vector4(0, 9, 0, 0.1)) } };
  const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: `varying vec3 vP,vW; void main(){ vP=normalize(position); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform sampler2D cor,masc,ruido,vom; uniform vec3 sol,hit; uniform float mancha,t,nuv,nuvForca; uniform vec4 ao[6]; varying vec3 vP,vW;
    vec2 ll(vec3 p){ return vec2(atan(p.z,-p.x)/6.2831853+ (p.z<0.?1.:0.), asin(clamp(p.y,-1.,1.))/3.14159265+.5); }
    vec4 tg(sampler2D s, vec2 u){ return textureGrad(s,u,vec2(dFdx(vP.x)*.16,0.),vec2(0.,dFdy(vP.y)*.32)); }
    float alt(vec3 p){ vec3 a=p*3.1; return (texture2D(ruido,a.xy+a.z*.31).r+texture2D(ruido,a.zy*1.9-a.x*.4).g*.6)/1.6; }
    // quanto de vômito existe neste ponto (0..1): forma orgânica com dedos, só em cima de água
    float gosma(vec3 p){ float ang=acos(clamp(dot(p,hit),-1.,1.)); float n=(alt(p*.55+.2)-.5)*2.6; float r=mancha*(1.+n*.75); return smoothstep(0.,.05+.02*mancha, r-ang); }
    void main(){ vec3 p=normalize(vP), N=normalize(vW), Vd=normalize(cameraPosition-vW); vec2 u=ll(p);
      vec3 c=tg(cor,u).rgb; vec3 m=tg(masc,u).rgb; float agua=smoothstep(.35,.65,m.r);
      vec3 mar=mix(vec3(.004,.032,.10),vec3(.010,.085,.17),alt(p*.7)); mar=mix(mar,vec3(.01,.16,.20),smoothstep(.0,.35,.5-abs(m.r-.5))*.6); c=mix(c*vec3(1.12,1.,.86),mar,agua);
      vec2 e=vec2(1./640.,0.); float hx=textureLod(masc,u+e.xy,1.).b-textureLod(masc,u-e.xy,1.).b, hy=textureLod(masc,u+e.yx*2.,1.).b-textureLod(masc,u-e.yx*2.,1.).b;
      vec3 le=normalize(cross(vec3(0,1,0),N)), no=cross(N,le); N=normalize(N-(le*hx+no*hy)*1.6*(1.-agua));
      c=c/(1.+max(0.,dot(c,vec3(.33))-.18)*1.4); float g=0.; if(mancha>0.001){ g=gosma(p)*smoothstep(.45,.75,m.r);
        if(g>0.001){ vec3 a=normalize(cross(hit,vec3(0,1,0))), b=cross(a,hit); vec2 q=vec2(dot(p,a),dot(p,b)); vec2 fl=q*2.6+vec2(.013,-.02)*t+(vec2(alt(p),alt(p.zxy))-.5)*.25;
          vec3 v=texture2D(vom,fl).rgb; float h0=g*.5+alt(p*1.6)*.35, d=.006; vec3 pa=normalize(p+a*d), pb=normalize(p+b*d);
          float ha=gosma(pa)*.5+alt(pa*1.6)*.35, hb=gosma(pb)*.5+alt(pb*1.6)*.35; N=normalize(N-(-le*(ha-h0)+no*(hb-h0))*2.4*min(1.,g*3.));
          c=mix(c,v*.8,smoothstep(.0,.5,g)*.96); } }
      float dif=max(dot(N,sol),0.), luz=dif*1.9; vec3 R=reflect(-sol,N);
      float esp=pow(max(dot(R,Vd),0.),mix(28.,46.,g))*mix(agua*.22,.3,step(.2,g));
      vec2 un=u+vec2(nuv,0.); float nb=smoothstep(.10,.75,tg(masc,un).g), ns=smoothstep(.10,.75,textureLod(masc,un+vec2(.0035,.004),1.).g); nb*=nuvForca*(1.-g*.85); ns*=nuvForca*(1.-g*.85);
      vec3 o=c*(luz*(1.-ns*.55)*vec3(1.05,.98,.88)+vec3(.045,.06,.10))+esp*vec3(1.,.93,.8)*(1.-nb);
      float gd=max(dot(normalize(vW),sol),0.); o=mix(o,vec3(1.,.97,.93)*(gd*.95+.04),nb);
      for(int i=0;i<6;i++){ float d=distance(vW,ao[i].xyz)/ao[i].w; o*=mix(.3,1.,smoothstep(.25,1.,d)); }   // sombra de contato
      float bd=1.-max(dot(normalize(vW),Vd),0.); o+=vec3(.12,.34,.85)*pow(bd,3.2)*(.12+gd*1.0)*.7; gl_FragColor=vec4(o,1.); }` });
  const terra = new THREE.Mesh(new THREE.SphereGeometry(1, 28, 18), mat); cena.add(terra);
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.06, 28, 18), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, uniforms: { sol: { value: SOL } },
    vertexShader: `varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 sol; varying vec3 vW; void main(){ vec3 d=normalize(vW-cameraPosition); float b=length(cross(cameraPosition,d)); float k=smoothstep(1.045,1.0,b); gl_FragColor=vec4(vec3(.18,.45,1.)*k*k*(.1+.9*max(0.,dot(normalize(vW),sol)*.7+.4))*.9,1.); }` })); cena.add(atm);
  const luz = new THREE.DirectionalLight(0xffecd0, 2.7); luz.position.copy(SOL).multiplyScalar(6).add(V3(0, 1.2, 0)); luz.target.position.set(0, 1.2, 0); cena.add(luz, luz.target);
  luz.castShadow = true; luz.shadow.mapSize.set(2048, 2048); Object.assign(luz.shadow.camera, { left: -1.7, right: 1.7, top: 1.7, bottom: -1.7, near: 0.5, far: 12 }); luz.shadow.bias = -0.0015; luz.shadow.normalBias = 0.012; luz.shadow.radius = 3;
  cena.add(new THREE.HemisphereLight(0x8fa8d8, 0x3a6a90, 0.85));
  const contra = new THREE.DirectionalLight(0x9fb8ff, 2.6); contra.position.set(-3, 2.2, -3.2); cena.add(contra);
  const frente = new THREE.DirectionalLight(0xffe2c4, 2.4); frente.position.set(-1.5, 0.8, 6); cena.add(frente);
  return { cena, terra, U, luz };
}
// LÍQUIDO: material próprio — superfície correndo pra baixo, furos que rasgam o jato em fios, borda translúcida, brilho molhado
export const matLiquido = (TX, sol, o = {}) => new THREE.ShaderMaterial({ transparent: true, side: THREE.DoubleSide, uniforms: { t: { value: 0 }, ruido: { value: TX.ruido }, sol: { value: sol }, q: { value: o.q ?? 0 }, quebra: { value: o.quebra ?? 0.4 }, luz: { value: o.luz ?? 1 }, vel: { value: o.vel ?? 1.5 }, nev: { value: new THREE.Vector4(0.55, 0.7, 0.9, 0) } },
  vertexShader: `varying vec2 vU; varying vec3 vN,vW; void main(){ vU=uv; vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `uniform sampler2D ruido; uniform vec3 sol; uniform float t,q,quebra,luz,vel; uniform vec4 nev; varying vec2 vU; varying vec3 vN,vW;
  void main(){ float f=vU.y; vec2 c=vec2(vU.x*2.+q*.37, f*.55-t*vel*.55+q*.21); float a=texture2D(ruido,c).r, b=texture2D(ruido,vec2(vU.x*4.+q,f*1.7-t*vel*1.7)).g, d=texture2D(ruido,vec2(vU.x*7.,f*5.-t*vel*5.)+q).r;
    float n=a*.6+b*.4; float lim=quebra*(.18+.82*smoothstep(.12,.95,f)); if(n<.30+lim*.34) discard; float beira=smoothstep(.30+lim*.34,.42+lim*.34,n);
    vec3 V=normalize(cameraPosition-vW), N=normalize(vN); if(dot(N,V)<0.) N=-N; vec3 e1=normalize(cross(N,vec3(.3,1.,.2))); N=normalize(N+e1*(b-.5)*1.5+vec3(0.,1.,0.)*(a-.5)*.7);
    float dif=max(dot(N,sol),0.), nv=max(dot(N,V),0.); vec3 cor=mix(vec3(.10,.17,.012),vec3(.40,.47,.045),smoothstep(.35,.72,b*.6+a*.4)); cor=mix(cor,vec3(.42,.17,.03),smoothstep(.80,.84,d)*.8); cor=mix(cor,vec3(.55,.50,.22),smoothstep(.18,.14,d)*.6);
    vec3 o=cor*(.30+dif*1.75)*luz; o+=vec3(.42,.55,.05)*pow(1.-nv,2.)*.55*luz; o+=vec3(1.,.97,.85)*pow(max(dot(N,normalize(sol+V)),0.),70.)*1.1*luz; o=mix(o,nev.rgb,nev.w);
    gl_FragColor=vec4(o,beira*mix(.42,1.,smoothstep(.0,.6,nv))); }` });
// JATO: 1 veio irregular + 9 fios que se soltam e quebram + pingos + coroa de respingo com espuma onde bate
export function criaJato(cena, TX, o = {}) {
  const N = 30, M = 6, FIOS = o.fios ?? 8, sol = o.sol ?? SOL;
  const tubos = Array.from({ length: FIOS }, (_, q) => { const pos = new Float32Array((N + 1) * (M + 1) * 3), uv = new Float32Array((N + 1) * (M + 1) * 2), idx = [];
    for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); g.setIndex(idx); const mat = matLiquido(TX, sol, { q, quebra: (q ? 0.75 : 0.42) * (o.rasga ?? 1), luz: o.luz ?? 1, vel: o.vel ?? 1.5 }); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.castShadow = true; m.renderOrder = 3; cena.add(m); return { g, pos, uv, m, mat }; });
  const cores = [0x6f8a24, 0x7d9a2c, 0x9aa038, 0xa8602a, 0x64801f]; const bola = new THREE.IcosahedronGeometry(1, 0); const D = new THREE.Object3D();
  const inst = (n) => { const m = new THREE.InstancedMesh(bola, new THREE.MeshPhongMaterial({ color: 0xffffff, specular: 0x909878, shininess: 30, flatShading: true }), n); for (let i = 0; i < n; i++) m.setColorAt(i, new THREE.Color(cores[i % 5])); m.frustumCulled = false; m.castShadow = true; cena.add(m); return m; };
  const NP = 130, NCO = 150, PING = inst(NP), COROA = inst(NCO); COROA.castShadow = false;
  const ESP = Array.from({ length: 22 }, (_, i) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: TX.fumo, color: i % 3 ? 0xc6d08a : 0xf0f2dc, transparent: true, depthWrite: false, opacity: 0.5 })); s.renderOrder = 4; cena.add(s); return s; });
  const hs = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
  const zero = () => { D.scale.setScalar(0); D.updateMatrix(); };
  // a: boca, c1/c2: controle, b: ponto de queda, nb: normal lá, ini/fim 0..1 = trecho existente, r: raio
  return function quadro(t, { a, c1, c2, b, nb, ini = 0, fim = 1, r = 0.06, forca = 1 }) {
    const on = fim > ini + 0.01; const cv = new THREE.CubicBezierCurve3(a, c1, c2, b); const ref = V3(1, 0, 0.1).normalize(), L = a.distanceTo(b);
    tubos.forEach(({ g, pos, uv, m, mat }, q) => { m.visible = on; if (!on) return; mat.uniforms.t.value = t; const fino = q > 0, R0 = fino ? r * (0.10 + hs(q, 11) * 0.2) : r * (o.grosso ?? 0.62);
      for (let i = 0; i <= N; i++) { const f = ini + (fim - ini) * i / N, p = cv.getPoint(f), tg = cv.getTangent(f), s2 = V3().crossVectors(tg, ref).normalize(), s1 = V3().crossVectors(s2, tg); const fl = f * 7.5 - t * 10 + q * 3.1;
        const bal = Math.min(1, f * 2.2) * r; p.addScaledVector(s1, (Math.sin(fl * 0.9) * 0.22 + Math.sin(fl * 2.3 + 1) * 0.12) * bal).addScaledVector(s2, Math.cos(fl * 0.7) * 0.15 * bal);
        if (fino) { const an = q * 0.698 + Math.sin(fl * 0.3 + q) * 0.9, d = r * (0.42 + f * f * (0.7 + hs(q, 5) * 1.3)) * Math.min(1, f * 5); p.addScaledVector(s1, Math.cos(an) * d).addScaledVector(s2, Math.sin(an) * d); }
        const ponta = Math.min(1, (fim - f) * 7 + (fim >= 1 ? 0.6 : 0.03)) * Math.min(1, (f - ini) * 9 + (ini <= 0 ? 0.62 : 0.03));
        for (let j = 0; j <= M; j++) { const an = j / M * PI * 2, x = Math.cos(an), y = Math.sin(an);
          const w = R0 * (1 - f * 0.12) * ponta * (1 + 0.30 * Math.sin(fl * 1.5 + x * 1.2) + 0.22 * Math.sin(fl * 3.7 + y * 2.1 + 1) + 0.16 * Math.sin(an * 3 + fl * 1.3) + 0.12 * Math.sin(an * 2 - fl * 5.1) * f);
          const k = (i * (M + 1) + j) * 3; pos[k] = p.x + (s1.x * x + s2.x * y) * w; pos[k + 1] = p.y + (s1.y * x + s2.y * y) * w; pos[k + 2] = p.z + (s1.z * x + s2.z * y) * w; const e = (i * (M + 1) + j) * 2; uv[e] = j / M; uv[e + 1] = f; } }
      g.attributes.position.needsUpdate = g.attributes.uv.needsUpdate = true; g.computeVertexNormals();
      const nn = g.attributes.normal; for (let i = 0; i <= N; i++) { const p = i * (M + 1), e = p + M; const v = V3(nn.getX(p) + nn.getX(e), nn.getY(p) + nn.getY(e), nn.getZ(p) + nn.getZ(e)).normalize(); nn.setXYZ(p, v.x, v.y, v.z); nn.setXYZ(e, v.x, v.y, v.z); } });
    for (let i = 0; i < NP; i++) { const f = (hs(i, 1) + t * (0.95 + hs(i, 2) * 0.45)) % 1; if (!on || f < ini + 0.05 || f > fim) { zero(); PING.setMatrixAt(i, D.matrix); continue; } const p = cv.getPoint(f), an = hs(i, 3) * 6.28, rr = r * (0.5 + f * f * 2.4 * hs(i, 4) + f * 0.4); D.position.set(p.x + Math.cos(an) * rr, p.y + Math.sin(an) * rr * 0.5, p.z + Math.sin(an) * rr); const s = r * (o.ping ?? 1) * (0.05 + hs(i, 5) ** 3 * 0.17); D.quaternion.setFromUnitVectors(V3(0, 1, 0), cv.getTangent(f)); D.scale.set(s, s * (1.3 + hs(i, 6) * 2.2), s); D.updateMatrix(); PING.setMatrixAt(i, D.matrix); } PING.instanceMatrix.needsUpdate = true;
    const t1 = V3(0, 1, 0.01).cross(nb).normalize(), t2 = nb.clone().cross(t1), bate = on && fim >= 1;
    for (let i = 0; i < NCO; i++) { const ve = 1.6 + hs(i, 7) * 1.4, fa = t * ve + hs(i, 8), u = fa % 1; if (!bate) { zero(); COROA.setMatrixAt(i, D.matrix); continue; } const an = i * 2.399 + Math.floor(fa) * 1.3, al = r * (1.3 + hs(i, 9) * 3.2) * forca, h = al * (0.5 + hs(i, 3) * 0.9) * 4 * u * (1 - u);
      D.position.copy(b).addScaledVector(t1, Math.cos(an) * (r * 0.5 + u * al)).addScaledVector(t2, Math.sin(an) * (r * 0.5 + u * al)).addScaledVector(nb, h); const s = r * (0.05 + hs(i, 4) ** 2 * 0.17) * (1 - u * 0.5); D.quaternion.identity(); D.scale.set(s, s * 1.5, s); D.updateMatrix(); COROA.setMatrixAt(i, D.matrix); } COROA.instanceMatrix.needsUpdate = true;
    ESP.forEach((s, i) => { s.visible = bate; if (!bate) return; const u = (t * (0.7 + hs(i, 2) * 0.5) + hs(i, 1)) % 1, an = i * 2.399; const d = r * (0.3 + u * 2.6) * forca; s.position.copy(b).addScaledVector(t1, Math.cos(an) * d).addScaledVector(t2, Math.sin(an) * d).addScaledVector(nb, r * (0.25 + 0.7 * Math.sin(u * PI) * forca)); s.scale.setScalar(r * (1.1 + u * 2.4)); s.material.opacity = 0.55 * Math.sin(u * PI); s.material.rotation = i + u; });
  };
}
