import { useState } from "react";
import { Link } from "react-router-dom";
import { useCompanyOffers } from "../context/CompanyOffersContext";

import {
  Search,
  ClipboardList,
  Clock,
  CalendarDays,
  Check,
} from "lucide-react";

import StudentLayout from "../layouts/StudentLayout";

// Candidatures de démonstration
const demoApplications = [
  {
    id: 2,
    title: "Développement backend",
    company: "Tech Horizon",
    date: "20/12/2026",
    matching: 75,
    status: "Reçue",
  },
  {
    id: 3,
    title: "Analyse de données",
    company: "Insight Lab",
    date: "18/12/2026",
    matching: 100,
    status: "En étude",
  },
  {
    id: 4,
    title: "Développement logiciel",
    company: "Atlas Solutions",
    date: "15/12/2026",
    matching: 75,
    status: "Entretien",
  },
];

// Couleurs des statuts
const statusColors = {
  Reçue: "bg-[#E6F1F5] text-[#286679]",
  "En étude": "bg-[#FFF1D5] text-[#926510]",
  Entretien: "bg-[#F1ECFB] text-[#7054A2]",
  Acceptée: "bg-[#E1F5EA] text-[#197548]",
  Refusée: "bg-[#FBE8E8] text-[#9A4545]",
};

const statusSteps = {
  Reçue: 0,
  "En étude": 1,
  Entretien: 2,
  Acceptée: 3,
  Refusée: 3,
};

const steps = ["Reçue", "En étude", "Entretien", "Décision"];

const inputStyle = `w-full h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 text-[13px] outline-none
  focus:border-turquoise`;

// Classement chronologique
function sortByDate(a, b) {
  return (b.date || "")
    .split("/")
    .reverse()
    .join("-")
    .localeCompare((a.date || "").split("/").reverse().join("-"));
}

