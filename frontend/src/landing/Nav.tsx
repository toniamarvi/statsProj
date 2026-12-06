import { useMotionValueEvent, useScroll } from "motion/react";
import { useState } from "react";
import { Link } from "react-router-dom";
import { Logo } from "../components/Logo";
import { NAV_LINKS } from "./content";

export function Nav() {
  const { scrollY } = useScroll();
  const [scrolled, setScrolled] = useState(false);
  useMotionValueEvent(scrollY, "change", (y) => setScrolled(y > 8));
  return (
    <header className={scrolled ? "lnav scrolled" : "lnav"}>
      <div className="lnav-inner">
        <a href="#top" className="lnav-brand" aria-label="stats.io home">
          <Logo />
        </a>
        <nav aria-label="Main">
          {NAV_LINKS.map((l) => (
            <a key={l.href} href={l.href}>
              {l.label}
            </a>
          ))}
        </nav>
        <Link to="/app" className="lbtn primary small">
          Try the product
        </Link>
      </div>
    </header>
  );
}
