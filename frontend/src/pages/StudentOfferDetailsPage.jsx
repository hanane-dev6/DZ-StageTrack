import { useState } from "react";
import { Link, useParams } from "react-router-dom";

import {
  ArrowLeft,
  ArrowRight,
  MapPin,
  CalendarDays,
  Check,
} from "lucide-react";

import ApplicationSuccessModal from "../components/ApplicationSuccessModal";
import StudentLayout from "../layouts/StudentLayout";
import { offers } from "./StudentOffersPage";

import {
  useStudentOffers,
  useCompanyOffers,
} from "../context/CompanyOffersContext";

const panelStyle = `bg-white border border-[#DCE9E8]
  rounded-[13px] p-5 min-w-0`;

const sectionStyle = `border-t border-[#DCE9E8] py-4`;

function StudentOfferDetailsPage() {
  const { id } = useParams();

  const [showConfirmation, setShowConfirmation] = useState(false);

  const availableOffers = useStudentOffers(offers);

  const { candidates, setCandidates, setOffers, studentCV, studentProfile } =
    useCompanyOffers();

  const studentSkills = studentCV?.skills ?? ["Python", "SQL", "Git"];

  const offer = availableOffers.find((item) => String(item.id) === String(id));

  if (!offer) {
    return (
      <StudentLayout title="Offres de stage">
        <p>Cette offre est introuvable.</p>

        <Link to="/etudiant/offres" className="text-turquoise font-semibold">
          Retour aux offres
        </Link>
      </StudentLayout>
    );
  }

  // Vérification des compétences
  function hasSkill(skill) {
    return studentSkills.some((s) => s.toLowerCase() === skill.toLowerCase());
  }

  const matchedSkills = offer.skills.filter(hasSkill);

  const matching = offer.matching;

  const isCompanyOffer = offer.companyOfferId != null;

  // Vérifier si l'étudiant a déjà postulé
  const alreadyApplied =
    isCompanyOffer &&
    candidates.some(
      (candidate) =>
        candidate.offerId === offer.companyOfferId &&
        (candidate.studentId === "demo-student" ||
          (!candidate.studentId && candidate.name === "Amine Ahmed")),
    );

  const canApply =
    isCompanyOffer && offer.accessible && !alreadyApplied && Boolean(studentCV);

  // Envoyer une candidature
  function handleApply() {
    if (!canApply) return;

    setCandidates((previous) => [
      ...previous,
      {
        id: Math.max(0, ...previous.map((candidate) => candidate.id)) + 1,

        studentId: "demo-student",

        offerId: offer.companyOfferId,

        name: `${studentProfile.firstName} ${studentProfile.lastName}`,

        university: studentProfile.university,

        matching: matching,

        date: new Date().toLocaleDateString("fr-FR"),

        status: "Reçue",

        cvSnapshot: structuredClone(studentCV),

        requiredSkills: [...offer.skills],
      },
    ]);

    setOffers((previous) =>
      previous.map((item) =>
        item.id === offer.companyOfferId
          ? {
              ...item,
              applications: (item.applications || 0) + 1,
            }
          : item,
      ),
    );

    setShowConfirmation(true);
  }

  // Vérification de l'admissibilité
  const eligibilityText =
    offer.access === "all"
      ? "✓ Ouverte à tous les établissements"
      : offer.accessible
        ? "✓ Votre établissement est admissible"
        : "⚠ Votre établissement n'est pas admissible";

  return (
    <StudentLayout title="Offres de stage">
      <div className="flex flex-col gap-6">
        {/* Retour aux offres */}
        <Link
          to="/etudiant/offres"
          className="flex items-center gap-2
          text-xs font-semibold text-[#0B766C]"
        >
          <ArrowLeft size={16} />
          Retour aux offres
        </Link>

        <div
          className="grid
          min-[1001px]:grid-cols-[1.55fr_1fr]
          gap-[17px] items-start"
        >
          {/* Partie gauche */}
          <article className={panelStyle}>
            {/* Titre et entreprise */}
            <div className="flex items-center gap-4 mb-[18px]">
              <div
                className="w-[60px] h-[60px]
                bg-[#E3F0ED] text-[#0B766C]
                rounded-[10px] font-bold text-[17px]
                flex items-center justify-center shrink-0"
              >
                {offer.initials}
              </div>

              <div>
                <h1
                  className="text-2xl font-bold
                  leading-tight text-[#153D4D]"
                >
                  {offer.title}
                </h1>

                <p className="text-xs text-[#526B72] mt-1">{offer.company}</p>
              </div>
            </div>

            {/* Localisation, durée et clôture */}
            <div
              className="flex flex-wrap gap-3
              text-xs text-[#526B72] mb-[14px]"
            >
              <span
                className="flex items-center gap-1
                bg-[#F1F7F6] rounded px-2 py-1"
              >
                <MapPin size={14} />
                {offer.wilaya}
              </span>

              <span
                className="flex items-center gap-1
                bg-[#F1F7F6] rounded px-2 py-1"
              >
                <CalendarDays size={14} />
                {offer.duration}
              </span>

              {offer.deadline && (
                <span
                  className="bg-[#F1F7F6]
                  rounded px-2 py-1"
                >
                  Clôture : {offer.deadline}
                </span>
              )}
            </div>

            <p
              className={`text-[11px] font-semibold mb-4
              ${offer.accessible ? "text-[#0B766C]" : "text-[#9B5F1A]"}`}
            >
              {eligibilityText}
            </p>

            {/* Description */}
            <section className={sectionStyle}>
              <h2 className="text-base font-bold mb-2">Description du stage</h2>

              <p
                className="text-[13px]
                text-[#526B72] leading-relaxed"
              >
                {offer.description || "Description non renseignée."}
              </p>
            </section>

            {/* Missions */}
            {offer.missions && (
              <section className={sectionStyle}>
                <h2 className="text-base font-bold mb-2">Missions</h2>

                <p
                  className="text-[13px] text-[#526B72]
                  leading-relaxed whitespace-pre-line"
                >
                  {offer.missions}
                </p>
              </section>
            )}

            {/* Compétences recherchées */}
            <section className={sectionStyle}>
              <h2 className="text-base font-bold mb-2">
                Compétences recherchées
              </h2>

              <div className="flex flex-wrap gap-1.5">
                {offer.skills.map((skill) => (
                  <span
                    key={skill}
                    className="bg-[#EFF5F4]
                      text-[#42646A] rounded
                      text-[11px] px-2 py-1"
                  >
                    {skill}
                  </span>
                ))}
              </div>
            </section>

            {/* Établissements autorisés */}
            <section
              className="border-t
              border-[#DCE9E8] pt-4"
            >
              <h2 className="text-base font-bold mb-2">
                Établissements autorisés
              </h2>

              <p className="text-[13px] text-[#526B72]">
                {offer.access === "all"
                  ? "Tous les établissements sont admissibles à cette offre."
                  : offer.universities?.length
                    ? offer.universities.join(", ")
                    : eligibilityText}
              </p>
            </section>
          </article>

          {/* Partie droite */}
          <div className="flex flex-col gap-4">
            {/* Score de compatibilité */}
            <section className={panelStyle}>
              <h2 className="text-[17px] font-bold">Votre compatibilité</h2>

              <div className="flex items-center gap-4 my-4">
                {/* Cercle de progression */}
                <div
                  className="w-20 h-20 rounded-full
                    flex items-center justify-center shrink-0"
                  style={{
                    background: `conic-gradient(
                      #0D9488 ${matching ?? 0}%,
                      #E1ECEA ${matching ?? 0}%
                    )`,
                  }}
                >
                  <div
                    className="w-[66px] h-[66px]
                    rounded-full bg-white
                    flex items-center justify-center
                    text-xl font-bold text-[#0B766C]"
                  >
                    {matching == null ? "—" : `${matching} %`}
                  </div>
                </div>

                <div>
                  <p className="text-sm font-bold">
                    {matchedSkills.length} compétences sur {offer.skills.length}
                  </p>

                  <p className="text-xs text-[#526B72]">
                    Calculé à partir de votre CV
                  </p>
                </div>
              </div>

              {/* Vérification des compétences */}
              {offer.skills.map((skill) => (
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
                      font-semibold text-[#0B766C]"
                    >
                      ✓ Possédée
                    </span>
                  ) : (
                    <span
                      className="text-[11px]
                      font-semibold text-[#91662B]"
                    >
                      Non déclarée
                    </span>
                  )}
                </div>
              ))}
            </section>

            {/* Candidature */}
            <section
              className={`${panelStyle}
              flex flex-col gap-3`}
            >
              <h2 className="text-[17px] font-bold">Votre candidature</h2>

              <div
                className="bg-[#E5F6F2]
                text-[#0B766C] rounded-lg p-3
                flex items-center gap-2
                text-xs font-semibold"
              >
                <Check size={16} />

                {studentCV
                  ? "Votre CV est prêt"
                  : "Veuillez enregistrer votre CV"}
              </div>

              <p className="text-xs text-[#526B72]">
                {isCompanyOffer
                  ? "En cliquant sur Postuler, votre CV structuré sera accessible à l'entreprise. Le statut initial sera « Reçue »."
                  : "Cette offre de démonstration permet de consulter le matching et de vérifier votre admissibilité."}
              </p>

              <button
                type="button"
                disabled={!canApply}
                onClick={handleApply}
                className="w-full bg-[#0B766C]
                  text-white rounded-lg py-3
                  text-[13px] font-semibold
                  flex items-center justify-center gap-2
                  disabled:opacity-50
                  disabled:cursor-not-allowed"
              >
                {alreadyApplied
                  ? "Candidature déjà envoyée"
                  : !offer.accessible
                    ? "Candidature non autorisée"
                    : !isCompanyOffer
                      ? "Offre de démonstration"
                      : !studentCV
                        ? "Enregistrer votre CV"
                        : "Postuler en un clic"}

                <ArrowRight size={16} />
              </button>

              <Link
                to="/etudiant/cv"
                className="w-full border border-[#B8DCD6]
                text-[#0B766C] text-center rounded-lg
                py-3 text-[13px] font-semibold"
              >
                Consulter mon CV
              </Link>
            </section>
          </div>
        </div>
      </div>

      {showConfirmation && (
        <ApplicationSuccessModal onClose={() => setShowConfirmation(false)} />
      )}
    </StudentLayout>
  );
}

export default StudentOfferDetailsPage;
