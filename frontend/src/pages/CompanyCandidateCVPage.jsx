import { Link, useParams } from "react-router-dom";
import { ArrowLeft, ArrowRight } from "lucide-react";

import CompanyLayout from "../layouts/CompanyLayout";
import { useCompanyOffers } from "../context/CompanyOffersContext";

const statusColors = {
  Reçue: "bg-[#E6F1F5] text-[#286679]",
  "En étude": "bg-[#FFF1D5] text-[#926510]",
  Entretien: "bg-[#F1ECFB] text-[#7054A2]",
  Acceptée: "bg-[#E1F5EA] text-[#197548]",
  Refusée: "bg-[#FBE8E8] text-[#9A4545]",
};

const allowedTransitions = {
  Reçue: ["En étude"],
  "En étude": ["Entretien"],
  Entretien: ["Acceptée", "Refusée"],
  Acceptée: [],
  Refusée: [],
};

const panelStyle = `bg-white border border-[#DCE9E8]
  rounded-[13px] p-5 min-w-0`;

const primaryStyle = `bg-[#0B766C] text-white
  rounded-lg px-4 py-3 text-[13px]
  font-semibold flex items-center
  justify-center gap-2`;

// Sections du CV
function CVSection({ title, children }) {
  return (
    <section>
      <h3
        className="text-[11px] uppercase
        tracking-wider font-bold text-[#0B766C]
        border-b border-[#DCE9E8] pb-1.5 mb-2"
      >
        {title}
      </h3>

      <div
        className="text-[13px]
        text-[#526B72] leading-relaxed"
      >
        {children}
      </div>
    </section>
  );
}

function CompanyCandidateCVPage() {
  const { id } = useParams();

  const { candidates, setCandidates, offers } = useCompanyOffers();

  const candidate = candidates.find((item) => item.id === Number(id));

  if (!candidate) {
    return (
      <CompanyLayout title="Candidatures reçues">
        <p>Candidat introuvable.</p>

        <Link
          to="/entreprise/candidatures"
          className="text-[#0B766C] font-semibold"
        >
          Retour aux candidatures
        </Link>
      </CompanyLayout>
    );
  }

  const offer = offers.find((item) => item.id === candidate.offerId);

  // Le CV détaillé fourni dans la maquette
  // est celui d'Amine Ahmed.
  const snapshot = candidate.cvSnapshot;

  const cv =
    snapshot?.cv ??
    (candidate.id === 1
      ? {
          firstName: "Amine",
          lastName: "Ahmed",
          speciality: "Informatique",
          level: "1CS",
          email: "amine@example.com",
          wilaya: "Annaba",
          phone: "",
          university: candidate.university,
          summary:
            "Étudiant en informatique, intéressé par le développement web et l'analyse de données. Je recherche un stage pour mettre en pratique mes compétences.",
          github: "",
        }
      : null);

  const hasDetailedCV = Boolean(cv);

  const candidateSkills =
    snapshot?.skills ?? (candidate.id === 1 ? ["Python", "SQL", "Git"] : []);

  const projects =
    snapshot?.projects ??
    (candidate.id === 1
      ? [
          {
            title: "Application de gestion de bibliothèque",
            technologies: "Projet universitaire · Python, SQL",
            description:
              "Conception d'une base de données et développement de l'application.",
          },
        ]
      : []);

  const requiredSkills =
    candidate.requiredSkills ??
    (candidate.id === 1
      ? ["Python", "SQL", "Git", "React"]
      : (offer?.skills ?? []));

  function hasSkill(skill) {
    return candidateSkills.some(
      (item) => item.toLowerCase() === skill.toLowerCase(),
    );
  }

  const matchedCount = requiredSkills.filter(hasSkill).length;

  const nextStatuses = allowedTransitions[candidate.status] || [];

  // Modifier le statut de la candidature
  function updateStatus(newStatus) {
    if (!nextStatuses.includes(newStatus)) return;

    setCandidates((previous) =>
      previous.map((item) =>
        item.id === candidate.id ? { ...item, status: newStatus } : item,
      ),
    );
  }

  return (
    <CompanyLayout title="Candidatures reçues">
      <div className="flex flex-col gap-6">
        {/* Titre */}
        <section>
          <h1
            className="text-[29px] font-bold
            text-[#153D4D]"
          >
            CV du candidat
          </h1>

          <p className="text-sm text-[#526B72] mt-2">
            {offer?.title || "Offre de stage"}
            {" · candidature reçue le "}
            {candidate.date}
          </p>
        </section>

        {/* Retour */}
        <Link
          to={`/entreprise/candidatures?offre=${candidate.offerId}`}
          className="flex items-center gap-2
            text-xs font-semibold text-[#0B766C]"
        >
          <ArrowLeft size={16} />
          Retour aux candidatures
        </Link>

        <div
          className="grid
          min-[1001px]:grid-cols-[1.5fr_0.8fr]
          gap-4 items-start"
        >
          {/* CV DU CANDIDAT */}
          <article
            className="bg-white border border-[#DCE9E8]
  rounded-xl overflow-hidden"
          >
            {/* En-tête */}
            <header className="bg-petrole text-white p-6">
              <h1 className="text-[26px] font-bold">
                {cv ? `${cv.firstName} ${cv.lastName}` : candidate.name}
              </h1>

              {hasDetailedCV ? (
                <>
                  <p className="text-xs text-[#D6EDEB] mt-2">
                    Étudiant en {cv.speciality} · {cv.level}
                  </p>

                  <p className="text-xs text-[#D6EDEB] mt-2">
                    {cv.email} · {cv.wilaya}, Algérie
                  </p>

                  {cv.phone && (
                    <p className="text-xs text-[#D6EDEB] mt-2">{cv.phone}</p>
                  )}
                </>
              ) : (
                <p className="text-xs text-[#D6EDEB] mt-2">
                  {candidate.university}
                </p>
              )}
            </header>

            {/* Contenu du CV */}
            <div className="p-6 flex flex-col gap-5">
              {hasDetailedCV ? (
                <>
                  <CVSection title="Présentation">
                    <p>{cv.summary}</p>
                  </CVSection>

                  <CVSection title="Formation">
                    <p className="font-bold text-[#153D4D]">{cv.university}</p>

                    <p className="mt-1">
                      {cv.speciality} · {cv.level}
                    </p>
                  </CVSection>

                  <CVSection title="Compétences">
                    <div className="flex flex-wrap gap-1.5">
                      {candidateSkills.map((skill) => (
                        <span
                          key={skill}
                          className="bg-[#EFF5F4]
                text-[#42646A] px-2 py-1
                text-[11px] rounded"
                        >
                          {skill}
                        </span>
                      ))}
                    </div>
                  </CVSection>

                  <CVSection title="Projets et expériences">
                    {projects.map((project, index) => (
                      <div key={index} className="mb-3">
                        <p className="font-bold text-[#153D4D]">
                          {project.title}
                        </p>

                        <p className="mt-1">{project.technologies}</p>

                        <p className="mt-1">{project.description}</p>
                      </div>
                    ))}
                  </CVSection>

                  <CVSection title="GitHub">
                    <p>
                      {cv.github
                        ? `Nom d'utilisateur : ${cv.github}`
                        : "Aucun profil GitHub renseigné."}
                    </p>
                  </CVSection>
                </>
              ) : (
                <CVSection title="Formation">
                  <p className="font-bold">{candidate.university}</p>

                  <p className="mt-3">
                    Le CV détaillé de ce candidat n'est pas disponible dans les
                    données de démonstration.
                  </p>
                </CVSection>
              )}
            </div>
          </article>

          {/* PARTIE RECRUTEMENT */}
          <div className="flex flex-col gap-4">
            {/* Matching */}
            <section className={panelStyle}>
              <div
                className="flex items-center
                justify-between gap-3 mb-4"
              >
                <h2 className="text-[17px] font-bold">Score de matching</h2>

                <span
                  className="text-[19px] font-bold
                  text-[#0B766C] whitespace-nowrap"
                >
                  {candidate.matching == null ? "—" : `${candidate.matching} %`}
                </span>
              </div>

              <div
                className="h-[5px] bg-[#DCE9E8]
                rounded-full overflow-hidden"
              >
                <div
                  className="h-full bg-turquoise rounded-full"
                  style={{ width: `${candidate.matching ?? 0}%` }}
                />
              </div>

              {hasDetailedCV && (
                <>
                  <p className="text-xs text-[#526B72] mt-2 mb-3">
                    {matchedCount} compétences sur {requiredSkills.length}
                  </p>

                  {requiredSkills.map((skill) => (
                    <div
                      key={skill}
                      className="flex items-center
                        justify-between gap-2 py-2.5
                        border-b border-[#DCE9E8]
                        last:border-b-0 text-[13px]"
                    >
                      <span>{skill}</span>

                      {hasSkill(skill) ? (
                        <span
                          className="text-[11px]
                          text-[#0B766C] font-semibold"
                        >
                          ✓ Possédée
                        </span>
                      ) : (
                        <span
                          className="text-[11px]
                          text-[#91662B] font-semibold"
                        >
                          Non déclarée
                        </span>
                      )}
                    </div>
                  ))}
                </>
              )}
            </section>

            {/* État de la candidature */}
            <section
              className={`${panelStyle}
              flex flex-col gap-3`}
            >
              <h2 className="text-[17px] font-bold">État de la candidature</h2>

              <div>
                <span
                  className={`inline-flex
                  items-center gap-1.5 rounded-md
                  px-2 py-1.5 text-[11px] font-bold
                  ${statusColors[candidate.status]}`}
                >
                  <span
                    className="w-1.5 h-1.5
                    rounded-full bg-current"
                  />

                  {candidate.status}
                </span>
              </div>

              <p className="text-[13px] text-[#526B72]">
                {nextStatuses.length > 0
                  ? `Prochaine transition autorisée : ${nextStatuses.join(" ou ")}.`
                  : "La décision finale a été enregistrée dans la démonstration."}
              </p>

              {candidate.status === "Reçue" && (
                <button
                  type="button"
                  className={primaryStyle}
                  onClick={() => updateStatus("En étude")}
                >
                  Mettre en étude
                  <ArrowRight size={16} />
                </button>
              )}

              {candidate.status === "En étude" && (
                <button
                  type="button"
                  className={primaryStyle}
                  onClick={() => updateStatus("Entretien")}
                >
                  Passer à l'entretien
                  <ArrowRight size={16} />
                </button>
              )}

              {candidate.status === "Entretien" && (
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => updateStatus("Acceptée")}
                    className="bg-[#0B766C] text-white
                      rounded-lg p-3 text-xs font-semibold"
                  >
                    Accepter
                  </button>

                  <button
                    type="button"
                    onClick={() => updateStatus("Refusée")}
                    className="bg-[#FBE8E8] text-[#9A4545]
                      rounded-lg p-3 text-xs font-semibold"
                  >
                    Refuser
                  </button>
                </div>
              )}

              <p className="text-xs text-[#526B72]">
                Seule l'entreprise propriétaire de l'offre peut consulter ce CV
                et modifier son statut.
              </p>
            </section>
          </div>
        </div>
      </div>
    </CompanyLayout>
  );
}

export default CompanyCandidateCVPage;
