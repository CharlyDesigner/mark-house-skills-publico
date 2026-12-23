#!/usr/bin/env python3
"""Junta varias páginas hechas con plantilla.html en UNA escena: comparten luz, piso, fondo y proceso final.

  python3 juntar.py escena.html a.html b.html c.html [--nombres Ana,Beto,Caro] [--titulo "Los tres"] [--separacion 2.1]

El primer personaje pone la luz, el fondo y el tono. La escena se revisa y graba igual que una página normal
(cuadros.mjs --tiempos, video.mjs). Cambia entradas, gestos y cámara en la sección DIRECTOR del HTML generado.
Cada actor: {slot, S, ptr, step, pose, saltar(), entra(alturaExtra), linea(segundo), voz(datos), en}.
"""
import argparse, re, sys

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("salida"); p.add_argument("paginas", nargs="+")
p.add_argument("--nombres"); p.add_argument("--titulo", default="Personajes en 3D"); p.add_argument("--separacion", type=float, default=2.1)
a = p.parse_args()
n = len(a.paginas)
nombres = a.nombres.split(",") if a.nombres else [f"Personaje {i + 1}" for i in range(n)]
if len(nombres) != n: sys.exit(f"Hay {n} páginas y {len(nombres)} nombres")

def cambia(s, viejo, nuevo, que, regex=False):
    c = len(re.findall(viejo, s)) if regex else s.count(viejo)
    if c < 1: sys.exit(f"No encontré {que}. ¿La página salió de plantilla.html? Busqué: {viejo[:70]}")
    return re.sub(viejo, lambda m: nuevo, s, count=1) if regex else s.replace(viejo, nuevo, 1)

def secciones(ruta):
    s = open(ruta, encoding="utf-8").read()
    k = [m.start() for m in re.finditer(r"/\* =+ \d\. ", s)]
    if len(k) != 8: sys.exit(f"{ruta}: esperaba las 8 secciones de plantilla.html y hay {len(k)}")
    k.append(s.rindex("})();"))
    return s, [s[k[i]:k[i + 1]] for i in range(8)]

base, B = secciones(a.paginas[0])
total = 7 * n
# --- luz y material compartidos: las esferas de oclusión de todos en un solo arreglo ---
luz = "".join(B[:3])
luz = cambia(luz, r"const NO=7,OCC=", f"const NO={total},OCCG=", "las esferas de oclusión")
luz = cambia(luz, "{value:OCC}", "{value:OCCG}", "el uniform de oclusión")
luz = cambia(luz, r"const sinMi=[^\n]*\n", "", "sinMi", True)
luz = cambia(luz, "function mat(par,o={})", "function matG(par,o={},des=0)", "mat()")
luz = cambia(luz, "s.uniforms.uSelf={value:o.self||OCC.map(()=>1)};", "{const sf=OCCG.map(()=>1);(o.self||[]).forEach((v,i)=>{if(des+i<NO)sf[des+i]=v});s.uniforms.uSelf={value:sf}}", "la máscara de esferas")
ancho = (n - 1) * a.separacion / 2 + 2.2                        # la sombra debe cubrir a todos
luz = cambia(luz, r"left:-[\d.]+,right:[\d.]+", f"left:-{ancho:.1f},right:{ancho:.1f}", "la cámara de la sombra", True)
luz = cambia(luz, r"mapSize\.set\(\d+,\d+\)", "mapSize.set(2048,2048)", "el tamaño de la sombra", True)

# --- cada personaje dentro de su función: mismas constantes, sin choques ---
def fabrica(i, ruta):
    _, S = secciones(ruta)
    return f"""function crear{i}(slot){{const scene=slot,OCC=OCCG.slice({7 * i},{7 * i + 7}),sinMi=(...q)=>OCC.map((_,i)=>q.includes(i)?0:1),mat=(p,o)=>matG(p,o,{7 * i}),uR={{aro:{{value:0}}}};
{''.join(S[3:6])}
return{{slot,S,ptr,step,pose,en:true,aro:()=>S.aro.x,saltar(){{if(!aire&&!quiere)quiere=.16}},linea(v){{cy=v}},voz(v){{voz=v}},entra(h=0){{cy=-1.15;jy=2.9+h;jv=0;aire=true;quiere=0}}}}}}
"""
fabs = "".join(fabrica(i, r) for i, r in enumerate(a.paginas))
if "voz=null" not in fabs: print("Aviso: ninguna página sabe hablar (plantilla anterior a la v1.19)")
fabs = "let voz=null;\n" + fabs                                 # las páginas viejas no tienen `voz` propia

# --- piso con un aro por personaje ---
fin = B[6]
colores = []
for r in a.paginas:
    m = re.search(r"outgoingLight\+=vec3\(([\d., ]+)\)\*\(g\*", secciones(r)[1][6]); colores.append(m.group(1) if m else "1.,.36,.16")
