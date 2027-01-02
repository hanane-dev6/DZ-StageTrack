import { useState } from "react";
import { Link } from "react-router-dom";
import { Check } from "lucide-react";

import CompanyLayout from "../layouts/CompanyLayout";

import {
  useCompanyOffers,
  getCompanyInitials,
} from "../context/CompanyOffersContext";

const inputStyle = `w-full min-h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 py-2.5 text-[13px] outline-none
  focus:border-turquoise`;

function Field({ label, children, full = false }) {
  return (
    <label className={full ? "col-span-full" : ""}>
      <span className="block text-xs font-semibold mb-1.5">{label}</span>

      {children}
    </label>
  );
}

function CompanyProfilePage() {
  const { companyProfile, setCompanyProfile } = useCompanyOffers();

  const [profile, setProfile] = useState({
    ...companyProfile,
  });

  const [message, setMessage] = useState("");

  // Modifier une information
  function updateField(name, value) {
    setProfile((previous) => ({
      ...previous,
      [name]: value,
    }));

    setMessage("");
  }

  // Enregistrer les modifications
  function handleSave(e) {
    e.preventDefault();

    setCompanyProfile({ ...profile });

    setMessage("Vos modifications ont été enregistrées avec succès.");
  }

  // Initiales de l'entreprise
  const initials = getCompanyInitials(profile.companyName);

  return (
    <CompanyLayout title="Profil entreprise">
      <div className="flex flex-col gap-6">
        {/* Titre */}
        <section
          className="flex flex-wrap
          items-center justify-between gap-4"
        >
          <div>
            <h1 className="text-[29px] font-bold text-[#153D4D]">
              Profil entreprise
            </h1>

            <p className="text-sm text-[#526B72] mt-2">
              Maintenez à jour vos informations de recrutement.
            </p>
          </div>

          <button
            type="submit"
            form="company-profile-form"
            className="bg-[#0B766C] text-white
              rounded-lg px-4 py-3 text-[13px]
              font-semibold flex items-center gap-2"
          >
            <Check size={17} />
            Enregistrer les modifications
          </button>
        </section>

        {/* Message */}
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
            id="company-profile-form"
            onSubmit={handleSave}
            className="flex flex-col gap-4 min-w-0"
          >
            {/* Informations de l'entreprise */}
            <section
              className="bg-white border
              border-[#DCE9E8] rounded-xl p-5"
            >
              <h2 className="text-base font-bold mb-4">
                Informations de l'entreprise
              </h2>

              <div
                className="grid sm:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Nom de l'entreprise" full>
                  <input
                    className={inputStyle}
                    value={profile.companyName}
                    onChange={(e) => updateField("companyName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Wilaya">
                  <select
                    className={inputStyle}
                    value={profile.wilaya}
                    onChange={(e) => updateField("wilaya", e.target.value)}
                  >
                    <option>Alger</option>
                    <option>Annaba</option>
                    <option>Oran</option>
                    <option>Béjaïa</option>
                  </select>
                </Field>

                <Field label="Secteur d'activité">
                  <input
                    className={inputStyle}
                    value={profile.sector}
                    onChange={(e) => updateField("sector", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Adresse" full>
                  <input
                    className={inputStyle}
                    value={profile.address}
                    onChange={(e) => updateField("address", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Description" full>
                  <textarea
                    className={`${inputStyle} min-h-[72px]`}
                    value={profile.description}
                    onChange={(e) => updateField("description", e.target.value)}
                    required
                  />
                </Field>
              </div>
            </section>

            {/* Informations de contact */}
            <section
              className="bg-white border
              border-[#DCE9E8] rounded-xl p-5"
            >
              <h2 className="text-base font-bold mb-4">
                Informations de contact
              </h2>

              <div
                className="grid sm:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Prénom du recruteur">
                  <input
                    className={inputStyle}
                    value={profile.firstName}
                    onChange={(e) => updateField("firstName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Nom du recruteur">
                  <input
                    className={inputStyle}
                    value={profile.lastName}
                    onChange={(e) => updateField("lastName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="E-mail professionnel" full>
                  <input
                    type="email"
                    className={inputStyle}
                    value={profile.email}
                    onChange={(e) => updateField("email", e.target.value)}
                    required
                  />
                </Field>
              </div>
            </section>
          </form>

          {/* Carte de l'entreprise */}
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
                  {profile.companyName}
                </h3>

                <p className="text-[13px] text-[#526B72]">Compte entreprise</p>
              </div>
            </div>

            <p className="text-[13px] text-[#526B72]">
              Les informations de votre entreprise sont présentées avec vos
              offres de stage.
            </p>

            <Link
              to="/entreprise/offres"
              className="border border-[#B8DCD6]
                text-[#0B766C] text-center rounded-lg
                py-3 text-[13px] font-semibold
                hover:bg-fond"
            >
              Voir mes offres
            </Link>
          </aside>
        </div>
      </div>
    </CompanyLayout>
  );
}

export default CompanyProfilePage;
