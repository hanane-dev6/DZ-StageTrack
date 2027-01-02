import { useState } from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";

import { Plus, X, ArrowRight } from "lucide-react";
import CompanyLayout from "../layouts/CompanyLayout";
import OfferSuccessModal from "../components/OfferSuccessModal";
import { useCompanyOffers } from "../context/CompanyOffersContext";

const inputStyle = `w-full min-h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 py-2.5 text-[13px] outline-none
  focus:border-turquoise`;

const secondaryStyle = `border border-[#B8DCD6]
  text-[#0B766C] rounded-lg px-4 py-3
  text-[13px] font-semibold hover:bg-fond`;

// Référentiel provisoire
const availableSkills = [
  "Python",
  "SQL",
  "Git",
  "React",
  "Java",
  "JavaScript",
  "HTML",
  "CSS",
  "C",
  "C++",
  "Figma",
];

function Field({ label, children, full = false }) {
  return (
    <label className={full ? "col-span-full" : ""}>
      <span className="block text-xs font-semibold mb-1.5">{label}</span>

      {children}
    </label>
  );
}

function Panel({ title, children }) {
  return (
    <section
      className="bg-white border
      border-[#DCE9E8] rounded-xl p-5"
    >
      <h2 className="text-base font-bold mb-4">{title}</h2>

      {children}
    </section>
  );
}

// Conversion des dates pour le formulaire
function toInputDate(date) {
  if (!date) return "";

  return date.split("/").reverse().join("-");
}

function OfferForm({ existingOffer }) {
  const navigate = useNavigate();

  const { setOffers } = useCompanyOffers();

  const isEditing = Boolean(existingOffer);
  const [showConfirmation, setShowConfirmation] = useState(false);
  const [form, setForm] = useState({
    title: existingOffer ? existingOffer.title : "Stage en développement web",

    location: existingOffer?.location || "Alger",

    duration: existingOffer?.duration || "3 mois",

    deadline: existingOffer
      ? toInputDate(existingOffer.deadline)
      : "2027-01-15",

    type: existingOffer?.type || "Stage",

    description: existingOffer
      ? existingOffer.description || ""
      : "Participer à la création d’une application web et à la gestion de sa base de données.",

    missions: existingOffer
      ? existingOffer.missions || ""
      : "Développer des fonctionnalités, tester et documenter.",
  });

  const [skills, setSkills] = useState(
    existingOffer
      ? existingOffer.skills || []
      : ["Python", "SQL", "Git", "React"],
  );

  const [newSkill, setNewSkill] = useState("");

  const [access, setAccess] = useState(existingOffer?.access || "all");

  const [universities, setUniversities] = useState(
    existingOffer?.universities || [],
  );

  const [message, setMessage] = useState("");

  // Modifier un champ
  function updateField(name, value) {
    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));

    setMessage("");
  }

  // Ajouter une compétence
  function addSkill() {
    const skill = availableSkills.find(
      (item) => item.toLowerCase() === newSkill.trim().toLowerCase(),
    );

    if (!skill) {
      setMessage("Sélectionnez une compétence du référentiel.");
      return;
    }

    if (!skills.includes(skill)) {
      setSkills([...skills, skill]);
    }

    setNewSkill("");
    setMessage("");
  }

  // Publier ou modifier une offre
  function handleSubmit(e) {
    e.preventDefault();

    if (skills.length === 0) {
      setMessage("Ajoutez au moins une compétence.");
      return;
    }

    if (access === "restricted" && universities.length === 0) {
      setMessage("Sélectionnez au moins un établissement.");
      return;
    }

    const offerData = {
      ...form,
      deadline: form.deadline.split("-").reverse().join("/"),
      skills,
      access,
      universities: access === "all" ? [] : universities,
    };

    if (isEditing) {
      setOffers((previous) =>
        previous.map((offer) =>
          offer.id === existingOffer.id ? { ...offer, ...offerData } : offer,
        ),
      );
    } else {
      setOffers((previous) => [
        ...previous,

        {
          ...offerData,
          id: Math.max(0, ...previous.map((offer) => offer.id)) + 1,
          applications: 0,
          status: "Publiée",
        },
      ]);
    }
    if (isEditing) {
      navigate("/entreprise/offres");
    } else {
      setShowConfirmation(true);
    }
  }

  return (
    <CompanyLayout title="Publier une offre">
      <div className="flex flex-col gap-6">
        {/* Titre */}
        <section>
          <h1 className="text-[29px] font-bold text-[#153D4D]">
            {isEditing ? "Modifier une offre" : "Publier une offre"}
          </h1>

          <p className="text-sm text-[#526B72] mt-2">
            Définissez votre besoin, les compétences recherchées et les
            établissements admis.
          </p>
        </section>

        {message && (
          <p
            role="status"
            className="bg-[#E5F6F2] text-[#0B766C]
              rounded-lg p-3 text-sm"
          >
            {message}
          </p>
        )}

        <div
          className="grid
          min-[1001px]:grid-cols-[1.5fr_0.8fr]
          gap-4 items-start"
        >
          {/* Formulaire */}
          <form onSubmit={handleSubmit} className="flex flex-col gap-4 min-w-0">
            {/* Informations sur le stage */}
            <Panel title="Informations sur le stage">
              <div
                className="grid sm:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Titre de l'offre" full>
                  <input
                    className={inputStyle}
                    value={form.title}
                    onChange={(e) => updateField("title", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Wilaya">
                  <select
                    className={inputStyle}
                    value={form.location}
                    onChange={(e) => updateField("location", e.target.value)}
                  >
                    <option>Alger</option>
                    <option>Annaba</option>
                    <option>Oran</option>
                    <option>Béjaïa</option>
                  </select>
                </Field>

                <Field label="Durée">
                  <input
                    className={inputStyle}
                    value={form.duration}
                    onChange={(e) => updateField("duration", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Date limite de candidature">
                  <input
                    type="date"
                    className={inputStyle}
                    value={form.deadline}
                    onChange={(e) => updateField("deadline", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Type de stage">
                  <select
                    className={inputStyle}
                    value={form.type}
                    onChange={(e) => updateField("type", e.target.value)}
                  >
                    <option>Stage</option>
                    <option>PFE</option>
                  </select>
                </Field>

                <Field label="Description" full>
                  <textarea
                    className={`${inputStyle} min-h-[72px]`}
                    value={form.description}
                    onChange={(e) => updateField("description", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Missions" full>
                  <textarea
                    className={`${inputStyle} min-h-[72px]`}
                    value={form.missions}
                    onChange={(e) => updateField("missions", e.target.value)}
                    required
                  />
                </Field>
              </div>
            </Panel>

            {/* Compétences exigées */}
            <Panel title="Compétences exigées">
              <div className="flex flex-wrap gap-2">
                {skills.map((skill) => (
                  <span
                    key={skill}
                    className="bg-[#DDF5F2]
                      text-[#0B766C] text-xs font-semibold
                      rounded-md px-2.5 py-1.5
                      flex items-center gap-2"
                  >
                    {skill}

                    <button
                      type="button"
                      aria-label={`Supprimer ${skill}`}
                      onClick={() =>
                        setSkills(skills.filter((item) => item !== skill))
                      }
                    >
                      <X size={13} />
                    </button>
                  </span>
                ))}
              </div>

              <div className="flex flex-wrap gap-2 mt-3">
                <input
                  list="offer-skills"
                  aria-label="Rechercher une compétence"
                  className={`${inputStyle} flex-1 min-w-[100px]`}
                  placeholder="Rechercher une compétence"
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                />

                <datalist id="offer-skills">
                  {availableSkills
                    .filter((skill) => !skills.includes(skill))
                    .map((skill) => (
                      <option key={skill} value={skill} />
                    ))}
                </datalist>

                <button
                  type="button"
                  onClick={addSkill}
                  className={`${secondaryStyle}
                    flex items-center gap-1`}
                >
                  <Plus size={15} />
                  Ajouter
                </button>
              </div>
            </Panel>

            {/* Établissements autorisés */}
            <Panel title="Établissements autorisés">
              <div className="flex flex-col gap-3">
                <label
                  className="flex items-center gap-2
                  text-[13px]"
                >
                  <input
                    type="radio"
                    name="access"
                    checked={access === "all"}
                    onChange={() => setAccess("all")}
                    className="accent-[#0B766C]"
                  />
                  Tous les établissements peuvent postuler
                </label>

                <label
                  className="flex items-center gap-2
                  text-[13px]"
                >
                  <input
                    type="radio"
                    name="access"
                    checked={access === "restricted"}
                    onChange={() => setAccess("restricted")}
                    className="accent-[#0B766C]"
                  />
                  Restreindre aux établissements partenaires
                </label>

                <Field label="Liste des établissements (si restriction)">
                  {access === "restricted" ? (
                    <select
                      multiple
                      className={`${inputStyle} min-h-[110px]`}
                      value={universities}
                      onChange={(e) =>
                        setUniversities(
                          Array.from(
                            e.target.selectedOptions,
                            (option) => option.value,
                          ),
                        )
                      }
                    >
                      <option>ESI Alger</option>
                      <option>Université d’Annaba</option>
                      <option>Université de Béjaïa</option>
                      <option>USTHB</option>
                    </select>
                  ) : (
                    <select disabled className={`${inputStyle} opacity-50`}>
                      <option>Sélectionner des établissements</option>
                    </select>
                  )}
                </Field>
              </div>
            </Panel>

            {/* Boutons */}
            <div
              className="flex flex-wrap
              justify-end gap-3"
            >
              <Link to="/entreprise/offres" className={secondaryStyle}>
                Annuler
              </Link>

              <button
                type="submit"
                className="bg-[#0B766C] text-white
                  rounded-lg px-4 py-3 text-[13px]
                  font-semibold flex items-center gap-2"
              >
                {isEditing
                  ? "Enregistrer les modifications"
                  : "Publier l'offre"}

                <ArrowRight size={17} />
              </button>
            </div>
          </form>

          {/* Conseils */}
          <aside
            className="bg-white border
            border-[#DCE9E8] rounded-[13px] p-5
            flex flex-col gap-3"
          >
            <h2 className="text-[17px] font-bold">Avant de publier</h2>

            <ul
              className="list-disc pl-5 space-y-2
              text-[13px] text-[#526B72]"
            >
              <li>Précisez le titre, la durée et la date limite.</li>

              <li>Choisissez les compétences requises dans le référentiel.</li>

              <li>
                Si nécessaire, sélectionnez les établissements partenaires.
              </li>
            </ul>

            <div
              className="bg-[#E5F6F2]
              border border-[#CFE8E2]
              text-[#0B766C] rounded-lg p-3 text-[13px]"
            >
              Le score dépend des compétences exigées. La restriction
              d'établissement est vérifiée séparément.
            </div>
          </aside>
        </div>
      </div>
      {showConfirmation && (
        <OfferSuccessModal onClose={() => setShowConfirmation(false)} />
      )}
    </CompanyLayout>
  );
}

function CompanyPublishOfferPage() {
  const [searchParams] = useSearchParams();

  const { offers } = useCompanyOffers();

  const editingId = searchParams.get("modifier");

  const existingOffer = offers.find((offer) => offer.id === Number(editingId));
  const [showConfirmation, setShowConfirmation] = useState(false);
  if (editingId && (!existingOffer || existingOffer.status !== "Publiée")) {
    return (
      <CompanyLayout title="Publier une offre">
        <p>Cette offre ne peut pas être modifiée.</p>

        <Link to="/entreprise/offres" className="text-[#0B766C] font-semibold">
          Retour aux offres
        </Link>
      </CompanyLayout>
    );
  }

  return <OfferForm key={editingId || "new"} existingOffer={existingOffer} />;
}

export default CompanyPublishOfferPage;
