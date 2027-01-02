import CompanySidebar from "../components/CompanySidebar";
import CompanyHeader from "../components/CompanyHeader";

function CompanyLayout({ title, children }) {
  return (
    <div
      className="min-h-screen bg-fond
      max-w-[1600px] mx-auto grid
      min-[701px]:grid-cols-[210px_minmax(0,1fr)]
      min-[1001px]:grid-cols-[246px_minmax(0,1fr)]"
    >
      {/* Menu latéral */}
      <CompanySidebar />

      {/* Partie principale */}
      <main className="min-w-0">
        <CompanyHeader title={title} />

        <div
          className="max-w-[1320px] mx-auto
          px-[4%] pt-[30px] pb-9"
        >
          {children}
        </div>
      </main>
    </div>
  );
}

export default CompanyLayout;
