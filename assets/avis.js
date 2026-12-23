(() => {
  // Seulement des effectifs : aucun texte d'avis, aucun nom.
  const DONNEES = "om,eu,8q,7b,4t,4i,3f,3g,2h,28,21,1v,1d,14,19,14,13,s,p,f,8,h,8,k,g,7,a,a,a,7,6,8,8,3,2,5,5,4,2,2,3,1,2,1,4,1,,,1,2,1,,,,,,,,,,,1,,1,v,j,r,i,l,c,g,d,e,b,e,g,8,7,6,3,9,a,c,5,5,2,4,3,7,4,2,,4,1,4,2,2,1,,1,1,,,,1,1,1,1,1,,,2,,,,,,,,,,,,,1,,2,,b,g,j,e,e,f,j,b,d,b,f,e,a,e,b,e,5,i,8,7,5,a,a,9,a,7,8,8,8,7,7,3,3,6,7,4,4,5,6,5,2,3,3,2,6,2,4,4,1,3,3,1,1,4,2,1,2,1,1,1,1,1,1,,1,,,2,,1,,,3,1,1,,2,1,1,1,1,1,2,1,,3,3,6,6,3,2,2,6,4,5,5,3,a,a,e,c,9,b,7,g,8,j,n,b,l,m,i,l,p,q,12,10,r,1c,11,1f,16,1e,1l,2y,30,47,6d,,,1,,,,,,2,1,,1,,2,1,1,1,2,4,,4,2,4,3,2,2,1,3,2,9,a,5,7,c,e,e,6,m,j,d,f,g,m,q,10,16,14,17,1k,1s,2o,22,2n,2a,33,3a,4y,4t,7p,9s,d7,kl,134,2ht,aj,5f,3e,2d,1e,20,1h,17,z,x,q,y,t,h,e,i,c,b,f,8,8,c,b,d,7,7,4,2,6,3,3,3,2,4,3,4,3,1,1,1,2,2,1,2,2,,2,,,,5,,2,1,,2,1,,,,,,,1,g,d,a,g,d,d,d,c,f,9,a,7,7,5,8,2,8,9,5,f,6,a,e,6,3,6,1,6,3,3,4,5,4,5,1,2,1,5,2,1,1,2,2,2,1,1,,1,1,1,2,,,,,,,,1,,,1,1,1,e,c,e,c,f,m,e,c,n,p,l,u,h,k,i,d,o,i,i,j,k,c,j,l,k,c,h,n,d,a,d,a,9,a,c,9,8,9,7,4,1,2,a,9,7,3,7,6,6,3,6,5,4,4,3,3,7,3,4,6,3,2,2,c,,,,,,,,,1,1,2,,1,,,2,3,1,2,2,2,,2,3,3,3,4,5,7,9,8,5,5,c,c,d,9,a,e,a,p,o,n,f,p,m,o,s,m,o,1p,s,u,1c,1d,1i,1m,26,1z,2l,35,4j,8d,fy,,,1,,,,1,,,,,,2,,,2,1,1,1,,,,1,3,1,2,1,3,4,2,4,5,4,8,4,8,8,d,9,f,8,c,b,d,i,h,s,m,n,13,2h,1a,19,1s,1s,2d,2n,35,4c,66,9q,g8,u6,27e,dt,9v,5p,4d,3e,31,22,2d,1u,1v,15,z,10,16,f,k,n,l,f,c,6,d,b,6,b,6,3,6,4,2,5,8,2,2,2,,1,2,2,1,5,1,2,,1,,1,1,1,2,1,,2,,2,,2,1,,,,2,1,,g,g,i,h,m,b,d,e,5,5,b,4,8,3,7,6,5,2,6,4,3,5,2,2,8,2,,1,4,1,1,3,2,1,1,3,,2,,1,4,,,,,2,,1,1,4,,,3,,,,,4,1,,,1,1,,7,b,8,7,4,d,b,b,b,9,7,b,f,f,8,a,i,g,i,f,5,a,f,k,l,h,d,d,f,i,e,8,c,8,8,c,8,9,c,b,9,8,9,a,b,a,4,1,7,5,6,3,6,3,8,5,3,4,3,2,2,4,1,8,,,1,,,1,,,1,,1,,,1,,1,1,2,1,2,2,2,,2,1,5,7,3,4,3,4,6,5,8,c,6,9,8,b,g,7,d,m,f,f,l,y,w,14,y,12,1d,1a,1g,1f,1v,2e,2p,31,3w,4l,67,88,a0,,,2,,,,,1,1,1,,1,1,1,1,1,3,2,1,,2,3,2,1,2,1,1,3,7,9,7,4,8,6,9,8,4,e,f,g,f,f,i,e,l,m,g,t,w,z,1e,1q,1g,1s,2i,2i,3j,38,4k,76,7z,cm,n8,19c,19r,n0,f8,9u,7w,5v,5a,3o,4d,2i,2p,2c,1q,1p,19,1e,13,13,p,l,l,n,j,b,f,e,8,7,a,9,d,6,8,8,1,2,3,2,2,1,1,1,1,1,,2,1,2,,1,1,2,,,,,,,,1,,,1,,1u,1r,1a,16,n,g,j,p,f,i,k,f,g,9,8,5,9,6,5,6,4,3,7,3,,1,5,2,5,1,3,1,1,4,2,,1,1,,3,1,,,,1,2,,,,,1,,,,,,,,1,,,,,,k,c,j,7,f,f,8,9,d,b,a,5,a,5,5,4,3,4,9,3,3,5,7,3,6,6,6,9,7,7,5,,4,1,4,2,3,2,,3,,6,1,,1,2,2,3,2,1,1,1,1,,3,3,,2,,,,1,1,3,1,,2,,1,,,,,,,2,,1,,,3,2,2,1,,4,5,2,1,3,1,,2,1,1,4,1,1,6,2,4,2,4,6,4,1,6,4,b,8,c,7,6,8,6,d,9,b,8,9,d,c,c,o,s,r,13,1l,,,,,,,,1,1,,1,,,2,,1,,3,2,4,2,1,4,3,3,3,3,1,3,8,6,4,4,6,7,9,6,6,6,9,b,c,9,4,a,k,g,i,k,k,j,s,m,r,12,z,16,1f,1s,1v,2y,37,4v,7r";
  const COULEURS = [[1,.294,.243],[1,.561,.4],[.965,.804,.741],[.624,.839,.937],[.247,.69,1]];
  const SITES = ["Rakuten", "Cdiscount", "Wish", "Amazon"];

  const racine = document.documentElement, histoire = document.getElementById("histoire");
  const scene = document.querySelector(".scene"), toile = document.querySelector("canvas");
  const DEBUT = +histoire.dataset.debut, FIN = +histoire.dataset.fin; // scènes jouées sur cette page
  const etapes = [...document.querySelectorAll(".etape")];
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const gl = toile.getContext("webgl", { antialias: false, alpha: false });
  if (!gl) { racine.classList.add("simple"); return; }

  // Effectifs par site (4), note (5) et tranche de probabilité (64), en base 36
  const cases = DONNEES.split(",").map(x => x ? parseInt(x, 36) : 0), N = cases.reduce((x, y) => x + y, 0);
  const note = new Uint8Array(N), site = new Uint8Array(N), proba = new Float32Array(N), hasard = new Float32Array(N);
  let g = 12345; const alea = () => (g = (g * 16807) % 2147483647) / 2147483647;
  const place = Uint32Array.from({ length: N }, (_, i) => i);
  for (let i = N - 1; i > 0; i--) { const j = Math.floor(alea() * (i + 1)), x = place[i]; place[i] = place[j]; place[j] = x; }
  let rg = 0;
  cases.forEach((n, k) => { for (; n > 0; n--) {
    const i = place[rg++]; site[i] = k / 320 | 0; note[i] = (k % 320) / 64 | 0; proba[i] = (k % 64 + alea()) / 64; hasard[i] = alea();
  } });
  const parNote = [0,0,0,0,0], parSite = [0,0,0,0], somme = [0,0,0,0];
  for (let i = 0; i < N; i++) { parNote[note[i]]++; parSite[site[i]]++; somme[site[i]] += note[i] + 1; }
  const tri = Uint32Array.from({ length: N }, (_, i) => i).sort((a, b) => note[a] - note[b]);

  // ---- Shaders ----
  const VS = `attribute vec2 a, b; attribute vec3 col; attribute float h;
    uniform vec2 ecran, souris; uniform float t, temps, taille, flotte, dpr; varying vec3 c;
    void main() {
      float d = clamp(t * 1.55 - h * .55, 0., 1.); d = d * d * (3. - 2. * d);
      vec2 p = mix(a, b, d), v = b - a;
      p += vec2(-v.y, v.x) * sin(d * 3.14159) * .16 * (fract(h * 91.7) - .3);
      float q = h * 628.; p += flotte * vec2(sin(temps * .6 + q), cos(temps * .5 + q * 1.7));
      vec2 m = p - souris; float l = length(m) + .001;
      p += m / l * pow(max(0., 1. - l / 110.), 2.) * 70.;
      gl_Position = vec4(p.x / ecran.x * 2. - 1., 1. - p.y / ecran.y * 2., 0., 1.);
      gl_PointSize = max(1., taille * dpr); c = col;
    }`;
  const FS = `precision mediump float; varying vec3 c; uniform float rond;
    void main() { if (rond > .5 && length(gl_PointCoord - .5) > .5) discard; gl_FragColor = vec4(c, 1.); }`;
  const prog = gl.createProgram();
  for (const [type, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(prog, s);
  }
  gl.linkProgram(prog);
  if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) { racine.classList.add("simple"); return; }
  gl.useProgram(prog);
  const U = {}; for (const n of ["ecran","souris","t","temps","taille","flotte","dpr","rond"]) U[n] = gl.getUniformLocation(prog, n);
  const A = {}; for (const n of ["a","b","col","h"]) { A[n] = gl.getAttribLocation(prog, n); gl.enableVertexAttribArray(A[n]); }
  const tampon = (data, nom, taille) => {
    const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    if (nom) gl.vertexAttribPointer(A[nom], taille, gl.FLOAT, false, 0, 0); return b;
  };
  const col = new Float32Array(N * 3); for (let i = 0; i < N; i++) col.set(COULEURS[note[i]], i * 3);
  tampon(col, "col", 3); tampon(hasard, "h", 1);

  // ---- Repères ----
  const nf = new Intl.NumberFormat("fr-FR"), reperes = [];
  const repere = (e, gros, petit) => {
    const d = document.createElement("div"); d.className = "repere"; d.innerHTML = `<b>${gros}</b>${petit}`;
    scene.append(d); reperes.push({ e, d }); return d;
  };
  const rNotes = parNote.map((n, k) => repere(2, (k + 1) + " ★", nf.format(n)));
  const rSites = SITES.map((s, k) => repere(3, s, (somme[k] / parSite[k]).toFixed(1).replace(".", ",") + " sur 5"));
  const rProba = [repere(4, "Pas satisfait", "selon le modèle"), repere(4, "Satisfait", "selon le modèle")];
  const poser = (d, x, y) => { d.style.left = x + "px"; d.style.top = y + "px"; };

  // ---- Dispositions ----
  let L = 0, H = 0, dpr = 1, tampons = [], tailles = [];
  function disposer() {
    L = scene.clientWidth; H = scene.clientHeight; dpr = Math.min(devicePixelRatio || 1, 2);
    toile.width = L * dpr; toile.height = H * dpr; gl.viewport(0, 0, toile.width, toile.height);
    const etroit = L <= 820, m = Math.min(72, Math.max(20, L * .045));
    // Zone réservée au graphique
    const z = etroit ? { x: m, y: H * .47, l: L - 2 * m, h: H * .53 - 108 } : { x: L * .43, y: H * .14, l: L * .57 - m, h: H * .72 };
    const pos = [];

    { // 0. Le prénom, rempli de gauche à droite par note croissante
      const P = new Float32Array(N * 2), c = document.createElement("canvas"), x = c.getContext("2d", { willReadFrequently: true });
      const W = c.width = Math.round((L - 2 * m) * 2);
      const police = s => { x.font = `900 ${s}px "Mona Sans Variable"`; if ("fontStretch" in x) x.fontStretch = "expanded"; };
      police(200); let s = 200 * W / x.measureText("Daniela").width * .99;
      s = Math.min(s, H * .62 * 2);
      c.height = Math.ceil(s * 1.05); police(s); x.textBaseline = "alphabetic";
      x.fillText("Daniela", 0, s * .86);
      const px = x.getImageData(0, 0, W, c.height).data, pleins = [];
      for (let i = 3, k = 0; i < px.length; i += 4, k++) if (px[i] > 128) pleins.push(k);
      const haut = etroit ? H * .3 - c.height / 4 : Math.max(70, H * .4 - c.height / 4);
      const tirage = new Float64Array(N);
      for (let i = 0; i < N; i++) tirage[i] = pleins[Math.floor((i + alea()) / N * pleins.length)] ?? 0;
      const flou = k => (k % W) + (alea() - .5) * W * .16;
      const ordre = Array.from(tirage, k => [flou(k), k]).sort((a, b) => a[0] - b[0]);
      for (let j = 0; j < N; j++) {
        const i = tri[j], k = ordre[j][1];
        P[2*i] = m + ((k % W) + alea()) / 2; P[2*i+1] = haut + (Math.floor(k / W) + alea()) / 2;
      }
      pos.push(P); tailles[0] = etroit ? 1 : Math.max(1.3, Math.min(2.1, L / 800));
    }
    { // 1. Le désordre
      const P = new Float32Array(N * 2), cx = z.x + z.l / 2, cy = z.y + z.h / 2;
      for (let i = 0; i < N; i++) {
        const r = Math.pow(alea(), .62), a = alea() * 6.2832;
        P[2*i] = cx + Math.cos(a) * r * z.l * .56; P[2*i+1] = cy + Math.sin(a) * r * z.h * .62;
      }
      pos.push(P); tailles[1] = etroit ? 1.2 : 1.8;
    }
    { // 2. Une colonne par note, un point par avis
      const P = new Float32Array(N * 2), ec = z.l / 5, lc = ec * .84, bas = z.y + z.h, h = z.h - 8;
      const pas = Math.sqrt(lc * h / Math.max(...parNote)), nc = Math.floor(lc / pas), rang = [0,0,0,0,0];
      for (let i = 0; i < N; i++) {
        const k = note[i], r = rang[k]++;
        P[2*i] = z.x + k * ec + (ec - lc) / 2 + (r % nc + alea()) * pas; P[2*i+1] = bas - (Math.floor(r / nc) + alea()) * pas;
      }
      pos.push(P); tailles[2] = Math.max(1, pas * .8);
      rNotes.forEach((d, k) => poser(d, z.x + (k + .5) * ec, bas + 10));
    }
    { // 3. Un disque par site, surface proportionnelle au nombre d'avis, rouge au centre
      const P = new Float32Array(N * 2), lib = etroit ? 38 : 56, ch = z.h / 2, cl = z.l / 2;
      const rMax = Math.min(cl * .47, (ch - lib) / 2), pas = rMax / Math.sqrt(Math.max(...parSite)), rang = [0,0,0,0];
      for (let j = 0; j < N; j++) {
        const i = tri[j], k = site[i], n = rang[k]++, r = pas * Math.sqrt(n + .5), a = n * 2.399963;
        P[2*i] = z.x + (k % 2 + .5) * cl + Math.cos(a) * r + (alea() - .5) * pas; P[2*i+1] = z.y + Math.floor(k / 2) * ch + rMax + Math.sin(a) * r + (alea() - .5) * pas;
      }
      pos.push(P); tailles[3] = Math.max(1, pas * 1.35);
      rSites.forEach((d, k) => poser(d, z.x + (k % 2 + .5) * cl, z.y + Math.floor(k / 2) * ch + rMax + pas * Math.sqrt(parSite[k]) + 5));
    }
    { // 4. Position horizontale = probabilité prédite ; épaisseur = densité (échelle racine)
      const P = new Float32Array(N * 2), B = 48, dens = new Float32Array(B + 1), cy = z.y + z.h / 2;
      for (let i = 0; i < N; i++) dens[Math.min(B - 1, Math.floor(proba[i] * B))]++;
      const max = Math.sqrt(Math.max(...dens)), ep = k => Math.sqrt(dens[Math.max(0, Math.min(B - 1, k))]) / max;
      for (let i = 0; i < N; i++) {
        const u = proba[i] * B - .5, k = Math.floor(u), e = ep(k) + (ep(k + 1) - ep(k)) * (u - k);
        P[2*i] = z.x + (proba[i] + (alea() - .5) / 60) * z.l;
        P[2*i+1] = cy + (alea() + alea() - 1) * e * z.h * .47;
      }
      pos.push(P); tailles[4] = etroit ? 1.3 : 1.9;
      poser(rProba[0], z.x + z.l * .14, z.y + z.h + 6); poser(rProba[1], z.x + z.l * .86, z.y + z.h + 6);
    }
    tampons.forEach(b => gl.deleteBuffer(b)); tampons = pos.map(p => tampon(p));
  }

  // ---- Défilement et rendu ----
  const borne = v => Math.max(0, Math.min(1, v)), FLOTTE = [.5, 9, 0, 0, .6];
  let sx = -999, sy = -999, debut = 0, pret = false, actif = false, visible = true;
  addEventListener("pointermove", e => { if (e.pointerType === "mouse") { sx = e.clientX; sy = e.clientY; } });
  racine.addEventListener("pointerleave", () => { sx = sy = -999; });

  function image(ms) {
    actif = false; if (!pret) return;
    const r = histoire.getBoundingClientRect(), course = Math.max(1, r.height - H);
    const p = FIN > DEBUT ? DEBUT + borne(-r.top / course) * (FIN - DEBUT + .35) : DEBUT, e = Math.min(3, Math.floor(p));
    let a = e, b = e + 1, t = p >= 4 ? 1 : borne((p - e - .22) / .6);
    if (calme) t = t > .5 ? 1 : 0;
    const intro = calme || DEBUT ? 1 : borne((ms - debut) / 2400);
    if (intro < 1 && p < .2) { a = 1; b = 0; t = intro; }
    const mix = (tab) => tab[a] + (tab[b] - tab[a]) * t;
    gl.clearColor(.1804, .0235, .098, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.bindBuffer(gl.ARRAY_BUFFER, tampons[a]); gl.vertexAttribPointer(A.a, 2, gl.FLOAT, false, 0, 0);
    gl.bindBuffer(gl.ARRAY_BUFFER, tampons[b]); gl.vertexAttribPointer(A.b, 2, gl.FLOAT, false, 0, 0);
    const taille = mix(tailles);
    gl.uniform2f(U.ecran, L, H); gl.uniform2f(U.souris, calme ? -999 : sx, sy - scene.getBoundingClientRect().top);
    gl.uniform1f(U.t, t); gl.uniform1f(U.temps, calme ? 0 : ms / 1000); gl.uniform1f(U.dpr, dpr);
    gl.uniform1f(U.taille, taille); gl.uniform1f(U.rond, taille * dpr > 2.6 ? 1 : 0); gl.uniform1f(U.flotte, calme ? 0 : mix(FLOTTE));
    gl.drawArrays(gl.POINTS, 0, N);
    const voir = (el, k, demi) => {
      const ecart = k === 4 && p > 4 ? 0 : Math.abs(p - k), o = borne((demi - ecart) / .13);
      el.style.opacity = o; el.style.visibility = o ? "visible" : "hidden";
    };
    etapes.forEach(el => voir(el, +el.dataset.e, .48));
    reperes.forEach(({ e, d }) => voir(d, e, .3));
    if (visible && !calme) demander();
  }
  const demander = () => { if (!actif) { actif = true; requestAnimationFrame(image); } };
  addEventListener("scroll", demander, { passive: true });
  new IntersectionObserver(([x]) => { visible = x.isIntersecting; if (visible) demander(); }).observe(scene);
  let minuteur; addEventListener("resize", () => {
    clearTimeout(minuteur); minuteur = setTimeout(() => {
      if (scene.clientWidth !== L || Math.abs(scene.clientHeight - H) > 2) { disposer(); demander(); }
    }, 120);
  });
  toile.addEventListener("webglcontextlost", () => racine.classList.add("simple"));
  document.fonts.load('900 100px "Mona Sans Variable"', "Daniela").finally(() => { disposer(); pret = true; debut = performance.now(); demander(); });
})();
