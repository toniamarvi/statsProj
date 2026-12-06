import { ABOUT } from "./content";
import { Reveal } from "./Reveal";

export function About() {
  return (
    <section className="section-l about" id="about">
      <Reveal>
        <h2>{ABOUT.title}</h2>
      </Reveal>
      <div className="about-body">
        {ABOUT.paragraphs.map((p, i) => (
          <Reveal key={i} delay={i * 0.06}>
            <p>{p}</p>
          </Reveal>
        ))}
        <Reveal delay={0.2} className="built-by">
          <span>Built by</span>
          <ul>
            {ABOUT.team.map((name) => (
              <li key={name}>{name}</li>
            ))}
          </ul>
        </Reveal>
      </div>
    </section>
  );
}
