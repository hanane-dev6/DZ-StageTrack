import { useState } from "react";
import { Link } from "react-router-dom";
import { Check } from "lucide-react";

import StudentLayout from "../layouts/StudentLayout";
import { useCompanyOffers } from "../context/CompanyOffersContext";
const inputStyle = `w-full h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 text-[13px] outline-none
  focus:border-turquoise`;

function Field({ label, children, full = false }) {
  return (
    <label className={full ? "col-span-full" : ""}>
      <span className="block text-xs font-semibold mb-1.5">{label}</span>

      {children}
    </label>
  );
}

function StudentProfilePage() {
  const { studentProfile, setStudentProfile, setStudentCV } =
    useCompanyOffers();

  const [profile, setProfile] = useState(studentProfile);

  const [message, setMessage] = useState("");

  // Modifier une information
  function updateField(name, value) {
    setProfile((previous) => ({
      ...previous,
      [name]: value,
    }));

    setMessage("");
  }

  // Enregistrement provisoire
  function handleSave(e) {
    e.preventDefault();

    setStudentProfile({ ...profile });

    setStudentCV((previous) =>
      previous
        ? {
            ...previous,
            cv: {
              ...previous.cv,
              ...profile,
            },
          }
        : previous,
    );

    setMessage("Vos modifications ont été enregistrées avec succès.");
  }
  // Initiales de l'étudiant
  const initials = (
    profile.firstName.trim().charAt(0) + profile.lastName.trim().charAt(0)
  ).toUpperCase();

  return (
    <StudentLayout title="Mon profil">
      <div className="flex flex-col gap-6">
        {/* Titre et bouton */}
        <section
          className="flex flex-wrap
          items-center justify-between gap-4"
        >
          <div>
            <h1
              className="text-[29px] font-bold
              text-[#153D4D]"
            >
              Mon profil
            </h1>

            <p className="text-sm text-[#526B72] mt-2">
              Gérez vos informations de compte et vos informations
              universitaires.
            </p>
          </div>

          <button
            type="submit"
            form="profile-form"
            className="bg-[#0B766C] text-white
              rounded-lg px-4 py-3 text-[13px]
              font-semibold flex items-center gap-2"
          >
            <Check size={17} />
            Enregistrer les modifications
          </button>
        </section>

        {/* Message de validation */}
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
          <form
            id="profile-form"
            onSubmit={handleSave}
            className="flex flex-col gap-4 min-w-0"
          >
            {/* Informations de compte */}
            <section
              className="bg-white border
              border-[#DCE9E8] rounded-xl p-5"
            >
              <h2 className="text-base font-bold mb-4">
                Informations de compte
              </h2>

              <div
                className="grid sm:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Prénom">
                  <input
                    className={inputStyle}
                    value={profile.firstName}
                    onChange={(e) => updateField("firstName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Nom">
                  <input
                    className={inputStyle}
                    value={profile.lastName}
                    onChange={(e) => updateField("lastName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Adresse e-mail" full>
                  <input
                    type="email"
                    className={inputStyle}
                    value={profile.email}
                    onChange={(e) => updateField("email", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Wilaya">
                  <input
                    className={inputStyle}
                    value={profile.wilaya}
                    onChange={(e) => updateField("wilaya", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Téléphone (facultatif)">
                  <input
                    type="tel"
                    className={inputStyle}
                    value={profile.phone}
                    onChange={(e) => updateField("phone", e.target.value)}
                  />
                </Field>
              </div>
            </section>

            {/* Informations universitaires */}
            <section
              className="bg-white border
              border-[#DCE9E8] rounded-xl p-5"
            >
              <h2 className="text-base font-bold mb-4">
                Informations universitaires
              </h2>

              <div
                className="grid sm:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Établissement" full>
                  <select
                    className={inputStyle}
                    value={profile.university}
                    onChange={(e) => updateField("university", e.target.value)}
                  >
                    <option>Université d’Annaba</option>
                    <option>ESI Alger</option>
                    <option>Université de Béjaïa</option>
                  </select>
                </Field>

                <Field label="Spécialité">
                  <select
                    className={inputStyle}
                    value={profile.speciality}
                    onChange={(e) => updateField("speciality", e.target.value)}
                  >
                    <option>Informatique</option>
                    <option>Génie logiciel</option>
                    <option>Data Science</option>
                  </select>
                </Field>

                <Field label="Niveau">
                  <select
                    className={inputStyle}
                    value={profile.level}
                    onChange={(e) => updateField("level", e.target.value)}
                  >
                    <option>1CS</option>
                    <option>2CS</option>
                    <option>3CS</option>
                    <option>Licence</option>
                    <option>Master</option>
                  </select>
                </Field>
              </div>
            </section>
          </form>

          {/* Carte du profil */}
          <aside
            className="bg-white border
            border-[#DCE9E8] rounded-[13px]
            p-5 flex flex-col gap-3"
          >
            <div className="flex items-center gap-3">
              <div
                className="w-[53px] h-[53px]
                rounded-full bg-[#DDF5F2]
                text-[#0B766C] font-bold text-[17px]
                flex items-center justify-center shrink-0"
              >
                {initials}
              </div>

              <div className="min-w-0">
                <h3 className="text-base font-bold break-words">
                  {profile.firstName} {profile.lastName}
                </h3>

                <p className="text-[13px] text-[#526B72]">Compte étudiant</p>
              </div>
            </div>

            <p className="text-[13px] text-[#526B72]">
              Votre établissement détermine l'admissibilité aux offres
              réservées.
            </p>

            <Link
              to="/etudiant/cv"
              className="border border-[#B8DCD6]
                text-center text-[#0B766C]
                rounded-lg py-3 text-[13px]
                font-semibold hover:bg-fond"
            >
              Consulter mon CV
            </Link>
          </aside>
        </div>
      </div>
    </StudentLayout>
  );
}

export default StudentProfilePage;
