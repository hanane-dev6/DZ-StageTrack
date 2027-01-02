import {
  useCompanyOffers,
  getCompanyInitials,
} from "../context/CompanyOffersContext";

function CompanyHeader({ title }) {
  const { companyProfile } = useCompanyOffers();

  const initials = getCompanyInitials(companyProfile.companyName);

  return (
    <header
      className="min-h-[76px] bg-white
      border-b border-[#DCE9E8]
      flex items-center justify-between
      gap-4 px-[4%] py-4"
    >
      {/* Chemin de navigation */}
      <div className="text-[13px] text-[#526B72]">
        Espace entreprise /{" "}
        <span className="font-bold text-petrole">{title}</span>
      </div>

      {/* Compte entreprise */}
      <div className="flex items-center gap-3">
        <span
          className="text-xs font-semibold
          text-petrole hidden sm:block"
        >
          {companyProfile.companyName}
        </span>

        <div
          className="w-9 h-9 rounded-full
          bg-[#DDF5F2] text-[#0B766C]
          flex items-center justify-center
          text-xs font-bold shrink-0"
        >
          {initials}
        </div>
      </div>
    </header>
  );
}

export default CompanyHeader;
