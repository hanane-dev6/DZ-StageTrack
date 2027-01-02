import { Link } from "react-router-dom";
import {
  GraduationCap,
  Building2,
  ArrowLeft,
  ArrowRight,
  Check,
} from "lucide-react";

import Logo from "../components/Logo";

function RegisterChoicePage() {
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

      {/* Contenu principal */}
      <main
        className="max-w-[1000px] mx-auto
        px-8 pt-[58px] pb-[42px]"
      >
        <h1
          className="text-[34px] font-bold
          tracking-tight text-center"
        >
          Créez votre compte
        </h1>

        <p
          className="text-center text-[#42646A]
          text-[15px] mt-3 mb-[30px]"
        >
          Choisissez le type de compte qui correspond à votre besoin.
        </p>

        <div className="grid md:grid-cols-2 gap-[22px]">
          {/* Carte étudiant */}
          <article
            className="bg-white border
            border-[#CFE3E1] rounded-[15px]
            p-7 flex flex-col gap-4"
          >
            <div
              className="w-[54px] h-[54px]
              bg-menthe text-[#0B766C] rounded-xl
              flex items-center justify-center"
            >
              <GraduationCap size={28} />
            </div>

            <h2 className="text-[23px] font-bold">Je suis étudiant</h2>

            <p className="text-sm text-[#42646A]">
              Je recherche un stage ou un projet de fin d'études.
            </p>

            <ul
              className="space-y-2 text-[13px]
              text-[#42646A] mb-2"
            >
              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Créer mon CV en ligne
              </li>

              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Découvrir les offres adaptées à mes compétences
              </li>

              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Suivre mes candidatures
              </li>
            </ul>

            <Link
              to="/inscription/etudiant"
              className="mt-auto bg-[#0B766C]
              text-white rounded-[9px] min-h-[46px]
              px-4 py-3 text-sm font-semibold
              flex items-center justify-center gap-2"
            >
              Créer un compte étudiant
              <ArrowRight size={16} />
            </Link>
          </article>

          {/* Carte entreprise */}
          <article
            className="bg-white border
            border-[#CFE3E1] rounded-[15px]
            p-7 flex flex-col gap-4"
          >
            <div
              className="w-[54px] h-[54px]
              bg-menthe text-[#0B766C] rounded-xl
              flex items-center justify-center"
            >
              <Building2 size={28} />
            </div>

            <h2 className="text-[23px] font-bold">Je suis une entreprise</h2>

            <p className="text-sm text-[#42646A]">
              Je recherche des étudiants pour mes offres de stage.
            </p>

            <ul
              className="space-y-2 text-[13px]
              text-[#42646A] mb-2"
            >
              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Publier mes offres
              </li>

              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Consulter les CV des candidats
              </li>

              <li className="flex items-center gap-2">
                <Check size={16} className="text-turquoise" />
                Gérer les candidatures reçues
              </li>
            </ul>

            <Link
              to="/inscription/entreprise"
              className="mt-auto border border-[#0B766C]
              text-[#0B766C] bg-white rounded-[9px]
              min-h-[46px] px-4 py-3 text-sm font-semibold
              flex items-center justify-center gap-2"
            >
              Créer un compte entreprise
              <ArrowRight size={16} />
            </Link>
          </article>
        </div>

        <p
          className="text-center text-[13px]
          text-[#42646A] mt-6"
        >
          Déjà un compte ?{" "}
          <Link to="/connexion" className="font-semibold text-[#0B766C]">
            Se connecter
          </Link>
        </p>
      </main>

      {/* Pied de page */}
      <footer
        className="bg-white border-t
        border-[#DCE9E8] px-[5%] py-[14px]
        flex flex-wrap justify-between gap-2
        text-[11px] text-[#42646A]"
      >
        <span> DZ-StageTrack · Portail de stages & PFE </span>
        <span>Projet de génie logiciel</span>
      </footer>
    </div>
  );
}

export default RegisterChoicePage;
