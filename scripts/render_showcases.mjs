/**
 * Renderiza las tarjetas showcase del perfil a WebP 2x.
 *
 * Fuentes reales en scripts/showcases/sources/.
 * Lycos es un mockup de chat (no hay captura pública).
 *
 *   NODE_PATH=.../node_modules node scripts/render_showcases.mjs
 */
import { createRequire } from "node:module";
import { writeFileSync, mkdirSync, existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

function loadPlaywright() {
  try {
    return createRequire(import.meta.url)("playwright");
  } catch {
    const roots = [
      "/home/ubuntu/.npm/_npx/e41f203b7505f1fb/node_modules/playwright/package.json",
      "/tmp/pw-profile/node_modules/playwright/package.json",
    ];
    for (const pkg of roots) {
      if (existsSync(pkg)) return createRequire(pkg)("playwright");
    }
    throw new Error("Instala playwright para renderizar las tarjetas.");
  }
}
const { chromium } = loadPlaywright();

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const sources = resolve(root, "scripts/showcases/sources");
const font = resolve(root, "scripts/showcases/fonts/PlusJakartaSans.ttf");
const outDir = resolve(root, "assets/showcases");
const manifestPath = resolve(root, "scripts/showcase_manifest.json");
const tmp = "/tmp/showcase-render";
mkdirSync(outDir, { recursive: true });
mkdirSync(tmp, { recursive: true });

if (!existsSync(font)) {
  mkdirSync(dirname(font), { recursive: true });
  const fontUrl = "https://github.com/google/fonts/raw/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf";
  const response = await fetch(fontUrl);
  if (!response.ok) throw new Error("No se pudo descargar Plus Jakarta Sans");
  writeFileSync(font, Buffer.from(await response.arrayBuffer()));
}

const file = (name) => `file://${sources}/${name}`;

const CARDS = [
  {
    slug: "medicore",
    href: "https://demo.medicore-app.workers.dev/",
    kicker: "Producto insignia",
    title: "MediCore",
    desc: "Historia clínica, agenda y facturación, con conciliación bancaria en producción.",
    meta: "WhatsApp · Bancamiga · BNC · Bancaribe",
    cta: "Explorar demo ↗",
    alt: "MediCore, SaaS clínico de NewApps con agenda, facturación y conciliación bancaria",
    chrome: "demo.medicore-app.workers.dev",
    live: true,
    shot: { light: "medicore-light.jpg", dark: "medicore-dark.jpg" },
    focus: "left top",
  },
  {
    slug: "fundora",
    href: "https://github.com/NewtonSupreme/fundora",
    kicker: "Cardano",
    title: "Fundora",
    desc: "Cuotas sin interés en Cardano. El comercio cobra al instante y el pool financia la compra.",
    meta: "TypeScript · Aiken · DeFi",
    cta: "Ver repositorio ↗",
    alt: "Fundora, cuotas sin interés en Cardano con líneas de crédito y wallet",
    chrome: "Preprod · modo demo",
    shot: { light: "fundora.jpg", dark: "fundora.jpg" },
    focus: "left top",
  },
  {
    slug: "lycos",
    href: "https://github.com/NewtonSupreme/lycos-team-whatsapp-bot",
    kicker: "WhatsApp",
    title: "Lycos Team Bot",
    desc: "Bot del taller automotriz. Confirma citas y avisa cuando el vehículo está listo.",
    meta: "TypeScript · Next.js · Gemini",
    cta: "Ver repositorio ↗",
    alt: "Lycos Team Bot, chat de WhatsApp para citas del taller automotriz",
    chrome: "WhatsApp · Lycos Team",
    mock: "whatsapp",
  },
  {
    slug: "reconocimiento",
    href: "https://github.com/NewtonSupreme/Reconocimiento-Facial",
    kicker: "Visión",
    title: "Reconocimiento facial",
    desc: "Identificación sobre imagen y video, con el recuadro de detección en verde.",
    meta: "Python · OpenCV · IA",
    cta: "Ver repositorio ↗",
    alt: "Reconocimiento facial con recuadro de detección sobre una persona",
    chrome: "Analizando perfil",
    shot: { light: "reconocimiento.jpg", dark: "reconocimiento.jpg" },
    focus: "center 20%",
  },
  {
    slug: "smarttech",
    href: "https://github.com/NewtonSupreme/SmartTech-Panel",
    kicker: "Operaciones",
    title: "SmartTech Panel",
    desc: "Panel para inventario, precios y la operación diaria del comercio.",
    meta: "PHP · MySQL · Panel",
    cta: "Ver repositorio ↗",
    alt: "SmartTech Panel, tablero administrativo de productos e inventario",
    chrome: "Panel de control",
    shot: { light: "smarttech.jpg", dark: "smarttech.jpg" },
    focus: "left top",
  },
  {
    slug: "portafolio",
    href: "https://leandro-marquez.netlify.app/",
    kicker: "Marca",
    title: "Portafolio V2",
    desc: "Sitio personal en producción, con proyectos, experiencia y contacto directo.",
    meta: "HTML · CSS · JavaScript",
    cta: "Abrir portafolio ↗",
    alt: "Portafolio V2 de Leandro Márquez, sitio personal en producción",
    chrome: "leandro-marquez.netlify.app",
    shot: { light: "portfolio.jpg", dark: "portfolio.jpg" },
    focus: "center center",
  },
  {
    slug: "scraper",
    href: "https://github.com/NewtonSupreme/Web-Scraper-Python",
    kicker: "Datos",
    title: "Web Scraper",
    desc: "Extractor de blogs y catálogos, con tabla de precios y exportación a CSV.",
    meta: "Python · Tkinter · Datos",
    cta: "Ver repositorio ↗",
    alt: "Web Scraper en Python con tabla de libros, precios y exportación a CSV",
    chrome: "Scraper de libros",
    shot: { light: "scraper.jpg", dark: "scraper.jpg" },
    focus: "left top",
  },
];

function whatsapp(mode) {
  const dark = mode === "dark";
  const bg = dark ? "#0c1612" : "#efe7de";
  const head = dark ? "#10261c" : "#f7f5f3";
  const name = dark ? "#f4fbf7" : "#111b21";
  const status = dark ? "#4ade80" : "#047857";
  const incoming = dark ? "#16281f" : "#ffffff";
  const incomingText = dark ? "#f4fbf7" : "#111b21";
  const outgoing = dark ? "#0e6b4c" : "#d9fdd3";
  const outgoingText = dark ? "#f4fbf7" : "#111b21";
  const time = dark ? "rgba(244,251,247,0.72)" : "rgba(17,27,33,0.62)";
  const inputBg = dark ? "#10261c" : "#ffffff";
  const inputText = dark ? "#9ec9b6" : "#667781";
  const pattern = dark
    ? "radial-gradient(rgba(52,211,153,0.08) 1.1px, transparent 1.2px)"
    : "radial-gradient(rgba(4,120,87,0.10) 1.1px, transparent 1.2px)";
  const messages = [
    ["in", "¿Cupo hoy para cambio de aceite del Corolla?", "10:14"],
    ["out", "Sí. Hoy 4:30 pm o mañana 9:00 am. Incluye filtro.", "10:14"],
    ["in", "Hoy a las 4:30, por favor.", "10:15"],
    ["out", "Cita confirmada. Te aviso cuando esté listo.", "10:15"],
  ];
  const bubbles = messages
    .map(([side, text, clock]) => {
      const mine = side === "out";
      return `<div class="bubble ${mine ? "out" : "in"}">
        <p>${text}</p>
        <span>${clock}${mine ? `<i>✓</i>` : ""}</span>
      </div>`;
    })
    .join("");
  return `<div class="wa" style="--bg:${bg};--head:${head};--name:${name};--status:${status};--in:${incoming};--intext:${incomingText};--out:${outgoing};--outtext:${outgoingText};--time:${time};--input:${inputBg};--ph:${inputText};--pattern:${pattern}">
    <header>
      <div class="avatar">LT</div>
      <div>
        <strong>Lycos Team</strong>
        <em>en línea · taller</em>
      </div>
    </header>
    <div class="thread">${bubbles}</div>
    <footer>
      <div class="field">Escribe un mensaje</div>
      <div class="send">➤</div>
    </footer>
  </div>`;
}

function screen(card, mode) {
  if (card.mock === "whatsapp") return whatsapp(mode);
  const src = file(card.shot[mode]);
  const fit = card.fit || "cover";
  return `<img class="shot" alt="" src="${src}" style="object-fit:${fit};object-position:${card.focus}"/>`;
}

function cardHTML(card, mode) {
  const live = card.live
    ? `<span class="live"><i></i>En vivo</span>`
    : "";
  return `<article class="card ${mode}">
    <div class="glow"></div>
    <div class="grid"></div>
    <div class="frame">
      <div class="chrome">
        <span class="dots"><b></b><b></b><b></b></span>
        <span class="url">${card.chrome}</span>
        ${live}
      </div>
      <div class="stage">${screen(card, mode)}</div>
    </div>
    <p class="kicker">${card.kicker}</p>
    <h2>${card.title}</h2>
    <p class="desc">${card.desc}</p>
    <p class="meta">${card.meta}</p>
    <div class="cta">${card.cta}</div>
  </article>`;
}

const css = `
@font-face {
  font-family: "Plus Jakarta Sans";
  src: url("file://${font}") format("truetype");
  font-weight: 100 900;
  font-style: normal;
}
* { box-sizing: border-box; }
html, body { margin: 0; background: transparent; }
body { font-family: "Plus Jakarta Sans", "Segoe UI", sans-serif; }
.card {
  position: relative;
  width: 760px;
  padding: 30px 30px 32px;
  border-radius: 32px;
  overflow: hidden;
}
.card.dark {
  color: #f4fbf7;
  background:
    radial-gradient(820px 380px at 108% -8%, rgba(16,185,129,0.34), transparent 58%),
    radial-gradient(640px 360px at -12% 112%, rgba(74,222,128,0.14), transparent 52%),
    linear-gradient(180deg, #0c1a14 0%, #050a08 72%);
  box-shadow: inset 0 1px 0 rgba(187,247,208,0.22), inset 0 0 0 1.5px rgba(52,211,153,0.28);
}
.card.light {
  color: #052e22;
  background:
    radial-gradient(780px 360px at 108% -12%, rgba(16,185,129,0.22), transparent 56%),
    radial-gradient(560px 320px at -8% 118%, rgba(5,150,105,0.12), transparent 50%),
    linear-gradient(180deg, #ffffff 0%, #f2fbf7 100%);
  box-shadow: inset 0 1px 0 #ffffff, inset 0 0 0 1.5px rgba(4,120,87,0.16);
}
.glow, .grid { position: absolute; inset: 0; pointer-events: none; }
.grid {
  background-image:
    linear-gradient(rgba(16,185,129,0.13) 1px, transparent 1px),
    linear-gradient(90deg, rgba(16,185,129,0.13) 1px, transparent 1px);
  background-size: 32px 32px;
  mask-image: radial-gradient(120% 80% at 80% 0%, #000 10%, transparent 70%);
}
.frame {
  position: relative;
  border-radius: 22px;
  overflow: hidden;
  box-shadow: 0 18px 40px rgba(0,0,0,0.28), 0 0 0 1px rgba(16,185,129,0.35);
}
.dark .frame { background: #07110d; box-shadow: 0 22px 44px rgba(0,0,0,0.45), 0 0 0 1px rgba(52,211,153,0.42), 0 0 48px rgba(16,185,129,0.16); }
.light .frame { background: #ffffff; }
.chrome {
  height: 54px;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 16px;
}
.dark .chrome { background: #0e1c16; color: #d7efe4; }
.light .chrome { background: #f4fbf7; color: #1d5c45; border-bottom: 1px solid #d7f3e6; }
.dots { display: flex; gap: 7px; }
.dots b { width: 12px; height: 12px; border-radius: 50%; display: block; }
.dots b:nth-child(1) { background: #fb7185; }
.dots b:nth-child(2) { background: #fbbf24; }
.dots b:nth-child(3) { background: #34d399; }
.url {
  flex: 1;
  text-align: center;
  font-size: 20px;
  font-weight: 600;
  letter-spacing: -0.01em;
}
.live {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 700;
  color: #047857;
  background: #d1fae5;
  border-radius: 999px;
  padding: 6px 12px 6px 10px;
}
.dark .live { color: #052e22; background: #4ade80; }
.live i { width: 9px; height: 9px; border-radius: 50%; background: #047857; display: block; }
.dark .live i { background: #052e22; }
.stage { height: 438px; background: #07110d; }
.light .stage { background: #e7f6ef; }
.shot { width: 100%; height: 100%; object-fit: cover; display: block; }
.kicker {
  position: relative;
  margin: 26px 4px 0;
  font-size: 26px;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: #047857;
}
.dark .kicker { color: #4ade80; }
h2 {
  position: relative;
  margin: 8px 4px 0;
  font-size: 52px;
  line-height: 1.05;
  letter-spacing: -0.03em;
  font-weight: 750;
}
.desc {
  position: relative;
  margin: 12px 4px 0;
  font-size: 28px;
  line-height: 1.32;
  font-weight: 500;
  max-width: 680px;
}
.dark .desc { color: #d5eee3; }
.light .desc { color: #1d5c45; }
.meta {
  position: relative;
  margin: 16px 4px 0;
  font-size: 24px;
  font-weight: 700;
}
.dark .meta { color: #a7f3d0; }
.light .meta { color: #047857; }
.cta {
  position: relative;
  margin: 20px 4px 0;
  height: 78px;
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30px;
  font-weight: 750;
  letter-spacing: -0.02em;
}
.dark .cta {
  background: linear-gradient(180deg, #4ade80 0%, #22c55e 100%);
  color: #052e22;
  box-shadow: 0 10px 24px rgba(16,185,129,0.28), inset 0 1px 0 rgba(255,255,255,0.45);
}
.light .cta {
  background: linear-gradient(180deg, #059669 0%, #047857 100%);
  color: #ffffff;
  box-shadow: 0 10px 24px rgba(4,120,87,0.22), inset 0 1px 0 rgba(255,255,255,0.28);
}
.wa { height: 100%; display: flex; flex-direction: column; background: var(--bg); background-image: var(--pattern); background-size: 14px 14px; }
.wa header { height: 68px; display: flex; align-items: center; gap: 14px; padding: 0 16px; background: var(--head); }
.avatar {
  width: 52px; height: 52px; border-radius: 50%;
  display: grid; place-items: center;
  background: linear-gradient(160deg, #4ade80, #047857);
  color: #052e22; font-weight: 800; font-size: 20px;
}
.wa header strong { display: block; font-size: 24px; color: var(--name); letter-spacing: -0.02em; }
.wa header em { display: block; margin-top: 2px; font-style: normal; font-size: 18px; font-weight: 650; color: var(--status); }
.thread { flex: 1; display: flex; flex-direction: column; justify-content: center; gap: 8px; padding: 10px 14px 6px; }
.bubble { max-width: 92%; border-radius: 16px; padding: 10px 14px 6px; }
.bubble.in { align-self: flex-start; background: var(--in); color: var(--intext); border-top-left-radius: 5px; }
.bubble.out { align-self: flex-end; background: var(--out); color: var(--outtext); border-top-right-radius: 5px; }
.bubble p { margin: 0; font-size: 22px; line-height: 1.25; font-weight: 600; }
.bubble span { display: flex; justify-content: flex-end; align-items: center; gap: 4px; margin-top: 4px; font-size: 16px; font-weight: 650; color: var(--time); }
.bubble i { font-style: normal; color: #4ade80; font-weight: 800; }
.wa footer { height: 62px; display: flex; align-items: center; gap: 10px; padding: 0 12px 10px; }
.field {
  flex: 1; height: 50px; border-radius: 999px; background: var(--input);
  display: flex; align-items: center; padding: 0 18px;
  font-size: 20px; color: var(--ph); font-weight: 560;
}
.send {
  width: 50px; height: 50px; border-radius: 50%;
  display: grid; place-items: center;
  background: #22c55e; color: #052e22; font-size: 20px; font-weight: 800;
}
`;

function pageFor(card, mode) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${cardHTML(card, mode)}</body></html>`;
}

function toWebp(png, webp) {
  const code = `
from PIL import Image
im = Image.open(${JSON.stringify(png)}).convert("RGBA")
im.save(${JSON.stringify(webp)}, "WEBP", quality=88, method=6, exact=True)
print(im.size[0], im.size[1])
`;
  const run = spawnSync("python3", ["-c", code], { encoding: "utf-8" });
  if (run.status !== 0) throw new Error(run.stderr || "webp failed");
  const [w, h] = run.stdout.trim().split(/\s+/).map(Number);
  return { w, h };
}

const browser = await chromium.launch({
  channel: "chrome",
  headless: true,
  args: ["--allow-file-access-from-files"],
});
const page = await browser.newPage({
  viewport: { width: 900, height: 1400 },
  deviceScaleFactor: 2,
});
const only = process.argv[2];
const selected = only ? CARDS.filter((card) => card.slug === only) : CARDS;
if (only && selected.length === 0) throw new Error(`Tarjeta desconocida: ${only}`);
const manifest = !only && false ? {} : only && existsSync(manifestPath) ? JSON.parse(readFileSync(manifestPath, "utf8")) : {};

for (const card of selected) {
  for (const mode of ["dark", "light"]) {
    const htmlPath = `${tmp}/${card.slug}-${mode}.html`;
    writeFileSync(htmlPath, pageFor(card, mode));
    await page.goto(`file://${htmlPath}`, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(120);
    const png = `${tmp}/${card.slug}-${mode}.png`;
    await page.locator(".card").screenshot({ path: png, omitBackground: true });
    const webp = resolve(outDir, `${card.slug}-${mode}.webp`);
    const size = toWebp(png, webp);
    const cssW = size.w / 2;
    const cssH = size.h / 2;
    if (!manifest[card.slug]) {
      manifest[card.slug] = {
        href: card.href,
        alt: card.alt,
        width: cssW,
        height: cssH,
      };
    }
    console.log(`${card.slug}-${mode} ${size.w}x${size.h} css ${cssW}x${cssH}`);
  }
}
await browser.close();
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
console.log("manifest", manifestPath);
