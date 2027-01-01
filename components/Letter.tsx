"use client";
import { useEffect, useRef } from "react";
import * as THREE from "three";

function letterTexture() {
  const c = document.createElement("canvas");
  c.width = 720; c.height = 960;
  const x = c.getContext("2d")!;
  x.fillStyle = "#fff"; x.fillRect(0, 0, 720, 960);
  x.fillStyle = "#132238"; x.font = "bold 44px sans-serif"; x.fillText("Offer of employment", 60, 100);
  x.fillStyle = "#c5cddb";
  for (let y = 160; y < 820; y += 46) x.fillRect(60, y, y % 3 ? 600 : 470, 14);
  x.fillStyle = "#ffe45c"; x.fillRect(48, 420, 624, 64);
  x.fillStyle = "#132238"; x.font = "30px sans-serif"; x.fillText("Pay ₹5,000 refundable deposit", 60, 463);
  x.translate(470, 830); x.rotate(-0.2);
  x.strokeStyle = x.fillStyle = "#5b2a86"; x.lineWidth = 8; x.strokeRect(-150, -55, 300, 100);
  x.font = "bold 46px sans-serif"; x.textAlign = "center"; x.fillText("Be careful", 0, 12);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

export default function Letter() {
  const host = useRef<HTMLDivElement>(null);
  useEffect(() => {
    const el = host.current!;
    if (!el.clientWidth) return;
    let renderer: THREE.WebGLRenderer;
    try { renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true }); } catch { return; }
    const { clientWidth: w, clientHeight: h } = el;
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.setSize(w, h);
    el.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(35, w / h, 0.1, 50);
    camera.position.z = 7;
    const geo = new THREE.PlaneGeometry(3, 4, 30, 40);
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin(p.getX(i) * 1.4) * 0.12 + p.getY(i) ** 2 * 0.02);
    const map = letterTexture();
    const mat = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, toneMapped: false });
    const sheet = new THREE.Mesh(geo, mat);
    sheet.rotation.set(0, -0.25, 0.04);
    scene.add(sheet);
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    let tx = -0.25, ty = 0;
    const move = (e: PointerEvent) => { tx = (e.clientX / innerWidth - 0.6) * 0.6; ty = (e.clientY / innerHeight - 0.5) * 0.3; };
    if (!still) addEventListener("pointermove", move);
    renderer.setAnimationLoop(() => {
      sheet.rotation.y += (tx - sheet.rotation.y) * 0.06;
      sheet.rotation.x += (ty - sheet.rotation.x) * 0.06;
      renderer.render(scene, camera);
    });
    return () => {
      removeEventListener("pointermove", move);
      renderer.setAnimationLoop(null);
      geo.dispose(); mat.dispose(); map.dispose(); renderer.dispose();
      renderer.domElement.remove();
    };
  }, []);
  return <div ref={host} className="scene" role="img" aria-label="Example offer letter with a deposit demand highlighted" />;
}
