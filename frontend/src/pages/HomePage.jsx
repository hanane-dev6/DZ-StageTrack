import photoPrincipale from "../assets/01_Photo_principale.png";
import AboutSection from "../components/AboutSection";
function HomePage() {
  return (
    <main className="max-w-[1440px] mx-auto">
      <section className="bg-fond">
        <div className="max-w-[1316px] mx-auto px-6 py-8 grid grid-cols-[1fr_1.04fr] items-center gap-[54px] min-h-[510px] max-[900px]:gap-7 max-[900px]:min-h-0 max-[650px]:grid-cols-1">
          {/* Partie texte */}
          <div>
            <p className="text-turquoise text-[15px] font-bold tracking-[0.35px] mb-5">
              VOTRE AVENIR COMMENCE ICI
            </p>

            <h1 className="text-[clamp(37px,4vw,55px)] font-bold text-petrole leading-[1.16] tracking-[-1.4px] mb-[29px]">
              Construisons votre
              <span className="block">avenir professionnel.</span>
            </h1>

            <p className="text-[#42646A] text-[21px] leading-[1.65] mb-[30px] max-[900px]:text-[17px]">
              DZ-StageTrack rapproche les étudiants et les entreprises en
              Algérie pour transformer les ambitions en opportunités
              professionnelles.
            </p>

            <a
              href="/inscription"
              className="inline-flex items-center justify-between gap-[18px] min-w-[205px] min-h-[54px] px-6 rounded-xl bg-turquoise text-white font-bold text-[17px]"
            >
              S'inscrire
              <span>→</span>
            </a>
          </div>

          {/* Photo principale */}
          <img
            src={photoPrincipale}
            alt="Deux étudiants travaillant ensemble"
            className="w-full h-[450px] object-cover rounded-[28px] max-[900px]:h-[340px] max-[650px]:h-[310px]"
          />
        </div>
      </section>
      <AboutSection />
    </main>
  );
}

export default HomePage;
