import { NavLink, Link } from "react-router-dom";
import {
  LayoutDashboard,
  Search,
  ClipboardList,
  FileText,
  UserCircle,
  LogOut,
} from "lucide-react";

import { useState } from "react";
import LogoutModal from "./LogoutModal";
import Logo from "./Logo";
import { useCompanyOffers } from "../context/CompanyOffersContext";
// Les cinq rubriques du menu
const menuItems = [
  {
    label: "Tableau de bord",
    path: "/etudiant/tableau-de-bord",
    icon: LayoutDashboard,
  },
  {
    label: "Offres de stage",
    path: "/etudiant/offres",
    icon: Search,
  },
  {
    label: "Mes candidatures",
    path: "/etudiant/candidatures",
    icon: ClipboardList,
  },
  {
    label: "Mon CV",
    path: "/etudiant/cv",
    icon: FileText,
  },
  {
    label: "Mon profil",
    path: "/etudiant/profil",
    icon: UserCircle,
  },
];

function StudentSidebar() {
  const [showLogout, setShowLogout] = useState(false);
  const { studentProfile } = useCompanyOffers();

  const initials = (
    studentProfile.firstName.charAt(0) + studentProfile.lastName.charAt(0)
  ).toUpperCase();
  return (
    <aside
      className="w-[246px] bg-white
      border-r border-[#DCE9E8] px-[18px] py-[25px]
      flex flex-col gap-8 shrink-0"
    >
      {/* Logo */}
      <div className="px-1">
        <Logo />
      </div>

      {/* Navigation */}
      <nav aria-label="Menu étudiant">
        <h2
          className="text-[11px] font-semibold
          tracking-wider text-[#648083] uppercase
          px-[11px] pb-[10px]"
        >
          Espace étudiant
        </h2>

        <div className="flex flex-col gap-[6px]">
          {menuItems.map(({ label, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              className={({ isActive }) =>
                `flex items-center gap-3 px-[11px]
                py-3 rounded-lg text-[13px]
                transition-colors ${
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

      {/* Compte utilisateur */}
      <div className="mt-auto flex flex-col gap-3">
        <div
          className="flex items-center gap-[10px]
          border-t border-[#DCE9E8] py-3 px-2"
        >
          <div
            className="w-[39px] h-[39px]
            rounded-full bg-[#DDF5F2] text-[#0B766C]
            font-bold flex items-center justify-center
            shrink-0"
          >
            {initials}
          </div>

          <div>
            <p className="text-[13px] font-bold">
              {studentProfile.firstName} {studentProfile.lastName}
            </p>

            <p className="text-xs text-[#526B72]">Étudiant</p>
          </div>
        </div>

        {/* Déconnexion */}
        <button
          onClick={() => setShowLogout(true)}
          className="flex items-center gap-3
            px-[11px] py-3 text-[13px]
            rounded-lg text-[#526B72] hover:bg-fond"
        >
          <LogOut size={20} />
          Déconnexion
        </button>
      </div>
      {showLogout && <LogoutModal onClose={() => setShowLogout(false)} />}
    </aside>
  );
}

export default StudentSidebar;
