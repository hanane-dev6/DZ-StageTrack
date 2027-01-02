import { useState } from "react";
import { Link } from "react-router-dom";
import { GraduationCap, Check, ArrowLeft, ArrowRight } from "lucide-react";

import Logo from "../components/Logo";

// Style commun des champs
const inputStyle = `w-full h-[43px] rounded-lg
  border border-[#C8DBD9] px-3 text-[13px]
  bg-white outline-none focus:border-turquoise`;

// Composant réutilisable pour les champs
function Field({ label, name, type = "text", placeholder }) {
  return (
    <div>
      <label htmlFor={name} className="block text-xs font-semibold mb-1.5">
        {label}
      </label>

      <input
        id={name}
        name={name}
        type={type}
        placeholder={placeholder}
        className={inputStyle}
        required
      />
    </div>
  );
}

// Composant réutilisable pour les listes
function SelectField({ label, name, placeholder, options }) {
  return (
    <div>
      <label htmlFor={name} className="block text-xs font-semibold mb-1.5">
        {label}
      </label>

      <select
        id={name}
        name={name}
        className={inputStyle}
        defaultValue=""
        required
      >
        <option value="" disabled>
          {placeholder}
        </option>

        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </div>
  );
}

function StudentRegisterPage() {
  const [message, setMessage] = useState("");

  function handleSubmit(e) {
    e.preventDefault();

    const data = new FormData(e.currentTarget);

    if (data.get("password") !== data.get("confirmPassword")) {
      setMessage("Les mots de passe ne correspondent pas.");
      return;
    }

    setMessage("Formulaire validé. Le backend n'est pas encore connecté.");
  }

  return (
    <div className="min-h-screen bg-fond text-petrole">
      {/* Barre supérieure */}
      <header
        className="h-[76px] bg-white border-b
        border-[#DCE9E8] flex items-center
        justify-between px-[5%]"
      >
        <Logo />

        <Link
          to="/"
          className="flex items-center gap-2
          text-sm font-semibold text-[#0B766C]"
        >
          <ArrowLeft size={16} />
          Retour à l'accueil
        </Link>
      </header>

      <main
        className="grid md:grid-cols-[0.75fr_1.25fr]
        min-h-[620px] max-w-[1440px] mx-auto bg-white"
      >
        {/* Partie gauche */}
        <aside
          className="bg-petrole text-white
          px-[11%] py-[52px] flex flex-col
          justify-center gap-[22px]
          order-2 md:order-1"
        >
          <div
            className="w-[52px] h-[52px]
            rounded-xl bg-menthe text-[#0B766C]
            flex items-center justify-center"
          >
            <GraduationCap size={28} />
          </div>

          <h2 className="text-[32px] font-bold leading-tight">
            Préparez votre prochain stage.
          </h2>

          <p className="text-sm text-[#D6EDEB]">
            Votre compte vous permet de valoriser votre profil et de postuler
            aux offres de stage.
          </p>

          <ul
            className="space-y-3 text-[13px]
            text-[#D6EDEB]"
          >
            <li className="flex items-center gap-2">
              <Check size={16} className="text-menthe" />
              CV structuré
            </li>

            <li className="flex items-center gap-2">
              <Check size={16} className="text-menthe" />
              Matching des compétences
            </li>

            <li className="flex items-center gap-2">
              <Check size={16} className="text-menthe" />
              Suivi des candidatures
            </li>
          </ul>
        </aside>

        {/* Partie droite */}
        <section
          className="flex items-center justify-center
          px-[7%] pt-[30px] pb-9 order-1 md:order-2"
        >
          <div className="w-full max-w-[570px]">
            <Link
              to="/inscription"
              className="flex items-center gap-2
              text-xs font-bold text-[#0B766C] mb-3"
            >
              <ArrowLeft size={14} />
              Changer de type de compte
            </Link>

            <h1 className="text-[30px] font-bold">Inscription étudiant</h1>

            <p
              className="text-[13px] text-[#42646A]
              mt-2 mb-5"
            >
              Renseignez les informations nécessaires pour créer votre compte.
            </p>

            <form onSubmit={handleSubmit}>
              <div
                className="grid min-[421px]:grid-cols-2
                gap-x-[15px] gap-y-[14px]"
              >
                <Field label="Prénom" name="firstName" placeholder="Amine" />

                <Field label="Nom" name="lastName" placeholder="Ahmed" />

                <div className="col-span-full">
                  <Field
                    label="Adresse e-mail"
                    name="email"
                    type="email"
                    placeholder="exemple@email.com"
                  />
                </div>

                {/* Informations universitaires */}
                <h3
                  className="col-span-full border-t
                  border-[#DCE9E8] pt-3 text-xs font-bold"
                >
                  Informations universitaires
                </h3>

                <SelectField
                  label="Établissement"
                  name="university"
                  placeholder="Sélectionner un établissement"
                  options={[
                    "ESI Alger",
                    "Université d’Annaba",
                    "Université de Béjaïa",
                  ]}
                />

                <SelectField
                  label="Spécialité"
                  name="speciality"
                  placeholder="Sélectionner une spécialité"
                  options={["Informatique", "Génie logiciel", "Data Science"]}
                />

                <SelectField
                  label="Niveau d'études"
                  name="level"
                  placeholder="Sélectionner le niveau"
                  options={["1CS", "2CS", "3CS", "Licence", "Master"]}
                />

                {/* Sécurité du compte */}
                <h3
                  className="col-span-full border-t
                  border-[#DCE9E8] pt-3 text-xs font-bold"
                >
                  Sécurité du compte
                </h3>

                <Field
                  label="Mot de passe"
                  name="password"
                  type="password"
                  placeholder="Votre mot de passe"
                />

                <Field
                  label="Confirmer le mot de passe"
                  name="confirmPassword"
                  type="password"
                  placeholder="Répéter le mot de passe"
                />
              </div>

              {/* Bouton de création du compte */}
              <button
                type="submit"
                className="w-full min-h-[46px] mt-[18px]
                  bg-[#0B766C] text-white rounded-[9px]
                  text-sm font-semibold py-3
                  flex items-center justify-center gap-2
                  hover:bg-[#075F58]"
              >
                Créer mon compte
                <ArrowRight size={16} />
              </button>

              {message && (
                <p role="status" className="text-sm mt-3">
                  {message}
                </p>
              )}
            </form>

            <p
              className="text-center text-[13px]
              text-[#42646A] mt-3"
            >
              Déjà un compte ?{" "}
              <Link to="/connexion" className="text-[#0B766C] font-semibold">
                Se connecter
              </Link>
            </p>
          </div>
        </section>
      </main>

      {/* Pied de page */}
      <footer
        className="bg-white border-t
        border-[#DCE9E8] px-[5%] py-[14px]
        flex flex-wrap justify-between gap-2
        text-[11px] text-[#42646A]"
      >
        <span>DZ-StageTrack · Portail de stages & PFE</span>
        <span>Projet de génie logiciel</span>
      </footer>
    </div>
  );
}

export default StudentRegisterPage;
