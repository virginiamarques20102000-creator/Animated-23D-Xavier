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
      vec2 e=vec2(1./2048.,0.); float hx=textureLod(masc,u+e.xy,1.).b-textureLod(masc,u-e.xy,1.).b, hy=textureLod(masc,u+e.yx*2.,1.).b-textureLod(masc,u-e.yx*2.,1.).b;
      vec3 le=normalize(cross(vec3(0,1,0),N)), no=cross(N,le); N=normalize(N-(le*hx+no*hy)*1.6*(1.-agua));
      c=c/(1.+max(0.,dot(c,vec3(.33))-.18)*1.4); float g=0.; if(mancha>0.001){ g=gosma(p)*smoothstep(.45,.75,m.r);
        if(g>0.001){ vec3 a=normalize(cross(hit,vec3(0,1,0))), b=cross(a,hit); vec2 q=vec2(dot(p,a),dot(p,b)); vec2 fl=q*2.6-normalize(q+1e-4)*t*.05+(vec2(alt(p),alt(p.zxy))-.5)*.25;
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
  const terra = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 100), mat); cena.add(terra);
  const atm = new THREE.Mesh(new THREE.SphereGeometry(1.045, 96, 64), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending, uniforms: { sol: { value: SOL } },
    vertexShader: `varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 sol; varying vec3 vW; void main(){ vec3 d=normalize(vW-cameraPosition); float b=length(cross(cameraPosition,d)); float k=smoothstep(1.045,1.0,b); gl_FragColor=vec4(vec3(.18,.45,1.)*k*k*(.1+.9*max(0.,dot(normalize(vW),sol)*.7+.4))*.9,1.); }` })); cena.add(atm);
  const luz = new THREE.DirectionalLight(0xffecd0, 2.7); luz.position.copy(SOL).multiplyScalar(6).add(V3(0, 1.2, 0)); luz.target.position.set(0, 1.2, 0); cena.add(luz, luz.target);
  luz.castShadow = true; luz.shadow.mapSize.set(2048, 2048); Object.assign(luz.shadow.camera, { left: -1.7, right: 1.7, top: 1.7, bottom: -1.7, near: 0.5, far: 12 }); luz.shadow.bias = -0.0015; luz.shadow.normalBias = 0.012; luz.shadow.radius = 3;
  cena.add(new THREE.HemisphereLight(0x8fa8d8, 0x3a6a90, 0.85));
  const contra = new THREE.DirectionalLight(0x9fb8ff, 2.6); contra.position.set(-3, 3, -4); cena.add(contra);
  const frente = new THREE.DirectionalLight(0xffe2c4, 0.75); frente.position.set(-1.5, 0.8, 6); cena.add(frente);
  return { cena, terra, U, luz };
}
// JATO: vários fios de líquido trançados (1 grosso + 5 finos), deformados por ruído correndo + pingos + respingo no mar
export function criaJato(cena, TX) {
  const N = 100, M = 18, FIOS = 6; const mat = new THREE.MeshPhongMaterial({ map: TX.vomito_jato, specular: 0x4a5230, shininess: 30, emissive: 0x0c1002, side: THREE.DoubleSide });
  const tubos = Array.from({ length: FIOS }, () => { const pos = new Float32Array((N + 1) * (M + 1) * 3), uv = new Float32Array((N + 1) * (M + 1) * 2), idx = [];
    for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; idx.push(a, a + 1, b, a + 1, b + 1, b); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(pos, 3)); g.setAttribute("uv", new THREE.BufferAttribute(uv, 2)); g.setIndex(idx); const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.castShadow = m.receiveShadow = true; cena.add(m); return { g, pos, uv, m }; });
  const cores = [0x6f8a24, 0x7d9a2c, 0xa89a38, 0xa8602a, 0x64801f]; const bola = new THREE.IcosahedronGeometry(1, 2);
  const mk = (n) => Array.from({ length: n }, (_, i) => { const m = new THREE.Mesh(bola, new THREE.MeshPhongMaterial({ color: cores[i % 5], specular: 0x909878, shininess: 50 })); m.visible = false; m.castShadow = true; cena.add(m); return m; });
  const PING = mk(60), COROA = mk(46);
  const hs = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
  // a: boca, c1/c2: controle, b: ponto de queda, nb: normal lá, ini/fim 0..1 = trecho existente, r: raio
  return function quadro(t, { a, c1, c2, b, nb, ini = 0, fim = 1, r = 0.06 }) {
    const on = fim > ini + 0.01; const cv = new THREE.CubicBezierCurve3(a, c1, c2, b); const ref = V3(1, 0, 0.1).normalize();
    tubos.forEach(({ g, pos, uv, m }, q) => { m.visible = on; if (!on) return; const fino = q > 0, R0 = fino ? r * (0.2 + hs(q, 11) * 0.22) : r;
      for (let i = 0; i <= N; i++) { const f = ini + (fim - ini) * i / N, p = cv.getPoint(f), tg = cv.getTangent(f), s2 = V3().crossVectors(tg, ref).normalize(), s1 = V3().crossVectors(s2, tg); const fl = f * 6.5 - t * 8.5 + q * 3.1;
        if (fino) { const an = q * 1.257 + Math.sin(fl * 0.35 + q) * 1.1 + f * 1.5, d = r * (0.55 + f * (0.9 + hs(q, 5) * 0.9)) * Math.min(1, f * 6); p.addScaledVector(s1, Math.cos(an) * d).addScaledVector(s2, Math.sin(an) * d); }
        const ponta = Math.min(1, (fim - f) * 9 + (fim >= 1 ? 1 : 0.1)) * Math.min(1, (f - ini) * 7 + (ini <= 0 ? 0.55 : 0.05)); const base = fim >= 1 ? 1 + 0.9 * Math.max(0, f - 0.88) / 0.12 : 1;
        for (let j = 0; j <= M; j++) { const an = j / M * PI * 2, x = Math.cos(an), y = Math.sin(an);
          const w = R0 * (1 + f * 0.6) * ponta * base * (1 + 0.17 * Math.sin(fl * 1.3 + x * 1.7) + 0.13 * Math.sin(fl * 2.9 + y * 2.9 + 1) + 0.11 * Math.sin(an * 3 + fl * 0.9) + 0.08 * Math.sin(an * 5 - fl * 1.7) + 0.09 * Math.sin(fl * 6.7 + an * 2));
          const k = (i * (M + 1) + j) * 3; pos[k] = p.x + (s1.x * x + s2.x * y) * w; pos[k + 1] = p.y + (s1.y * x + s2.y * y) * w; pos[k + 2] = p.z + (s1.z * x + s2.z * y) * w; const e = (i * (M + 1) + j) * 2; uv[e] = j / M + q * 0.3; uv[e + 1] = f * 1.1 - t * 1.6; } }
      g.attributes.position.needsUpdate = g.attributes.uv.needsUpdate = true; g.computeVertexNormals();
      const nn = g.attributes.normal; for (let i = 0; i <= N; i++) { const p = i * (M + 1), e = p + M; const v = V3(nn.getX(p) + nn.getX(e), nn.getY(p) + nn.getY(e), nn.getZ(p) + nn.getZ(e)).normalize(); nn.setXYZ(p, v.x, v.y, v.z); nn.setXYZ(e, v.x, v.y, v.z); } });
    PING.forEach((m, i) => { const f = (hs(i, 1) + t * (1.0 + hs(i, 2) * 0.35)) % 1; m.visible = on && f > ini && f < fim; if (!m.visible) return; const p = cv.getPoint(f), an = hs(i, 3) * 6.28, rr = r * (0.75 + f * 0.9) * (0.7 + hs(i, 4) * 0.9); m.position.set(p.x + Math.cos(an) * rr, p.y + Math.sin(an) * rr * 0.5, p.z + Math.sin(an) * rr); const s = r * (0.09 + hs(i, 5) ** 2 * 0.24); m.scale.set(s, s * (1.2 + hs(i, 6)), s); m.rotation.set(t * 5 + i, i, t * 3); });
    const t1 = V3(0, 1, 0).cross(nb).normalize(), t2 = nb.clone().cross(t1);
    COROA.forEach((m, i) => { const u = (t * (1.5 + hs(i, 7)) + hs(i, 8)) % 1; m.visible = on && fim >= 1; if (!m.visible) return; const an = i * 2.399 + Math.floor(t * (1.5 + hs(i, 7)) + hs(i, 8)) * 1.3, al = r * (1.2 + hs(i, 9) * 2.6);
      m.position.copy(b).addScaledVector(t1, Math.cos(an) * u * al * 1.6).addScaledVector(t2, Math.sin(an) * u * al * 1.6).addScaledVector(nb, Math.sin(u * PI) * al * 0.7 * (0.5 + hs(i, 3))); m.scale.setScalar(r * (0.07 + hs(i, 4) * 0.17) * (1 - u * 0.6)); });
  };
}
