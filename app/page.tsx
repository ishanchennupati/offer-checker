"use client";
import { useEffect } from "react";
import dynamic from "next/dynamic";
import Lenis from "lenis";
import Chat from "../components/Chat";

const Letter = dynamic(() => import("../components/Letter"), { ssr: false });

export default function Home() {
  useEffect(() => {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    const lenis = new Lenis({ autoRaf: true });
    return () => lenis.destroy();
  }, []);
  return (
    <main>
      <div className="hero">
        <div>
          <h1>Got a job offer? Check it before you pay.</h1>
          <p>Paste the message or add the letter.</p>
          <Chat />
        </div>
        <Letter />
      </div>
      <section>
        <h2>What a real check looks at</h2>
        <p><mark>Money</mark>: any fee or deposit before joining.</p>
        <p><mark>Identity</mark>: the company, its website and the sender’s email domain.</p>
        <p><mark>Pressure</mark>: very short deadlines and requests for documents or OTPs.</p>
        <p>Already lost money? Call 1930 or report at cybercrime.gov.in.</p>
      </section>
    </main>
  );
}
