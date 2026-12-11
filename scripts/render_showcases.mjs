/**
 * Tarjetas de proyecto del perfil, a WebP 2x.
 *
 * Cada captura se muestra en su proporción natural (sin recorte ni estirado).
 * Lycos Team Bot es un iPhone con la interfaz de WhatsApp en iOS.
 *
 *   NODE_PATH=/tmp/pw-profile/node_modules node scripts/render_showcases.mjs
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
      "/tmp/pw-profile/node_modules/playwright/package.json",
      "/home/ubuntu/.npm/_npx/e41f203b7505f1fb/node_modules/playwright/package.json",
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
const outDir = resolve(root, "assets/showcases");
const manifestPath = resolve(root, "scripts/showcase_manifest.json");
const tmp = "/tmp/showcase-render";
mkdirSync(outDir, { recursive: true });
mkdirSync(tmp, { recursive: true });

const file = (name) => `file://${sources}/${name}`;
const font = (name) => `file:///usr/share/fonts/truetype/macos/${name}`;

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
    frame: "browser",
    shot: { light: "medicore-light.jpg", dark: "medicore-dark.jpg" },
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
    frame: "browser",
    shot: { light: "fundora.jpg", dark: "fundora.jpg" },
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
    frame: "iphone",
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
    frame: "display",
    shot: { light: "reconocimiento.jpg", dark: "reconocimiento.jpg" },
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
    frame: "browser",
    shot: { light: "smarttech.jpg", dark: "smarttech.jpg" },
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
    frame: "browser",
    shot: { light: "portfolio.jpg", dark: "portfolio.jpg" },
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
    frame: "display",
    shot: { light: "scraper.jpg", dark: "scraper.jpg" },
  },
];

function icon(name) {
  const common = `fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"`;
  if (name === "chevron") {
    return `<svg viewBox="0 0 14 26" width="15" height="28" aria-hidden="true"><path ${common} stroke-width="2.6" d="M11.5 1.5 2.5 13l9 11.5"/></svg>`;
  }
  if (name === "video") {
    return `<svg viewBox="0 0 28 20" width="32" height="23" aria-hidden="true"><rect ${common} x="1.2" y="2.2" width="16.5" height="15.6" rx="3"/><path ${common} d="M17.7 7.2 26 4.2v11.6l-8.3-3"/></svg>`;
  }
  if (name === "phone") {
    return `<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><path ${common} d="M6.1 3.6h2.2l1.2 3-1.7 1a12.2 12.2 0 0 0 5.6 5.6l1-1.7 3 1.2v2.2c0 .8-.6 1.5-1.4 1.6C9.4 17.4 6.6 14.6 5.5 8.2c-.1-.8.4-1.6 1.2-1.6h-.6"/></svg>`;
  }
  if (name === "plus") {
    return `<svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><path ${common} stroke-width="2.15" d="M12 4.2v15.6M4.2 12h15.6"/></svg>`;
  }
  if (name === "sticker") {
    return `<svg viewBox="0 0 24 24" width="26" height="26" aria-hidden="true"><rect ${common} x="2.2" y="2.2" width="19.6" height="19.6" rx="6"/><circle cx="9" cy="10" r="1.15" fill="currentColor"/><circle cx="15" cy="10" r="1.15" fill="currentColor"/><path ${common} d="M8.2 14.4c1.1 1.5 6.5 1.5 7.6 0"/></svg>`;
  }
  if (name === "camera") {
    return `<svg viewBox="0 0 26 22" width="28" height="24" aria-hidden="true"><path ${common} d="M8.2 4.4 9.7 2.4h6.6l1.5 2h4a2 2 0 0 1 2 2v10.2a2 2 0 0 1-2 2H4.2a2 2 0 0 1-2-2V6.4a2 2 0 0 1 2-2h4z"/><circle ${common} cx="13" cy="11.6" r="3.7"/></svg>`;
  }
  if (name === "mic") {
    return `<svg viewBox="0 0 18 26" width="20" height="28" aria-hidden="true"><rect ${common} x="4.6" y="1.4" width="8.8" height="13.2" rx="4.4"/><path ${common} d="M2.6 12.2a6.4 6.4 0 0 0 12.8 0M9 18.6V23.2M5.4 23.2h7.2"/></svg>`;
  }
  if (name === "checks") {
    return `<svg viewBox="0 0 18 11" width="18" height="11" aria-hidden="true"><path d="M1 5.6 4.1 8.9 9.1 2.2" fill="none" stroke="#53BDEB" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/><path d="M6.3 5.6 9.4 8.9 16.6 1.5" fill="none" stroke="#53BDEB" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
  }
  return `<svg viewBox="0 0 12 14" width="11" height="13" aria-hidden="true"><rect ${common} x="2.2" y="6" width="7.6" height="6.4" rx="1.4"/><path ${common} d="M4 6V4.4a2 2 0 0 1 4 0V6"/></svg>`;
}

function wallpaper(dark) {
  const ink = dark ? "rgba(233,237,239,0.09)" : "rgba(17,27,33,0.11)";
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220" viewBox="0 0 220 220">
    <g fill="none" stroke="${ink}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <rect x="18" y="16" width="30" height="20" rx="7"/>
      <path d="M26 36l-5 7 9-4"/>
      <circle cx="92" cy="28" r="9"/>
      <path d="M88 28h8M92 24v8"/>
      <path d="M150 18c6 0 10 4 10 9 0 8-10 14-10 14s-10-6-10-14c0-5 4-9 10-9z"/>
      <rect x="186" y="22" width="18" height="14" rx="3"/>
      <circle cx="195" cy="29" r="3"/>
      <path d="M24 92h22M24 100h14"/>
      <circle cx="78" cy="96" r="11"/>
      <path d="M74 96h8M78 92v8" stroke-width="1.3"/>
      <path d="M132 78v28M124 92h16"/>
      <rect x="168" y="84" width="28" height="18" rx="9"/>
      <path d="M22 150c8-8 16-8 24 0 8 8 16 8 24 0"/>
      <circle cx="104" cy="158" r="8"/>
      <path d="M100 158h8M104 154v8" stroke-width="1.2"/>
      <path d="M148 146h24l-4 16h-16z"/>
      <path d="M156 162v8M168 162v8"/>
      <rect x="188" y="148" width="16" height="22" rx="4"/>
      <path d="M40 190h18M34 198h30"/>
      <circle cx="112" cy="196" r="7"/>
      <path d="M160 188c10 0 14 8 8 14-8 8-16 4-16-2 0-6 4-12 8-12z"/>
    </g>
  </svg>`;
  return `url('data:image/svg+xml,${encodeURIComponent(svg)}')`;
}

function whatsapp(mode) {
  const dark = mode === "dark";
  const messages = [
    ["in", "Equipo, ¿cómo va el turno de la tarde?", "11:38 a. m."],
    ["out", "3 citas activas. El Corolla ya tiene aceite y filtro. Falta la revisión.", "11:39 a. m."],
    ["in", "Cuando terminen, avisa al cliente y cierra la tarea.", "11:39 a. m."],
    ["out", "Listo. Te confirmo aquí cuando el vehículo quede entregado.", "11:40 a. m."],
  ];
  const bubbles = messages
    .map(([side, text, clock]) => {
      const mine = side === "out";
      return `<div class="bubble ${mine ? "out" : "in"}">
        <p>${text}</p>
        <span class="meta">${clock}${mine ? icon("checks") : ""}</span>
        <svg class="tail" viewBox="0 0 16 20" width="14" height="18" aria-hidden="true">
          <path d="${mine
            ? "M0 0h7c4 1 7 5 8 9 1 5 .2 9-1 11-3-3-6-6-8-8C3.2 9 1 5 0 2V0z"
            : "M16 0H9C5 1 2 5 1 9 0 14 .8 18 2 20c3-3 6-6 8-8 2.8-3 5-7 6-10V0z"}"/>
        </svg>
      </div>`;
    })
    .join("");
  return `<div class="phone ${mode}">
    <span class="btn action"></span>
    <span class="btn vol up"></span>
    <span class="btn vol down"></span>
    <span class="btn power"></span>
    <div class="screen">
      <div class="top">
        <div class="status">
          <span class="clock">11:42</span>
          <span class="island"><i></i></span>
          <span class="sys">
            <span class="bars"><i></i><i></i><i></i><i></i></span>
            <span class="gen">5G</span>
            <span class="bat"><b></b></span>
          </span>
        </div>
        <header class="nav">
          <div class="back">${icon("chevron")}<span class="badge">2</span></div>
          <div class="avatar" aria-hidden="true"><span>LT</span></div>
          <div class="who">
            <strong>Lycos Team Bot</strong>
            <em>en línea</em>
          </div>
          <div class="actions">${icon("video")}${icon("phone")}</div>
        </header>
      </div>
      <div class="chat" style="background-image:${wallpaper(dark)}">
        <div class="day"><span>Hoy</span></div>
        ${bubbles}
      </div>
      <footer class="composer">
        <div class="row">
          <span class="plus">${icon("plus")}</span>
          <div class="pill">
            ${icon("sticker")}
            <span class="placeholder">Mensaje</span>
            ${icon("camera")}
          </div>
          <span class="mic">${icon("mic")}</span>
        </div>
        <div class="home"><i></i></div>
      </footer>
    </div>
  </div>`;
}

function screenOf(card, mode) {
  if (card.frame === "iphone") return whatsapp(mode);
  const src = file(card.shot[mode]);
  if (card.frame === "display") {
    return `<div class="device display"><img class="shot" alt="" src="${src}" /></div>`;
  }
  const live = card.live ? `<span class="live"><i></i>En vivo</span>` : "";
  return `<div class="device browser">
    <div class="chrome">
      <span class="dots"><b></b><b></b><b></b></span>
      <span class="url">${icon("lock")}<span>${card.chrome}</span></span>
      <span class="aside">${live}</span>
    </div>
    <img class="shot" alt="" src="${src}" />
  </div>`;
}

function cardHTML(card, mode) {
  return `<article class="card ${mode}">
    <p class="kicker">${card.kicker}</p>
    <h2>${card.title}</h2>
    <p class="desc">${card.desc}</p>
    <p class="meta">${card.meta}</p>
    ${screenOf(card, mode)}
    <div class="cta">${card.cta}</div>
  </article>`;
}

const css = `
@font-face { font-family: Inter; src: url("${font("Inter-Regular.ttf")}") format("truetype"); font-weight: 400; }
@font-face { font-family: Inter; src: url("${font("Inter-Medium.ttf")}") format("truetype"); font-weight: 500; }
@font-face { font-family: Inter; src: url("${font("Inter-SemiBold.ttf")}") format("truetype"); font-weight: 600; }
@font-face { font-family: Inter; src: url("${font("Inter-Bold.ttf")}") format("truetype"); font-weight: 700; }
* { box-sizing: border-box; }
html, body { margin: 0; background: transparent; }
body { font-family: Inter, "Segoe UI", "Helvetica Neue", Arial, sans-serif; -webkit-font-smoothing: antialiased; }
.card {
  position: relative;
  width: 760px;
  padding: 28px 18px 16px;
  border-radius: 26px;
  overflow: hidden;
}
.card::before {
  content: "";
  position: absolute;
  left: 0; right: 0; top: 0;
  height: 6px;
  background: #ACE524;
}
.card.light { background: #FFFFFF; color: #000000; box-shadow: inset 0 0 0 2.5px #000000; }
.card.dark { background: #0A0A0A; color: #FFFFFF; box-shadow: inset 0 0 0 2.5px #3A3A3A; }
.kicker {
  display: inline-flex;
  margin: 0;
  background: #ACE524;
  color: #000000;
  font-size: 18px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  padding: 8px 14px;
  border-radius: 999px;
}
h2 {
  margin: 14px 2px 0;
  font-size: 48px;
  line-height: 1.02;
  letter-spacing: -0.045em;
  font-weight: 700;
}
.desc {
  margin: 10px 2px 0;
  max-width: 700px;
  font-size: 26px;
  line-height: 1.32;
  font-weight: 500;
}
.light .desc { color: #3A3A3A; }
.dark .desc { color: #D4D4D4; }
.meta {
  margin: 12px 2px 16px;
  font-size: 20px;
  font-weight: 700;
  letter-spacing: -0.01em;
}
.light .meta { color: #000000; }
.dark .meta { color: #ACE524; }
.cta {
  height: 62px;
  border-radius: 16px;
  background: #ACE524;
  color: #000000;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.03em;
}

.device { border-radius: 18px; overflow: hidden; margin: 0 0 16px; }
.device.browser { background: #141416; box-shadow: 0 14px 28px rgba(0,0,0,0.18), inset 0 0 0 1px rgba(255,255,255,0.08); }
.light .device.browser { background: #ECECEC; box-shadow: 0 14px 28px rgba(0,0,0,0.12), inset 0 0 0 1px rgba(0,0,0,0.16); }
.chrome {
  height: 52px;
  display: grid;
  grid-template-columns: 88px 1fr 96px;
  align-items: center;
  padding: 0 14px;
  gap: 8px;
}
.dark .chrome { background: #1C1C1E; color: #F5F5F5; }
.light .chrome { background: #F3F3F3; color: #111111; border-bottom: 1px solid #E0E0E0; }
.dots { display: flex; gap: 7px; }
.dots b { width: 12px; height: 12px; border-radius: 50%; display: block; box-shadow: inset 0 -1px 1px rgba(0,0,0,0.25); }
.dots b:nth-child(1) { background: #FF5F57; }
.dots b:nth-child(2) { background: #FEBC2E; }
.dots b:nth-child(3) { background: #28C840; }
.url {
  justify-self: center;
  max-width: 100%;
  min-width: 0;
  height: 32px;
  padding: 0 14px;
  border-radius: 999px;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 16px;
  font-weight: 600;
}
.dark .url { background: #2A2A2C; color: #F2F2F2; }
.light .url { background: #FFFFFF; color: #1A1A1A; box-shadow: inset 0 0 0 1px #E4E4E4; }
.url span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.aside { justify-self: end; }
.live {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 28px;
  padding: 0 10px 0 8px;
  border-radius: 999px;
  background: #ACE524;
  color: #000;
  font-size: 14px;
  font-weight: 700;
  white-space: nowrap;
}
.live i { width: 7px; height: 7px; border-radius: 50%; background: #000; display: block; }
.shot { display: block; width: 100%; height: auto; }
.device.display {
  padding: 10px;
  background: linear-gradient(180deg, #3a3a3e 0%, #141416 18%, #0a0a0a 100%);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.22), 0 16px 30px rgba(0,0,0,0.2);
}
.device.display .shot { border-radius: 8px; }

.phone {
  position: relative;
  width: calc(100% - 16px);
  margin: 4px auto 18px;
  padding: 12px;
  border-radius: 104px;
  background: #141416;
  box-shadow:
    inset 0 0 0 1.5px #9a9aa0,
    inset 0 0 0 4px #2c2c30,
    inset 0 0 0 6px #0a0a0c,
    0 16px 28px rgba(0,0,0,0.28);
}
.btn {
  position: absolute;
  width: 4px;
  border-radius: 2px;
  background: linear-gradient(90deg, #8b8b90, #2a2a2e 55%, #151517);
  box-shadow: -1px 0 0 rgba(255,255,255,0.25);
}
.action { left: -3px; top: 15.5%; height: 6.2%; }
.vol { left: -3px; height: 8.4%; }
.vol.up { top: 24.5%; }
.vol.down { top: 35.2%; }
.power { left: auto; right: -3px; top: 27%; height: 12.5%; box-shadow: 1px 0 0 rgba(255,255,255,0.2); }
.screen {
  width: 100%;
  aspect-ratio: 393 / 852;
  border-radius: 92px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  position: relative;
  background: #000;
}
.phone.light .top { background: #FFFFFF; color: #000000; }
.phone.dark .top { background: #202C33; color: #E9EDEF; }
.top { position: relative; z-index: 2; flex: 0 0 auto; }
.phone.light .top { box-shadow: 0 0.5px 0 rgba(0,0,0,0.08); }
.status {
  position: relative;
  height: 96px;
}
.clock, .sys, .island { position: absolute; top: 50px; transform: translateY(-50%); }
.clock {
  left: 32px;
  font-size: 28px;
  font-weight: 650;
  letter-spacing: -0.03em;
}
.sys {
  right: 26px;
  display: flex;
  align-items: center;
  gap: 7px;
}
.bars { display: flex; align-items: flex-end; gap: 2px; height: 15px; }
.bars i { width: 3.5px; background: currentColor; border-radius: 1px; display: block; }
.bars i:nth-child(1) { height: 5px; }
.bars i:nth-child(2) { height: 8px; }
.bars i:nth-child(3) { height: 11px; }
.bars i:nth-child(4) { height: 15px; }
.gen { font-size: 16px; font-weight: 700; letter-spacing: -0.04em; }
.bat {
  width: 30px;
  height: 14px;
  border: 1.7px solid currentColor;
  border-radius: 4px;
  padding: 1.5px;
  position: relative;
}
.bat::after {
  content: "";
  position: absolute;
  right: -4px;
  top: 3px;
  width: 2px;
  height: 6px;
  border-radius: 0 1px 1px 0;
  background: currentColor;
}
.bat b { display: block; width: 78%; height: 100%; background: currentColor; border-radius: 1.5px; }
.island {
  left: 50%;
  width: 210px;
  height: 62px;
  margin-left: -105px;
  background: #000000;
  border-radius: 40px;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.08);
  transform: translateY(-50%);
}
.island i {
  position: absolute;
  right: 22px;
  top: 50%;
  width: 16px;
  height: 16px;
  margin-top: -8px;
  border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #3a3a48, #0c0c14 62%, #000 70%);
  box-shadow: inset 0 0 0 2px #16161c;
}
.nav {
  height: 86px;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px 8px 12px;
}
.back { position: relative; width: 42px; height: 44px; display: grid; place-items: center; flex: 0 0 auto; }
.badge {
  position: absolute;
  right: -6px;
  top: 6px;
  min-width: 22px;
  height: 22px;
  padding: 0 6px;
  border-radius: 11px;
  background: #25D366;
  color: #FFFFFF;
  font-size: 14px;
  font-weight: 700;
  display: grid;
  place-items: center;
}
.avatar {
  width: 58px;
  height: 58px;
  border-radius: 50%;
  background: #128C7E;
  color: #FFFFFF;
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  font-weight: 700;
  font-size: 20px;
  letter-spacing: -0.03em;
}
.who { min-width: 0; flex: 1; }
.who strong {
  display: block;
  font-size: 27px;
  font-weight: 650;
  letter-spacing: -0.03em;
  white-space: nowrap;
}
.who em {
  display: block;
  margin-top: 1px;
  font-style: normal;
  font-size: 18px;
  font-weight: 600;
  color: #25D366;
}
.actions { display: flex; align-items: center; gap: 16px; flex: 0 0 auto; padding-right: 4px; }
.chat {
  flex: 1 1 auto;
  min-height: 0;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  padding: 8px 8px 10px;
  background-repeat: repeat;
  background-size: 220px 220px;
}
.phone.light .chat { background-color: #ECE5DD; }
.phone.dark .chat { background-color: #0B141A; }
.day { display: flex; justify-content: center; padding: 8px 0 12px; }
.day span {
  font-size: 17px;
  font-weight: 600;
  padding: 6px 14px;
  border-radius: 8px;
}
.phone.light .day span { background: #FFFFFF; color: #54656F; box-shadow: 0 1px 1px rgba(11,20,26,0.08); }
.phone.dark .day span { background: #182229; color: #8696A0; }
.bubble {
  position: relative;
  width: fit-content;
  max-width: 82%;
  margin: 4px 18px;
  padding: 8px 10px 6px 12px;
  border-radius: 16px;
}
.bubble p {
  margin: 0;
  font-size: 26px;
  line-height: 1.28;
  font-weight: 450;
  letter-spacing: -0.015em;
}
.bubble .meta {
  margin: 3px 0 0;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  gap: 4px;
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 0;
}
.bubble.in { align-self: flex-start; border-top-left-radius: 5px; }
.bubble.out { align-self: flex-end; border-top-right-radius: 5px; }
.phone.light .bubble.in { background: #FFFFFF; color: #111B21; box-shadow: 0 1px 0.5px rgba(0,0,0,0.13); }
.phone.light .bubble.out { background: #DCF8C6; color: #111B21; box-shadow: 0 1px 0.5px rgba(0,0,0,0.13); }
.phone.light .bubble .meta { color: #667781; }
.phone.dark .bubble.in { background: #202C33; color: #E9EDEF; }
.phone.dark .bubble.out { background: #005C4B; color: #E9EDEF; }
.phone.dark .bubble .meta { color: rgba(233,237,239,0.72); }
.tail { position: absolute; top: 0; display: block; }
.bubble.in .tail { left: -11px; }
.bubble.out .tail { right: -11px; }
.phone.light .bubble.in .tail path { fill: #FFFFFF; }
.phone.light .bubble.out .tail path { fill: #DCF8C6; }
.phone.dark .bubble.in .tail path { fill: #202C33; }
.phone.dark .bubble.out .tail path { fill: #005C4B; }
.composer { flex: 0 0 auto; padding: 8px 8px 0; }
.phone.light .composer { background: #F0F2F5; color: #54656F; }
.phone.dark .composer { background: #1F2C33; color: #AEBAC1; }
.row { display: flex; align-items: center; gap: 8px; }
.plus, .mic { width: 40px; height: 44px; display: grid; place-items: center; flex: 0 0 auto; }
.pill {
  flex: 1;
  height: 50px;
  border-radius: 25px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 12px;
}
.phone.light .pill { background: #FFFFFF; box-shadow: inset 0 0 0 1px #E4E4E4; }
.phone.dark .pill { background: #2A3942; }
.placeholder { flex: 1; font-size: 24px; font-weight: 450; color: #8696A0; }
.home { height: 34px; display: flex; align-items: flex-end; justify-content: center; padding-bottom: 8px; }
.home i { width: 148px; height: 5px; border-radius: 3px; display: block; }
.phone.light .home i { background: #000000; }
.phone.dark .home i { background: #FFFFFF; }
`;

function pageFor(card, mode, index) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>${cardHTML(card, mode, index)}</body></html>`;
}

function toWebp(png, webp) {
  const code = `
from PIL import Image
im = Image.open(${JSON.stringify(png)}).convert("RGBA")
im.save(${JSON.stringify(webp)}, "WEBP", quality=90, method=6, exact=True)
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
  args: ["--allow-file-access-from-files", "--font-render-hinting=none"],
});
const page = await browser.newPage({
  viewport: { width: 900, height: 2400 },
  deviceScaleFactor: 2,
});
const only = process.argv[2];
const selected = only ? CARDS.filter((card) => card.slug === only) : CARDS;
if (only && selected.length === 0) throw new Error(`Tarjeta desconocida: ${only}`);
let manifest = {};
if (only && existsSync(manifestPath)) {
  manifest = JSON.parse(readFileSync(manifestPath, "utf8"));
}

for (const card of selected) {
  for (const mode of ["dark", "light"]) {
    const index = CARDS.findIndex((item) => item.slug === card.slug);
    const htmlPath = `${tmp}/${card.slug}-${mode}.html`;
    writeFileSync(htmlPath, pageFor(card, mode, index));
    await page.goto(`file://${htmlPath}`, { waitUntil: "networkidle" });
    await page.evaluate(() => document.fonts.ready);
    if (card.frame !== "iphone") {
      const box = await page.locator(".shot").evaluate((img) => {
        const rect = img.getBoundingClientRect();
        return {
          w: rect.width,
          h: rect.height,
          nw: img.naturalWidth,
          nh: img.naturalHeight,
        };
      });
      if (!box.nw || !box.nh) throw new Error(`${card.slug} sin captura`);
      const natural = box.nw / box.nh;
      const shown = box.w / box.h;
      const drift = Math.abs(shown - natural) / natural;
      if (drift > 0.012) {
        throw new Error(
          `${card.slug}-${mode} distorsionado: natural ${box.nw}x${box.nh} (${natural.toFixed(4)}) mostrado ${box.w.toFixed(1)}x${box.h.toFixed(1)} (${shown.toFixed(4)})`,
        );
      }
      console.log(
        `${card.slug}-${mode} captura ${box.nw}x${box.nh} ratio ${natural.toFixed(4)} marco ${box.w.toFixed(1)}x${box.h.toFixed(1)}`,
      );
    } else {
      const ratio = await page.locator(".screen").evaluate((el) => {
        const rect = el.getBoundingClientRect();
        return rect.width / rect.height;
      });
      const expected = 393 / 852;
      if (Math.abs(ratio - expected) / expected > 0.02) {
        throw new Error(`${card.slug}-${mode} iPhone ${ratio.toFixed(4)} != ${expected.toFixed(4)}`);
      }
      console.log(`${card.slug}-${mode} iphone ratio ${ratio.toFixed(4)}`);
    }
    const png = `${tmp}/${card.slug}-${mode}.png`;
    await page.locator(".wrap").screenshot({ path: png, omitBackground: true });
    const webp = resolve(outDir, `${card.slug}-${mode}.webp`);
    const size = toWebp(png, webp);
    manifest[card.slug] = {
      href: card.href,
      alt: card.alt,
      width: size.w / 2,
      height: size.h / 2,
    };
    console.log(`${card.slug}-${mode} ${size.w}x${size.h} css ${size.w / 2}x${size.h / 2}`);
  }
}
await browser.close();
writeFileSync(manifestPath, JSON.stringify(manifest, null, 2) + "\n");
console.log("manifest", manifestPath);