radio = re.search(r"\(r-([\d.]+)\)/", fin).group(1)
fin = cambia(fin, "aro:{value:0}}", f"ce:{{value:[...Array({n})].map(()=>new T.Vector4(0,0,0,1))}},co:{{value:[{','.join(f'V({c})' for c in colores)}]}}}}", "el uniform del aro")
fin = cambia(fin, "mat({", "matG({", "el material del piso")
fin = cambia(fin, r"\{self:\[[^\]]*\],", "{self:[...Array(%d)].flatMap(()=>[.75,.5,.5,.5,.5,1,1])," % n, "la máscara del piso", True)
fin = cambia(fin, "uniform float aro;", f"uniform vec4 ce[{n}];uniform vec3 co[{n}];", "el uniform del piso")
fin = cambia(fin, "PlaneGeometry(14,14)", "PlaneGeometry(22,22)", "el piso")
fin = cambia(fin, r"smoothstep\(2\.2,5\.2,length\(vW\.xz\)\)", f"smoothstep({ancho:.1f},{ancho + 4:.1f},length(vW.xz))", "el borde del piso", True)
i = fin.index("float r=length(vW.xz),k="); j = fin.index("}`}));", i)
fin = fin[:i] + f"for(int i=0;i<{n};i++){{float r=length(vW.xz-ce[i].xy),k=(r-{radio})/.013,g=exp(-k*k),h=exp(-abs(r-{radio})*7.);outgoingLight+=co[i]*ce[i].w*(g*(1.1+3.*ce[i].z)+h*(.02+.3*ce[i].z));}}" + fin[j:]
i = fin.index("let yaw=0,pit"); j = fin.index("function draw(){")
fin = fin[:i] + "const mc=new T.PerspectiveCamera(),sesgo=new T.Matrix4().set(.5,0,0,.5,0,.5,0,.5,0,0,.5,.5,0,0,0,1),K={yaw:0,pit:.05,ds:9,x:0,y:1.3,z:0};let extra=0;\n" + fin[j:]
i = fin.index("function draw(){"); j = fin.index("fondo.material.uniforms.gris.value=", i)
fin = fin[:i] + """function draw(){ACT.forEach((p,i)=>{p.slot.visible=p.en;if(p.en)p.pose();else for(let k=0;k<7;k++)OCCG[i*7+k].set(0,-9,0,.1);uR.ce.value[i].set(p.slot.position.x,p.slot.position.z,Math.max(0,p.aro()),p.en?1:0)});
const ficha=false,t=reloj,yaw=K.yaw+extra,c=Math.cos(K.pit);cam.fov=27;cam.position.set(K.x+Math.sin(yaw)*c*K.ds,K.y+Math.sin(K.pit)*K.ds,K.z+Math.cos(yaw)*c*K.ds);cam.lookAt(K.x,K.y,K.z);cam.updateProjectionMatrix();cam.updateMatrixWorld();
""" + fin[j:]
fin = cambia(fin, r"mc\.lookAt\([^)]*\)", "mc.lookAt(K.x,-K.y,K.z)", "la cámara del reflejo", True)

director = f"""
/* ================= DIRECTOR: un solo reloj mueve a todos  ← aquí se cambia todo ================= */
const NOMBRES={nombres!r},SEP={a.separacion},DUR=8;let reloj=0,hecho=0;
// 1) crear con el slot en el origen (el esqueleto se enlaza en coordenadas del mundo); 2) después colocar
const ACT=[{','.join(f'crear{i}' for i in range(n))}].map(f=>{{const g=new T.Group();scene.add(g);return f(g)}});
ACT.forEach((p,i)=>{{p.slot.position.x=(i-(ACT.length-1)/2)*SEP;p.slot.rotation.y=-p.slot.position.x*.06;p.entra(i*1.6)}});scene.updateMatrixWorld(true); // entradas a destiempo
function dirige(d){{                                                       // corre una vez por cuadro
const ancho=(ACT.length-1)*SEP+2.6;K.ds=Math.max(9,ancho/2/Math.tan(13.5*D)/Math.min(1.2,W/H));                  // que quepan todos a lo ancho
if(reloj>6&&!hecho){{hecho=1;ACT.forEach((p,i)=>setTimeout?p.saltar():0)}}}}
function avanza(s){{const c=Math.max(1,Math.round(s*60));for(let j=0;j<c;j++){{const d=s/c;reloj+=d;dirige(d);for(let k=0;k<4;k++)ACT.forEach(p=>{{if(p.en)p.step(d/4)}})}}}} // pasos de 1/240
medir();new ResizeObserver(()=>{{medir();draw()}}).observe(caja);
const saltan=()=>ACT.forEach(p=>p.saltar());
if(window.PRUEBA){{window.P3D={{avanzar:avanza,dibujar:draw,girar:(y,p)=>{{extra=y*D;if(p!=null)K.pit=p}},voz:(v,i=0)=>ACT[i].voz(v),saltar:saltan,ACT,K}};return}}
document.getElementById('saludar').onclick=()=>ACT.forEach((p,i)=>p.linea(-.12*i));document.getElementById('saltar').onclick=saltan;
let jala=0,px=0;caja.addEventListener('pointerdown',e=>{{jala=1;px=e.clientX}});addEventListener('pointerup',()=>jala=0);addEventListener('pointermove',e=>{{if(jala){{extra-=(e.clientX-px)*.008;px=e.clientX}}}});
let ult=performance.now();(function bucle(n){{requestAnimationFrame(bucle);if(document.hidden){{ult=n;return}}const d=cl((n-ult)/1000,0,.05);ult=n;if(!jala)extra*=Math.exp(-d*1.6);if(d>0)avanza(d);draw()}})(ult);
"""
director = director.replace("ACT.forEach((p,i)=>setTimeout?p.saltar():0)", "saltan()")
cab = base[:base.index("/* =", base.index("(()=>{"))]
cab = re.sub(r"<title>.*?</title>", lambda m: f"<title>{a.titulo}</title>", cab)
cab = re.sub(r'aria-label="[^"]*"', lambda m: f'aria-label="{", ".join(nombres)} en 3D"', cab)
cab = re.sub(r'<button id="(?!saludar|saltar)[^>]*>.*?</button>', "", cab)
open(a.salida, "w", encoding="utf-8").write(cab + luz + fabs + fin + director + "})();\n</script></body></html>\n")
print(f"{a.salida}: {n} personajes, {total} esferas de oclusión. Revisa con cuadros.mjs --tiempos 1,3,6.4")
