# Recetas de código probadas (Remotion 4)

Probadas en un anuncio 9:16 de 32 s (6 escenas, celular y laptop con capturas reales de un sitio, voz y música de Studio Mark IA).

## remotion.config.ts (servidor sin GPU)
```ts
import { Config } from '@remotion/cli/config';
Config.setBrowserExecutable('/usr/bin/google-chrome'); // Chrome del sistema
Config.setChromiumOpenGlRenderer('swiftshader');
Config.setVideoImageFormat('jpeg');
Config.setConcurrency(1); // con 2+ pestañas salen cuadros alternos corruptos
```
Render: `npx remotion render src/index.ts <Id> "out/video.mp4" --codec=h264 --crf=18 --x264-preset=veryfast`.

## Fuentes locales sin @fontsource CSS
`npm i @fontsource/<familia>` solo para sacar los archivos: copia `node_modules/@fontsource/<familia>/files/<familia>-latin-800-normal.woff2` a `public/fonts/` e importa este módulo desde `Root.tsx`:
```ts
import { continueRender, delayRender, staticFile } from 'remotion';
const FONTS: [string, string, string, string][] = [
  ['Big Shoulders Display', 'big-shoulders-display-latin-800-normal', '800', 'normal'],
  ['Fraunces', 'fraunces-latin-400-italic', '400', 'italic'],
];
const h = delayRender('Cargando fuentes');
Promise.all(FONTS.map(([fam, file, weight, style]) =>
  new FontFace(fam, `url(${staticFile(`fonts/${file}.woff2`)}) format('woff2')`, { weight, style })
    .load().then((f) => document.fonts.add(f))))
  .then(() => continueRender(h))
  .catch((e) => { console.error(e); continueRender(h); });
```
El subconjunto `latin` trae acentos, ñ, ¿¡ y "…", pero no la flecha →: esa cae a la fuente de respaldo.

## Librería de movimiento mínima
```ts
export const easeOut = Easing.bezier(0.16, 1, 0.3, 1);
export const enter = (f: number, start: number, dur = 18) =>
  interpolate(f, [start, start + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeOut });
export const easeIn = Easing.bezier(0.7, 0, 0.84, 0);
// salida = 70 % de la entrada (18 → 13 cuadros), ease-in
export const exit = (f: number, start: number, dur = 13) =>
  interpolate(f, [start, start + dur], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeIn });
export const riseStyle = (p: number, dist = 60, blur = 10) => ({
  opacity: p,
  transform: `translateY(${(1 - p) * dist}px) scale(${0.94 + 0.06 * p})`,
  filter: p < 1 ? `blur(${(1 - p) * blur}px)` : undefined,
});
```
Título cinético: un `<span>` por palabra con `enter(frame, start + i * 3)`. Al cambiar de un texto a otro en el mismo lugar, la salida del primero debe **terminar** antes de que empiece el segundo (`exitAt = inicioSegundo − 14`), si no se enciman.

## Mockups
- **Celular**: caja `width` × `width*2.165`, `border-radius: width*0.14`, bisel negro de `width*0.028`, isla negra arriba, reflejo con `linear-gradient(120deg, rgba(255,255,255,.1), transparent 35%)`. Dentro, la tira de capturas con `translateY(-scrollY * anchoPantalla / anchoFuente)`.
- **Laptop**: pantalla 16:10 con bisel y una base más ancha (`margin: 0 -6%`) con degradado.
- Scroll con `interpolate` + ease-in-out; flotado con `Math.sin(frame / 22) * 8` (determinista).

## Cortinilla entre escenas
Un rectángulo del color de acento, `skewX(-12deg)`, que cruza de `translateX(110%)` a `-110%` en 14 cuadros centrados en el corte: tapa el cambio de escena exactamente en el cuadro del corte.

## Grano determinista
SVG `feTurbulence` con `seed = Math.floor(frame / 2) % 9`, `opacity: .09`, `mix-blend-mode: overlay`, más viñeta radial. Nada de `Math.random()`.
