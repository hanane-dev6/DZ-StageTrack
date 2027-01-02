import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  ClipboardList,
  PlusSquare,
  FileText,
  Building2,
  LogOut,
} from "lucide-react";

import { useState } from "react";
import LogoutModal from "./LogoutModal";
import Logo from "./Logo";

import {
  useCompanyOffers,
  getCompanyInitials,
} from "../context/CompanyOffersContext";

const menuItems = [
  {
    label: "Tableau de bord",
    path: "/entreprise/tableau-de-bord",
    icon: LayoutDashboard,
  },
  {
    label: "Mes offres",
    path: "/entreprise/offres",
    icon: ClipboardList,
  },
  {
    label: "Publier une offre",
    path: "/entreprise/publier-offre",
    icon: PlusSquare,
  },
  {
    label: "Candidatures reçues",
    path: "/entreprise/candidatures",
    icon: FileText,
  },
  {
    label: "Profil entreprise",
    path: "/entreprise/profil",
    icon: Building2,
  },
];

function CompanySidebar() {
  const [showLogout, setShowLogout] = useState(false);

  const { companyProfile } = useCompanyOffers();

  const initials = getCompanyInitials(companyProfile.companyName);

  return (
    <aside
      className="w-full min-w-0 bg-white
      border-r border-[#DCE9E8] px-[18px] py-[25px]
      flex flex-col gap-8
      max-[700px]:gap-3 max-[700px]:py-3"
    >
      {/* Logo */}
      <div className="px-1">
        <Logo />
      </div>

      {/* Navigation */}
      <nav aria-label="Menu entreprise">
        <h2
          className="text-[11px] font-semibold
          tracking-wider text-[#648083] uppercase
          px-[11px] pb-[10px]"
        >
          Espace entreprise
        </h2>

        <div
          className="flex flex-col gap-[6px]
          max-[700px]:flex-row
          max-[700px]:overflow-x-auto"
        >
          {menuItems.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-[11px]
                py-3 rounded-lg text-[13px]
                whitespace-nowrap transition-colors ${
                  isActive
                    ? "bg-[#D8F4EF] text-[#0B766C] font-bold"
                    : "text-[#526B72] hover:bg-fond"
                }`
              }
            >
              <Icon size={20} className="shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </div>
      </nav>

      {/* Compte entreprise */}
      <div className="mt-auto flex flex-col gap-3">
        <div
          className="flex items-center gap-[10px]
          border-t border-[#DCE9E8] py-3 px-2"
        >
          <div
            className="w-[39px] h-[39px]
            rounded-full bg-[#DDF5F2]
            text-[#0B766C] font-bold shrink-0
            flex items-center justify-center"
          >
            {initials}
          </div>

          <div className="min-w-0">
            <p className="text-[13px] font-bold break-words">
              {companyProfile.companyName}
            </p>

            <p className="text-xs text-[#526B72]">Entreprise</p>
          </div>
        </div>

        {/* Déconnexion */}
        <button
          onClick={() => setShowLogout(true)}
          className="flex items-center gap-3 px-[11px]
            py-3 text-[13px] rounded-lg
            text-[#526B72] hover:bg-fond"
        >
          <LogOut size={20} />
          Déconnexion
        </button>
      </div>

      {showLogout && <LogoutModal onClose={() => setShowLogout(false)} />}
    </aside>
  );
}

export default CompanySidebar;
