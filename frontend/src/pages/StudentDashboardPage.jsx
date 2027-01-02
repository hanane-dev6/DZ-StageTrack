import { Link } from "react-router-dom";

import {
  Search,
  ClipboardList,
  Clock,
  CalendarDays,
  Check,
} from "lucide-react";

import StudentLayout from "../layouts/StudentLayout";

import {
  useCompanyOffers,
  useStudentOffers,
} from "../context/CompanyOffersContext";

import { offers as baseOffers } from "./StudentOffersPage";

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

const statusColors = {
  Reçue: "bg-[#E6F1F5] text-[#286679]",
  "En étude": "bg-[#FFF1D5] text-[#926510]",
  Entretien: "bg-[#F1ECFB] text-[#7054A2]",
  Acceptée: "bg-[#E1F5EA] text-[#197548]",
  Refusée: "bg-[#FBE8E8] text-[#9A4545]",
};

function StudentDashboardPage() {
  const {
    offers: companyOffers,
    candidates,
    studentCV,
    studentProfile,
    companyProfile,
  } = useCompanyOffers();

  const availableOffers = useStudentOffers(baseOffers);

  const studentSkills = studentCV?.skills ?? ["Python", "SQL", "Git"];

  // Récupération des candidatures de l'étudiant
  const sharedApplications = candidates
    .filter(
      (candidate) =>
        candidate.studentId === "demo-student" ||
        (!candidate.studentId && candidate.name === "Amine Ahmed"),
    )
    .map((candidate) => {
      const offer = companyOffers.find((item) => item.id === candidate.offerId);

      return {
        id: `company-${candidate.id}`,
        title: offer?.title || "Offre indisponible",
        company: companyProfile.companyName,
        date: candidate.date,
        matching: candidate.matching,
        status: candidate.status,
      };
    });

  const allApplications = [...sharedApplications, ...demoApplications];

  // Statistiques
  const stats = [
    {
      number: allApplications.length,
      label: "Candidatures envoyées",
      icon: ClipboardList,
    },
    {
      number: allApplications.filter((item) => item.status === "En étude")
        .length,
      label: "En étude",
      icon: Clock,
    },
    {
      number: allApplications.filter((item) => item.status === "Entretien")
        .length,
      label: "En entretien",
      icon: CalendarDays,
    },
  ];

  // Offres recommandées selon le matching
  const offers = availableOffers
    .filter((offer) => offer.accessible)
    .sort((a, b) => (b.matching ?? -1) - (a.matching ?? -1))
    .slice(0, 2)
    .map((offer) => ({
      ...offer,
      location: offer.wilaya || offer.location,
    }));

  // Dernières candidatures
  const applications = [...allApplications]
    .sort((a, b) =>
      (b.date || "")
        .split("/")
        .reverse()
        .join("-")
        .localeCompare((a.date || "").split("/").reverse().join("-")),
    )
    .slice(0, 3)
    .map((application) => ({
      ...application,
      color: statusColors[application.status],
    }));

  return (
    <StudentLayout title="Tableau de bord">
      <div className="flex flex-col gap-6">
        {/* Message de bienvenue */}
        <section
          className="flex flex-wrap items-center
          justify-between gap-4"
        >
          <div>
            <h1 className="text-[29px] font-bold text-[#153D4D]">
              Bonjour, {studentProfile.firstName} !
            </h1>

            <p className="text-sm text-[#526B72] mt-[7px]">
              Retrouvez les stages adaptés à votre profil et suivez vos
              candidatures.
            </p>
          </div>

          <Link
            to="/etudiant/offres"
            className="bg-[#0B766C] text-white
            rounded-lg px-4 py-3 text-[13px]
            font-semibold flex items-center gap-2"
          >
            <Search size={16} />
            Rechercher un stage
          </Link>
        </section>

        {/* Cartes statistiques */}
        <section className="grid md:grid-cols-3 gap-[14px]">
          {stats.map(({ number, label, icon: Icon }) => (
            <article
              key={label}
              className="bg-white border border-[#DCE9E8]
              rounded-xl p-[17px] flex items-center gap-3"
            >
              <div
                className="w-[45px] h-[45px] shrink-0
                bg-[#DDF5F2] text-[#0B766C] rounded-[10px]
                flex items-center justify-center"
              >
                <Icon size={22} />
              </div>

              <div>
                <p
                  className="text-[28px] font-bold
                  leading-none text-petrole"
                >
                  {number}
                </p>

                <p className="text-xs text-[#526B72] mt-[5px]">{label}</p>
              </div>
            </article>
          ))}
        </section>

        {/* Offres recommandées et CV */}
        <div
          className="grid min-[1001px]:grid-cols-[1.55fr_1fr]
          gap-4"
        >
          {/* Offres recommandées */}
          <section
            className="bg-white border
            border-[#DCE9E8] rounded-[13px] p-5 min-w-0"
          >
            <div
              className="flex flex-wrap justify-between
              items-center gap-3 mb-4"
            >
              <h2 className="text-[17px] font-bold">Offres recommandées</h2>

              <Link
                to="/etudiant/offres"
                className="text-xs text-[#0B766C] font-semibold"
              >
                Toutes les offres →
              </Link>
            </div>

            {offers.map((offer) => (
              <article
                key={offer.id}
                className="flex items-start gap-3 py-[14px]
                border-t border-[#DCE9E8]"
              >
                <div
                  className="w-[42px] h-[42px] shrink-0
                  rounded-[10px] bg-[#E3F0ED]
                  text-[#0B766C] font-bold
                  flex items-center justify-center"
                >
                  {offer.initials}
                </div>

                <div className="flex-1 min-w-0">
                  <h3 className="text-sm font-bold text-[#153D4D]">
                    {offer.title}
                  </h3>

                  <p className="text-xs text-[#526B72] mt-1">
                    {offer.company} · {offer.location} · {offer.duration}
                  </p>

                  <div className="flex flex-wrap gap-1 mt-2">
                    {offer.skills.map((skill) => (
                      <span
                        key={skill}
                        className="bg-[#EFF5F4] text-[#42646A]
                        text-[11px] px-2 py-1 rounded"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </div>

                {/* Pourcentage de matching */}
                <div className="min-w-[68px] text-right">
                  <p
                    className="text-[19px] font-bold
                    text-[#0B766C]"
                  >
                    {offer.matching == null ? "—" : `${offer.matching} %`}
                  </p>

                  <p className="text-[10px] text-[#526B72]">Matching</p>

                  <div
                    className="h-[5px] bg-[#DCE9E8]
                    rounded-full mt-1.5 overflow-hidden"
                  >
                    <div
                      className="h-full bg-turquoise rounded-full"
                      style={{
                        width: `${offer.matching ?? 0}%`,
                      }}
                    />
                  </div>
                </div>
              </article>
            ))}

            {offers.length === 0 && (
              <p className="text-sm text-[#526B72] py-4">
                Aucune offre recommandée pour le moment.
              </p>
            )}
          </section>

          {/* Mon CV */}
          <section
            className="bg-white border
            border-[#DCE9E8] rounded-[13px] p-5
            flex flex-col gap-3"
          >
            <h2 className="text-[17px] font-bold">Mon CV</h2>

            <div className="flex items-center gap-3">
              <div
                className="w-12 h-12 rounded-full
                bg-[#DDF5F2] text-[#0B766C]
                font-bold flex items-center justify-center"
              >
                {(
                  studentProfile.firstName.charAt(0) +
                  studentProfile.lastName.charAt(0)
                ).toUpperCase()}
              </div>

              <div>
                <h3 className="text-sm font-bold">
                  {studentProfile.firstName} {studentProfile.lastName}
                </h3>

                <p className="text-xs text-[#526B72]">
                  {studentProfile.speciality} · {studentProfile.level}
                </p>
              </div>
            </div>

            <div
              className="bg-[#E5F6F2] text-[#0B766C]
              rounded-lg px-3 py-2.5
              flex items-center gap-2 text-[13px]
              font-semibold"
            >
              {studentCV ? <Check size={16} /> : <Clock size={16} />}

              {studentCV
                ? "Votre CV est prêt à être envoyé"
                : "Votre CV doit être enregistré"}
            </div>

            <p className="text-[13px] text-[#526B72]">Compétences déclarées</p>

            <div className="flex gap-1 flex-wrap">
              {studentSkills.map((skill) => (
                <span
                  key={skill}
                  className="bg-[#EFF5F4] text-[#42646A]
                  px-2 py-1 rounded text-[11px]"
                >
                  {skill}
                </span>
              ))}
            </div>

            <Link
              to="/etudiant/cv"
              className="border border-[#B8DCD6]
              text-[#0B766C] text-[13px] font-semibold
              rounded-lg py-3 text-center mt-1"
            >
              Modifier mon CV →
            </Link>
          </section>
        </div>

        {/* Tableau des candidatures */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <div
            className="flex flex-wrap justify-between
            items-center gap-3 mb-4"
          >
            <h2 className="text-[17px] font-bold">
              Mes dernières candidatures
            </h2>

            <Link
              to="/etudiant/candidatures"
              className="text-xs font-semibold text-[#0B766C]"
            >
              Voir toutes →
            </Link>
          </div>

          <div className="overflow-x-auto">
            <table
              className="w-full min-w-[560px]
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
                </tr>
              </thead>

              <tbody>
                {applications.map((application) => (
                  <tr
                    key={application.id}
                    className="border-b border-[#DCE9E8]
                    last:border-b-0"
                  >
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">
                        {application.title}
                      </p>

                      <p className="text-xs text-[#526B72]">
                        {application.company}
                      </p>
                    </td>

                    <td className="p-3">{application.date}</td>

                    <td className="p-3">
                      {application.matching == null
                        ? "Non calculé"
                        : `${application.matching} %`}
                    </td>

                    <td className="p-3">
                      <span
                        className={`inline-flex items-center
                        gap-1.5 px-2 py-1 rounded-md
                        text-[11px] font-bold whitespace-nowrap
                        ${application.color}`}
                      >
                        <span
                          className="w-1.5 h-1.5
                          rounded-full bg-current"
                        />

                        {application.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>
    </StudentLayout>
  );
}

export default StudentDashboardPage;
