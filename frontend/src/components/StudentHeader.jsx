import { useCompanyOffers } from "../context/CompanyOffersContext";

function StudentHeader({ title }) {
  const { studentProfile } = useCompanyOffers();

  const initials = (
    studentProfile.firstName.charAt(0) + studentProfile.lastName.charAt(0)
  ).toUpperCase();

  return (
    <header
      className="min-h-[76px] bg-white
      border-b border-[#DCE9E8]
      flex items-center justify-between
      gap-4 py-4 px-[4%]"
    >
      {/* Chemin de navigation */}
      <div className="text-[13px] text-[#526B72]">
        Espace étudiant /{" "}
        <span className="font-bold text-petrole">{title}</span>
      </div>

      {/* Utilisateur */}
      <div className="flex items-center gap-3">
        <span
          className="text-xs font-semibold
          text-petrole hidden sm:block"
        >
          {studentProfile.firstName} {studentProfile.lastName}
        </span>

        <div
          className="w-9 h-9 rounded-full
          bg-[#DDF5F2] text-[#0B766C]
          flex items-center justify-center
          text-xs font-bold"
        >
          {initials}
        </div>
      </div>
    </header>
  );
}

export default StudentHeader;
