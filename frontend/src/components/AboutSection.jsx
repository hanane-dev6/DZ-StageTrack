import photoEtudiants from "../assets/02_Photo_etudiants.png";
import photoEntreprises from "../assets/03_Photo_entreprises.png";

function AboutSection() {
  return (
    <section id="a-propos" className="pt-[39px] pb-9 bg-white">
      <div className="max-w-[1316px] mx-auto px-6">
        <h2 className="text-4xl font-bold text-center text-petrole mb-[14px]">
          À propos de DZ-StageTrack
        </h2>

        <p className="text-center text-[#42646A] text-[19px] max-w-[830px] mx-auto mb-[29px]">
          Une plateforme conçue pour faciliter la rencontre entre le monde
          universitaire et le monde professionnel en Algérie.
        </p>

        <div className="grid grid-cols-2 gap-[30px] max-[650px]:grid-cols-1">
          {/* Carte étudiants */}
          <article className="border border-[#DCE9E8] rounded-[20px] overflow-hidden">
            <img
              src={photoEtudiants}
              alt="Une étudiante à la bibliothèque"
              className="w-full h-[258px] object-cover"
            />

            <div className="px-7 pt-[23px] pb-[30px]">
              <h3 className="text-[25px] font-bold text-petrole mb-[10px]">
                Pour les étudiants
              </h3>

              <p className="text-[#42646A] text-lg">
                Faites le premier pas vers votre carrière professionnelle.
              </p>
            </div>
          </article>

          {/* Carte entreprises */}
          <article className="border border-[#DCE9E8] rounded-[20px] overflow-hidden">
            <img
              src={photoEntreprises}
              alt="Un professionnel avec un jeune stagiaire"
              className="w-full h-[258px] object-cover"
            />

            <div className="px-7 pt-[23px] pb-[30px]">
              <h3 className="text-[25px] font-bold text-petrole mb-[10px]">
                Pour les entreprises
              </h3>

              <p className="text-[#42646A] text-lg">
                Participez à la formation des talents de demain.
              </p>
            </div>
          </article>
        </div>
      </div>
    </section>
  );
}

export default AboutSection;
