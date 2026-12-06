import { ArrowRight } from "lucide-react";
import { MotionConfig } from "motion/react";
import { useEffect } from "react";
import { Link } from "react-router-dom";
import { Logo } from "../components/Logo";
import { About } from "./About";
import { CLOSE, NAV_LINKS } from "./content";
import { Features } from "./Features";
import { Hero } from "./Hero";
import "./landing.css";
import { Nav } from "./Nav";
import { Pricing } from "./Pricing";
import { Reveal } from "./Reveal";

/** Marketing page for stats.io. The product itself lives under /app. */
export function Landing() {
  useEffect(() => {
    document.title = "stats.io · AI scouting for basketball";
  }, []);
  return (
    <MotionConfig reducedMotion="user">
      <div className="landing">
        <Nav />
        <main>
          <Hero />
          <Features />
          <Pricing />
          <About />
          <section className="close">
            <Reveal>
              <h2>{CLOSE.title}</h2>
              <p>{CLOSE.sub}</p>
              <Link to="/app" className="lbtn primary">
                Try the product <ArrowRight size={16} />
              </Link>
            </Reveal>
          </section>
        </main>
        <footer className="lfoot">
          <Logo size={18} />
          <nav aria-label="Footer">
            {NAV_LINKS.map((l) => (
              <a key={l.href} href={l.href}>
                {l.label}
              </a>
            ))}
            <Link to="/app">Try the product</Link>
          </nav>
          <span>© 2026 stats.io</span>
        </footer>
      </div>
    </MotionConfig>
  );
}
