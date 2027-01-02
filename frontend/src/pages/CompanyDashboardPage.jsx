import { Link } from "react-router-dom";
import { Plus, ClipboardList, FileText, CalendarDays } from "lucide-react";

import CompanyLayout from "../layouts/CompanyLayout";
import { useCompanyOffers } from "../context/CompanyOffersContext";

const statusColors = {
  Publiée: "bg-[#E1F5EA] text-[#197548]",
  Clôturée: "bg-[#EDF1F2] text-[#526B72]",
  Reçue: "bg-[#E6F1F5] text-[#286679]",
  "En étude": "bg-[#FFF1D5] text-[#926510]",
  Entretien: "bg-[#F1ECFB] text-[#7054A2]",
  Acceptée: "bg-[#E1F5EA] text-[#197548]",
  Refusée: "bg-[#FBE8E8] text-[#9A4545]",
};

// Composant réutilisable des statuts
function StatusBadge({ status }) {
  return (
    <span
      className={`inline-flex items-center gap-1.5
      px-2 py-1 rounded-md text-[11px]
      font-bold whitespace-nowrap ${statusColors[status]}`}
    >
      <span
        className="w-1.5 h-1.5
        rounded-full bg-current"
      />

      {status}
    </span>
  );
}

function CompanyDashboardPage() {
  const { offers, candidates, companyProfile } = useCompanyOffers();

  const stats = [
    {
      number: offers.filter((offer) => offer.status === "Publiée").length,
      label: "Offres actives",
      icon: ClipboardList,
    },
    {
      number: candidates.length,
      label: "Candidatures reçues",
      icon: FileText,
    },
    {
      number: candidates.filter((candidate) => candidate.status === "Entretien")
        .length,
      label: "Entretien",
      icon: CalendarDays,
    },
  ];

  const latestCandidates = [...candidates]
    .sort((a, b) =>
      (b.date || "")
        .split("/")
        .reverse()
        .join("-")
        .localeCompare((a.date || "").split("/").reverse().join("-")),
    )
    .slice(0, 3)
    .map((candidate) => ({
      ...candidate,
      offer:
        offers.find((offer) => offer.id === candidate.offerId)?.title ||
        "Offre indisponible",
    }));

  return (
    <CompanyLayout title="Tableau de bord">
      <div className="flex flex-col gap-6">
        {/* Message de bienvenue */}
        <section
          className="flex flex-wrap items-center
          justify-between gap-4"
        >
          <div>
            <h1
              className="text-[29px] font-bold
              text-[#153D4D]"
            >
              Bonjour, {companyProfile.companyName} !
            </h1>

            <p className="text-sm text-[#526B72] mt-2">
              Gérez vos offres de stage et retrouvez les candidatures reçues.
            </p>
          </div>

          <Link
            to="/entreprise/publier-offre"
            className="bg-[#0B766C] text-white
              rounded-lg px-4 py-3 text-[13px]
              font-semibold flex items-center gap-2"
          >
            <Plus size={17} />
            Publier une offre
          </Link>
        </section>

        {/* Statistiques */}
        <section className="grid md:grid-cols-3 gap-[14px]">
          {stats.map(({ number, label, icon: Icon }) => (
            <article
              key={label}
              className="bg-white border border-[#DCE9E8]
                rounded-xl p-[17px]
                flex items-center gap-3"
            >
              <div
                className="w-[45px] h-[45px]
                bg-[#DDF5F2] text-[#0B766C]
                rounded-[10px] shrink-0
                flex items-center justify-center"
              >
                <Icon size={22} />
              </div>

              <div>
                <p className="text-[28px] font-bold leading-none">{number}</p>

                <p className="text-xs text-[#526B72] mt-1">{label}</p>
              </div>
            </article>
          ))}
        </section>

        {/* Tableau des offres */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <div
            className="flex flex-wrap items-center
            justify-between gap-3 mb-4"
          >
            <h2 className="text-[17px] font-bold">Mes offres</h2>

            <Link
              to="/entreprise/offres"
              className="text-xs font-semibold
                text-[#0B766C]"
            >
              Toutes mes offres →
            </Link>
          </div>

          <div className="overflow-x-auto">
            <table
              className="w-full min-w-[650px]
              text-left text-[13px]"
            >
              <thead
                className="bg-[#F4F8F7]
                text-[#526B72] text-[11px]"
              >
                <tr>
                  <th className="p-3">Titre / Lieu</th>
                  <th className="p-3">Statut</th>
                  <th className="p-3">Candidatures</th>
                  <th className="p-3">Clôture</th>
                  <th className="p-3">Action</th>
                </tr>
              </thead>

              <tbody>
                {offers.map((offer) => (
                  <tr
                    key={offer.id}
                    className="border-b border-[#DCE9E8]
                      last:border-b-0"
                  >
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">{offer.title}</p>

                      <p className="text-xs text-[#526B72]">
                        {offer.location} · {offer.duration}
                      </p>
                    </td>

                    <td className="p-3">
                      <StatusBadge status={offer.status} />
                    </td>

                    <td className="p-3">
                      {
                        candidates.filter(
                          (candidate) => candidate.offerId === offer.id,
                        ).length
                      }
                    </td>

                    <td className="p-3">{offer.deadline}</td>

                    <td className="p-3">
                      <Link
                        to={`/entreprise/candidatures?offre=${offer.id}`}
                        className="text-xs font-semibold
                          text-[#0B766C] whitespace-nowrap"
                      >
                        Candidatures →
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>

        {/* Dernières candidatures */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <div
            className="flex flex-wrap items-center
            justify-between gap-3 mb-4"
          >
            <h2 className="text-[17px] font-bold">Dernières candidatures</h2>

            <Link
              to="/entreprise/candidatures"
              className="text-xs font-semibold text-[#0B766C]"
            >
              Toutes les candidatures →
            </Link>
          </div>

          <div className="overflow-x-auto">
            <table
              className="w-full min-w-[650px]
              text-left text-[13px]"
            >
              <thead
                className="bg-[#F4F8F7]
                text-[#526B72] text-[11px]"
              >
                <tr>
                  <th className="p-3">Candidat</th>
                  <th className="p-3">Offre</th>
                  <th className="p-3">Matching</th>
                  <th className="p-3">Statut</th>
                  <th className="p-3">Action</th>
                </tr>
              </thead>

              <tbody>
                {latestCandidates.map((candidate) => (
                  <tr
                    key={candidate.id}
                    className="border-b border-[#DCE9E8]
                      last:border-b-0"
                  >
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">
                        {candidate.name}
                      </p>

                      <p className="text-xs text-[#526B72]">
                        {candidate.university}
                      </p>
                    </td>

                    <td className="p-3">{candidate.offer}</td>

                    <td className="p-3">
                      {candidate.matching == null
                        ? "—"
                        : `${candidate.matching} %`}
                    </td>

                    <td className="p-3">
                      <StatusBadge status={candidate.status} />
                    </td>

                    <td className="p-3">
                      <Link
                        to={`/entreprise/candidatures/${candidate.id}/cv`}
                        className="text-xs font-semibold
                          text-[#0B766C] whitespace-nowrap"
                      >
                        Consulter CV
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </CompanyLayout>
  );
}

export default CompanyDashboardPage;
