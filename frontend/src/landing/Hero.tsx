import { ArrowRight } from "lucide-react";
import { motion } from "motion/react";
import { Link } from "react-router-dom";
import { HERO } from "./content";
import { ProductWindow } from "./ProductWindow";

const EASE = [0.16, 1, 0.3, 1] as const;

export function Hero() {
  const words = HERO.title.split(" ");
  return (
    <section className="hero" id="top">
      <h1 aria-label={HERO.title}>
        {words.map((w, i) => (
          <motion.span
            key={i}
            aria-hidden="true"
            className="word"
            initial={{ opacity: 0, y: 18, filter: "blur(10px)" }}
            animate={{ opacity: 1, y: 0, filter: "blur(0px)" }}
            transition={{ duration: 0.9, delay: 0.05 + i * 0.06, ease: EASE }}
          >
            {w}
          </motion.span>
        ))}
      </h1>
      <motion.p
        className="hero-sub"
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.9, delay: 0.45, ease: EASE }}
      >
        {HERO.sub}
      </motion.p>
      <motion.div
        className="hero-actions"
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.9, delay: 0.6, ease: EASE }}
      >
        <Link to="/app" className="lbtn primary">
          {HERO.primary} <ArrowRight size={16} />
        </Link>
        <a href="#pricing" className="lbtn secondary">
          {HERO.secondary}
        </a>
      </motion.div>
      <div className="hero-stage">
        <motion.div
          className="hero-window"
          initial={{ opacity: 0, y: 60, rotateX: 22, scale: 0.96 }}
          animate={{ opacity: 1, y: 0, rotateX: 0, scale: 1 }}
          transition={{ duration: 1.4, delay: 0.7, ease: EASE }}
        >
          <ProductWindow />
        </motion.div>
      </div>
    </section>
  );
}