function StudentApplicationsPage() {
  const { offers, candidates, companyProfile } = useCompanyOffers();

  // Récupération des candidatures de l'étudiant
  const sharedApplications = candidates
    .filter(
      (candidate) =>
        candidate.studentId === "demo-student" ||
        (!candidate.studentId && candidate.name === "Amine Ahmed"),
    )
    .map((candidate) => {
      const offer = offers.find((item) => item.id === candidate.offerId);

      return {
        id: `company-${candidate.id}`,
        title: offer?.title || "Offre indisponible",
        company: companyProfile.companyName,
        date: candidate.date,
        matching: candidate.matching,
        status: candidate.status,
      };
    })
    .sort(sortByDate);

  const applications = [...sharedApplications, ...demoApplications].sort(
    sortByDate,
  );

  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [selectedId, setSelectedId] = useState(null);

  const selected =
    applications.find((item) => item.id === selectedId) || applications[0];

  const latestApplication = sharedApplications[0];

  // Filtrage des candidatures
  const filteredApplications = applications.filter((item) => {
    const keywords = `${item.title} ${item.company}`.toLowerCase();

    return (
      keywords.includes(search.trim().toLowerCase()) &&
      (!status || item.status === status)
    );
  });

  // Calcul des statistiques
  const stats = [
    {
      number: applications.length,
      label: "Candidatures envoyées",
      icon: ClipboardList,
    },
    {
      number: applications.filter((item) => item.status === "En étude").length,
      label: "En étude",
      icon: Clock,
    },
    {
      number: applications.filter((item) => item.status === "Entretien").length,
      label: "Entretien",
      icon: CalendarDays,
    },
  ];

  const currentStep = statusSteps[selected?.status] ?? 0;

  return (
    <StudentLayout title="Mes candidatures">
      <div className="flex flex-col gap-6">
        {/* Titre de la page */}
        <section
          className="flex flex-wrap items-center
          justify-between gap-4"
        >
          <div>
            <h1
              className="text-[29px] font-bold
              text-[#153D4D]"
            >
              Mes candidatures
            </h1>

            <p className="text-sm text-[#526B72] mt-2">
              Retrouvez les offres auxquelles vous avez postulé et leur statut.
            </p>
          </div>

          <Link
            to="/etudiant/offres"
            className="bg-[#0B766C] text-white
              rounded-lg px-4 py-3 text-[13px]
              font-semibold flex items-center gap-2"
          >
            <Search size={16} />
            Explorer les offres
          </Link>
        </section>

        {/* Notification de démonstration */}
        <div
          className="bg-[#E5F6F2]
          border border-[#CFE8E2] rounded-[10px]
          px-4 py-3 text-[#0B766C] text-[13px]
          flex flex-wrap justify-between gap-3"
        >
          <span>
            ✓ Démo : suivez ici vos candidatures auprès de{" "}
            {companyProfile.companyName}.
          </span>

          <span className="text-xs font-semibold">
            Statut : {latestApplication?.status || "—"}
          </span>
        </div>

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
                rounded-[10px] shrink-0
                bg-[#DDF5F2] text-[#0B766C]
                flex items-center justify-center"
              >
                <Icon size={22} />
              </div>

              <div>
                <p
                  className="text-[28px] font-bold
                  leading-none"
                >
                  {number}
                </p>

                <p className="text-xs text-[#526B72] mt-1">{label}</p>
              </div>
            </article>
          ))}
        </section>

        {/* Filtres */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-xl p-4
          grid sm:grid-cols-2 gap-3"
        >
          <div>
            <label
              htmlFor="applicationSearch"
              className="block text-xs font-semibold mb-1.5"
            >
              Rechercher
            </label>

            <input
              id="applicationSearch"
              placeholder="Offre ou entreprise"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className={inputStyle}
            />
          </div>

          <div>
            <label
              htmlFor="applicationStatus"
              className="block text-xs font-semibold mb-1.5"
            >
              Statut
            </label>

            <select
              id="applicationStatus"
              value={status}
              onChange={(e) => setStatus(e.target.value)}
              className={inputStyle}
            >
              <option value="">Tous les statuts</option>
              <option value="Reçue">Reçue</option>
              <option value="En étude">En étude</option>
              <option value="Entretien">Entretien</option>
              <option value="Acceptée">Acceptée</option>
              <option value="Refusée">Refusée</option>
            </select>
          </div>
        </section>

        {/* Historique des candidatures */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <h2 className="text-[17px] font-bold mb-4">
            Historique des candidatures
          </h2>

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
                  <th className="p-3">Offre / Entreprise</th>
                  <th className="p-3">Date d'envoi</th>
                  <th className="p-3">Matching</th>
                  <th className="p-3">Statut</th>
                  <th className="p-3">Action</th>
                </tr>
              </thead>

              <tbody>
                {filteredApplications.map((item) => (
                  <tr
                    key={item.id}
                    className="border-b border-[#DCE9E8]
                      last:border-b-0"
                  >
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">{item.title}</p>

                      <p className="text-xs text-[#526B72]">{item.company}</p>
                    </td>

                    <td className="p-3">{item.date}</td>

                    <td className="p-3">
                      {item.matching == null
                        ? "Non calculé"
                        : `${item.matching} %`}
                    </td>

                    <td className="p-3">
                      <span
                        className={`inline-flex
                        items-center gap-1.5 rounded-md
                        px-2 py-1 text-[11px]
                        font-bold whitespace-nowrap
                        ${statusColors[item.status]}`}
                      >
                        <span
                          className="w-1.5 h-1.5
                          rounded-full bg-current"
                        />

                        {item.status}
                      </span>
                    </td>

                    <td className="p-3">
                      <button
                        type="button"
                        onClick={() => setSelectedId(item.id)}
                        className="text-xs font-semibold
                          text-[#0B766C] hover:underline
                          whitespace-nowrap"
                      >
                        Détail →
                      </button>
                    </td>
                  </tr>
                ))}

                {filteredApplications.length === 0 && (
                  <tr>
                    <td
                      colSpan={5}
                      className="p-6 text-center
                        text-[#526B72]"
                    >
                      Aucune candidature trouvée.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Suivi de la candidature sélectionnée */}
        {selected && (
          <section
            className="bg-white border
            border-[#DCE9E8] rounded-[13px] p-5"
          >
            <h2 className="text-[17px] font-bold">Suivi : {selected.title}</h2>

            <div className="flex items-start my-5">
              {steps.map((step, index) => (
                <div
                  key={step}
                  className="flex-1 relative
                    text-center min-w-0"
                >
                  {/* Ligne entre les étapes */}
                  {index < steps.length - 1 && (
                    <div
                      className={`absolute top-[13px]
                      left-[calc(50%+14px)]
                      right-[calc(-50%+14px)] h-0.5
                      ${index < currentStep ? "bg-turquoise" : "bg-[#DCE9E8]"}`}
                    />
                  )}

                  {/* Cercle */}
                  <div
                    className={`relative z-10
                    w-7 h-7 rounded-full mx-auto mb-2
                    flex items-center justify-center
                    text-xs font-bold
                    ${
                      index <= currentStep
                        ? "bg-[#0B766C] text-white"
                        : "bg-[#F1F7F6] text-[#648083] border border-[#DCE9E8]"
                    }
                    ${index === currentStep ? "ring-[3px] ring-menthe" : ""}`}
                  >
                    {index < currentStep ? <Check size={14} /> : index + 1}
                  </div>

                  <p
                    className={`text-[11px] font-semibold
                    ${
                      index === currentStep
                        ? "text-[#0B766C]"
                        : "text-[#526B72]"
                    }`}
                  >
                    {step}
                  </p>
                </div>
              ))}
            </div>

            <p className="text-xs text-[#526B72]">
              Statut actuel : {selected.status}.
              {selected.status === "Entretien" &&
                " L'entreprise pourra ensuite accepter ou refuser la candidature."}
            </p>
          </section>
        )}
      </div>
    </StudentLayout>
  );
}

export default StudentApplicationsPage;
