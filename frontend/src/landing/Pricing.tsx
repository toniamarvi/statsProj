import { Check } from "lucide-react";
import { Link } from "react-router-dom";
import { PRICING } from "./content";
import { Reveal } from "./Reveal";

export function Pricing() {
  return (
    <section className="section-l" id="pricing">
      <Reveal className="section-intro">
        <h2>Pricing</h2>
        <p>Start free. Upgrade when your staff is ready to scout every opponent.</p>
      </Reveal>
      <div className="tiers">
        {PRICING.map((t, i) => (
          <Reveal key={t.id} className="tier" delay={i * 0.08}>
            <div className="tier-head">
              <h3>{t.name}</h3>
              <p className="tier-levels">{t.levels}</p>
            </div>
            <p className="tier-price">
              <span>{t.price}</span>
              {t.period && <span className="tier-period">{t.period}</span>}
            </p>
            <ul>
              {t.features.map((f) => (
                <li key={f}>
                  <Check size={15} /> {f}
                </li>
              ))}
            </ul>
            <Link to="/app" className={t.id === "free" ? "lbtn primary" : "lbtn secondary"}>
              {t.cta}
            </Link>
          </Reveal>
        ))}
      </div>
      <p className="sample-note">Paid plans are annual subscriptions.</p>
    </section>
  );
}
