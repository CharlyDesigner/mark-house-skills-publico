#!/usr/bin/env node
/**
 * Captura un sitio para usarlo como material de un video (celular y escritorio).
 *
 *   npm i puppeteer-core
 *   node capturar_sitio.mjs <url> <carpeta_salida> [--chrome=/ruta/a/chrome] [--gate="regex del botón de entrada"]
 *
 * Saca una captura por pantalla (desk-s00.png, desk-s01.png… y mob-s00.png…) en vez de
 * fullPage: la captura de página completa pierde las secciones con efecto de scroll
 * (pinned/sticky, revelados), que salen en negro. Después arma tiras con tira_scroll.py.
 * Antes recorre la página despacio para disparar imágenes perezosas y animaciones.
 * --gate hace clic en el botón de un aviso de edad o de cookies (por defecto busca
 * "sí, ya", "tengo 18", "soy mayor", "entrar", "aceptar").
 */
import fs from 'node:fs';
import puppeteer from 'puppeteer-core';

const [url, out = 'capturas'] = process.argv.slice(2).filter((a) => !a.startsWith('--'));
const opt = Object.fromEntries(process.argv.filter((a) => a.startsWith('--')).map((a) => a.slice(2).split('=')));
if (!url) {
  console.error('Uso: node capturar_sitio.mjs <url> <carpeta_salida> [--chrome=...] [--gate=regex]');
  process.exit(1);
}
const chrome =
  opt.chrome ||
  ['/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    'C:/Program Files/Google/Chrome/Application/chrome.exe'].find((p) => fs.existsSync(p));
const gate = new RegExp(opt.gate || 's[ií],?\\s*ya|tengo 18|soy mayor|^\\s*entrar|aceptar', 'i');
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
fs.mkdirSync(out, { recursive: true });

const browser = await puppeteer.launch({ executablePath: chrome, args: ['--no-sandbox', '--disable-dev-shm-usage', '--hide-scrollbars'] });

async function capturar(nombre, vp) {
  const page = await browser.newPage();
  await page.setViewport(vp);
  await page.goto(url, { waitUntil: 'networkidle2', timeout: 60000 });
  await wait(1500);
  const clic = await page.evaluate((src) => {
    const re = new RegExp(src, 'i');
    const b = [...document.querySelectorAll('button, a')].find((e) => re.test(e.textContent || ''));
    if (b) { b.click(); return b.textContent.trim(); }
    return null;
  }, gate.source);
  if (clic) console.log(`${nombre}: clic en "${clic}"`);
  await wait(1200);
  const alto = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < alto; y += vp.height / 2) { await page.evaluate((y) => window.scrollTo(0, y), y); await wait(350); }
  let i = 0;
  for (let y = 0; y < alto; y += vp.height, i++) {
    await page.evaluate((y) => window.scrollTo(0, y), y);
    await wait(700);
    await page.screenshot({ path: `${out}/${nombre}-s${String(i).padStart(2, '0')}.png` });
  }
  const tipo = await page.evaluate(() => {
    const h = document.querySelector('h1');
    return { cuerpo: getComputedStyle(document.body).fontFamily, titulo: h && getComputedStyle(h).fontFamily, color: getComputedStyle(document.body).color };
  });
  console.log(`${nombre}: ${i} capturas, alto ${alto}px`, JSON.stringify(tipo));
  await page.close();
}

await capturar('desk', { width: 1440, height: 900, deviceScaleFactor: 1 });
await capturar('mob', { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
await browser.close();
