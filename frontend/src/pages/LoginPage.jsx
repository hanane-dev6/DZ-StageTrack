import { useState } from "react";
import { Link } from "react-router-dom";
import {
  Mail,
  Lock,
  Eye,
  EyeOff,
  ArrowRight,
  ArrowLeft,
  GraduationCap,
  Building2,
} from "lucide-react";

import Logo from "../components/Logo";

function LoginPage() {
  const [showPassword, setShowPassword] = useState(false);

  return (
    <div className="min-h-screen bg-white text-petrole">
      {/* Barre supérieure */}
      <header
        className="flex items-center justify-between
        px-[5%] py-[18px] border-b border-[#DCE9E8]"
      >
        <Logo />

        <Link
          to="/"
          className="flex items-center gap-2
          text-[#0B766C] text-sm font-semibold"
        >
          <ArrowLeft size={16} />
          Retour à l'accueil
        </Link>
      </header>

      <main
        className="grid md:grid-cols-[0.92fr_1.08fr]
        min-h-[540px]"
      >
        {/* Partie gauche */}
        <section
          className="bg-petrole text-white
          flex flex-col justify-center gap-6
          px-[10%] py-12"
        >
          <h2 className="text-[39px] font-bold leading-tight">
            Votre avenir commence <span className="text-menthe">ici.</span>
          </h2>

          <p className="text-[#D6EDEB] text-sm max-w-[350px]">
            Un espace pour rapprocher les étudiants et les entreprises, partout
            en Algérie.
          </p>

          {/* Étudiants */}
          <div
            className="flex items-center gap-3
            border-t border-white/20 pt-4"
          >
            <div
              className="bg-[#DDF5F2] text-petrole
              w-[38px] h-[38px] rounded-lg
              flex items-center justify-center shrink-0"
            >
              <GraduationCap size={22} />
            </div>

            <div>
              <h3 className="font-semibold text-sm">Étudiants</h3>
              <p className="text-xs text-[#D6EDEB]">
                Trouvez des stages adaptés à vos compétences.
              </p>
            </div>
          </div>

          {/* Entreprises */}
          <div
            className="flex items-center gap-3
            border-t border-white/20 pt-4"
          >
            <div
              className="bg-[#DDF5F2] text-petrole
              w-[38px] h-[38px] rounded-lg
              flex items-center justify-center shrink-0"
            >
              <Building2 size={22} />
            </div>

            <div>
              <h3 className="font-semibold text-sm">Entreprises</h3>
              <p className="text-xs text-[#D6EDEB]">
                Retrouvez les candidats qui répondent à vos besoins.
              </p>
            </div>
          </div>
        </section>

        {/* Partie droite : formulaire */}
        <section
          className="flex items-center justify-center
          px-[8%] py-10"
        >
          <div className="w-full max-w-[390px]">
            <h1 className="text-[30px] font-bold">Bienvenue !</h1>

            <p className="text-[#42646A] text-sm mt-2 mb-7">
              Connectez-vous à votre compte DZ-StageTrack.
            </p>

            <form onSubmit={(e) => e.preventDefault()}>
              {/* Adresse e-mail */}
              <div className="mb-5">
                <label
                  htmlFor="email"
                  className="block text-sm font-semibold mb-2"
                >
                  Adresse e-mail
                </label>

                <div
                  className="flex items-center gap-3
                  border border-[#C8DBD9] rounded-lg
                  px-3 h-12 focus-within:border-turquoise"
                >
                  <Mail size={18} className="text-[#42646A]" />

                  <input
                    id="email"
                    type="email"
                    placeholder="exemple@email.com"
                    className="w-full outline-none text-sm"
                    required
                  />
                </div>
              </div>

              {/* Mot de passe */}
              <div className="mb-5">
                <label
                  htmlFor="password"
                  className="block text-sm font-semibold mb-2"
                >
                  Mot de passe
                </label>

                <div
                  className="flex items-center gap-3
                  border border-[#C8DBD9] rounded-lg
                  px-3 h-12 focus-within:border-turquoise"
                >
                  <Lock size={18} className="text-[#42646A]" />

                  <input
                    id="password"
                    type={showPassword ? "text" : "password"}
                    placeholder="Votre mot de passe"
                    className="w-full min-w-0 outline-none text-sm"
                    required
                  />

                  <button
                    type="button"
                    aria-label={
                      showPassword
                        ? "Masquer le mot de passe"
                        : "Afficher le mot de passe"
                    }
                    onClick={() => setShowPassword(!showPassword)}
                  >
                    {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                  </button>
                </div>
              </div>

              {/* Bouton connexion */}
              <button
                type="submit"
                className="w-full bg-[#0B766C] text-white
                  rounded-lg py-3 font-semibold text-sm
                  flex items-center justify-center gap-2
                  hover:bg-[#075F58] transition-colors"
              >
                Se connecter
                <ArrowRight size={18} />
              </button>
            </form>

            <p
              className="text-center text-sm
              text-[#42646A] mt-5"
            >
              Pas encore de compte ?{" "}
              <Link to="/inscription" className="text-[#0B766C] font-semibold">
                S'inscrire
              </Link>
            </p>
          </div>
        </section>
      </main>

      {/* Pied de page */}
      <footer
        className="flex flex-wrap justify-between gap-2
        px-[5%] py-4 border-t border-[#DCE9E8]
        text-xs text-[#42646A]"
      >
        <span>DZ-StageTrack · Portail de stages & PFE</span>
        <span>Projet de génie logiciel</span>
      </footer>
    </div>
  );
}

export default LoginPage;
