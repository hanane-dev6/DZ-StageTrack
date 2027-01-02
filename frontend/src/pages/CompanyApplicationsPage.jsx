import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { Check } from "lucide-react";

import CompanyLayout from "../layouts/CompanyLayout";
import { useCompanyOffers } from "../context/CompanyOffersContext";

const statusColors = {
  Reçue: "bg-[#E6F1F5] text-[#286679]",
  "En étude": "bg-[#FFF1D5] text-[#926510]",
  Entretien: "bg-[#F1ECFB] text-[#7054A2]",
  Acceptée: "bg-[#E1F5EA] text-[#197548]",
  Refusée: "bg-[#FBE8E8] text-[#9A4545]",
};

const inputStyle = `w-full h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 text-[13px] outline-none
  focus:border-turquoise`;

const actionStyle = `border border-[#B8DCD6]
  text-[#0B766C] rounded-lg px-3 py-2
  text-xs font-semibold hover:bg-fond
  whitespace-nowrap`;

const steps = ["Reçue", "En étude", "Entretien", "Décision"];

function CompanyApplicationsPage() {
  const { offers, candidates, setCandidates } = useCompanyOffers();

  const [searchParams, setSearchParams] = useSearchParams();

  const offerId = searchParams.get("offre") || String(offers[0]?.id || "");

  const [status, setStatus] = useState("");
  const [sort, setSort] = useState("matching");
  const [decisionId, setDecisionId] = useState(null);
  const [message, setMessage] = useState("");

  // Recherche des candidatures
  const filteredCandidates = candidates.filter(
    (candidate) =>
      candidate.offerId === Number(offerId) &&
      (!status || candidate.status === status),
  );

  // Tri des candidatures
  const sortedCandidates = [...filteredCandidates].sort((a, b) => {
    if (sort === "matching") {
      return b.matching - a.matching;
    }

    const dateA = a.date.split("/").reverse().join("-");
    const dateB = b.date.split("/").reverse().join("-");

    return dateB.localeCompare(dateA);
  });

  // Modifier le statut selon les transitions autorisées
  function updateStatus(id, newStatus) {
    const candidate = candidates.find((item) => item.id === id);

    if (!candidate) return;

    const allowedTransitions = {
      Reçue: ["En étude"],
      "En étude": ["Entretien"],
      Entretien: ["Acceptée", "Refusée"],
      Acceptée: [],
      Refusée: [],
    };

    if (!allowedTransitions[candidate.status]?.includes(newStatus)) {
      setMessage("Cette transition n’est pas autorisée.");
      return;
    }

    setCandidates((previous) =>
      previous.map((item) =>
        item.id === id ? { ...item, status: newStatus } : item,
      ),
    );

    setDecisionId(null);

    setMessage(`Statut de ${candidate.name} actualisé : ${newStatus}.`);
  }

  return (
    <CompanyLayout title="Candidatures reçues">
      <div className="flex flex-col gap-6">
        {/* Titre */}
        <section>
          <h1
            className="text-[29px] font-bold
            text-[#153D4D]"
          >
            Candidatures reçues
          </h1>

          <p className="text-sm text-[#526B72] mt-2">
            Consultez les profils et suivez le recrutement pour vos offres.
          </p>
        </section>

        {/* Message de confirmation */}
        {message && (
          <p
            role="status"
            className="bg-[#E5F6F2] text-[#0B766C]
              rounded-lg p-3 text-sm"
          >
            {message}
          </p>
        )}

        {/* Filtres */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-xl p-4
          grid md:grid-cols-3 gap-3"
        >
          <div>
            <label
              htmlFor="selectedOffer"
              className="block text-xs font-semibold mb-1.5"
            >
              Offre sélectionnée
            </label>

            <select
              id="selectedOffer"
              className={inputStyle}
              value={offerId}
              onChange={(e) => {
                setSearchParams({ offre: e.target.value });
                setDecisionId(null);
              }}
            >
              {offers.map((offer) => (
                <option key={offer.id} value={offer.id}>
                  {offer.title}
                </option>
              ))}
            </select>
          </div>

          {/* Statut */}
          <div>
            <label
              htmlFor="candidateStatus"
              className="block text-xs font-semibold mb-1.5"
            >
              Statut
            </label>

            <select
              id="candidateStatus"
              className={inputStyle}
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">Tous les statuts</option>
              <option value="Reçue">Reçue</option>
              <option value="En étude">En étude</option>
              <option value="Entretien">Entretien</option>
              <option value="Acceptée">Acceptée</option>
              <option value="Refusée">Refusée</option>
            </select>
          </div>

          {/* Tri */}
          <div>
            <label
              htmlFor="candidateSort"
              className="block text-xs font-semibold mb-1.5"
            >
              Trier
            </label>

            <select
              id="candidateSort"
              className={inputStyle}
              value={sort}
              onChange={(e) => setSort(e.target.value)}
            >
              <option value="matching">Matching décroissant</option>

              <option value="recent">Plus récentes</option>
            </select>
          </div>
        </section>

        {/* Tableau des candidats */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <h2 className="text-[17px] font-bold mb-4">
            {sortedCandidates.length}{" "}
            {sortedCandidates.length === 1 ? "candidature" : "candidatures"}{" "}
            pour cette offre
          </h2>

          <div className="overflow-x-auto">
            <table
              className="w-full min-w-[760px]
              text-left text-[13px]"
            >
              <thead
                className="bg-[#F4F8F7]
                text-[#526B72] text-[11px]"
              >
                <tr>
                  <th className="p-3">Candidat / Établissement</th>
                  <th className="p-3">Score</th>
                  <th className="p-3">Date</th>
                  <th className="p-3">Statut</th>
                  <th className="p-3">CV</th>
                  <th className="p-3">Action autorisée</th>
                </tr>
              </thead>

              <tbody>
                {sortedCandidates.map((candidate) => (
                  <tr
                    key={candidate.id}
                    className="border-b border-[#DCE9E8]
                      last:border-b-0"
                  >
                    {/* Informations du candidat */}
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">
                        {candidate.name}
                      </p>

                      <p className="text-xs text-[#526B72]">
                        {candidate.university}
                      </p>
                    </td>

                    <td className="p-3 font-semibold">
                      {candidate.matching} %
                    </td>

                    <td className="p-3 whitespace-nowrap">{candidate.date}</td>

                    {/* Statut */}
                    <td className="p-3">
                      <span
                        className={`inline-flex
                        items-center gap-1.5
                        px-2 py-1 rounded-md
                        text-[11px] font-bold whitespace-nowrap
                        ${statusColors[candidate.status]}`}
                      >
                        <span
                          className="w-1.5 h-1.5
                          rounded-full bg-current"
                        />

                        {candidate.status}
                      </span>
                    </td>

                    {/* Consultation du CV */}
                    <td className="p-3">
                      <Link
                        to={`/entreprise/candidatures/${candidate.id}/cv`}
                        className="text-xs font-semibold
                          text-[#0B766C] whitespace-nowrap"
                      >
                        Voir le CV
                      </Link>
                    </td>

                    {/* Actions de recrutement */}
                    <td className="p-3">
                      {candidate.status === "Reçue" && (
                        <button
                          type="button"
                          className={actionStyle}
                          onClick={() => updateStatus(candidate.id, "En étude")}
                        >
                          Mettre en étude
                        </button>
                      )}

                      {candidate.status === "En étude" && (
                        <button
                          type="button"
                          className={actionStyle}
                          onClick={() =>
                            updateStatus(candidate.id, "Entretien")
                          }
                        >
                          Passer à l'entretien
                        </button>
                      )}

                      {candidate.status === "Entretien" &&
                        (decisionId === candidate.id ? (
                          <div className="flex flex-wrap gap-2">
                            <button
                              type="button"
                              className="bg-[#E1F5EA]
                                text-[#197548] rounded-lg
                                px-3 py-2 text-xs font-semibold"
                              onClick={() =>
                                updateStatus(candidate.id, "Acceptée")
                              }
                            >
                              Accepter
                            </button>

                            <button
                              type="button"
                              className="bg-[#FBE8E8]
                                text-[#9A4545] rounded-lg
                                px-3 py-2 text-xs font-semibold"
                              onClick={() =>
                                updateStatus(candidate.id, "Refusée")
                              }
                            >
                              Refuser
                            </button>
                          </div>
                        ) : (
                          <button
                            type="button"
                            className={actionStyle}
                            onClick={() => setDecisionId(candidate.id)}
                          >
                            Accepter / Refuser
                          </button>
                        ))}

                      {["Acceptée", "Refusée"].includes(candidate.status) && (
                        <span className="text-xs text-[#526B72]">
                          Décision finale
                        </span>
                      )}
                    </td>
                  </tr>
                ))}

                {sortedCandidates.length === 0 && (
                  <tr>
                    <td
                      colSpan={6}
                      className="text-center
                        p-6 text-[#526B72]"
                    >
                      Aucune candidature détaillée pour cette sélection.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Cycle de recrutement */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <h2 className="text-[17px] font-bold">Cycle de recrutement</h2>

          <div className="flex items-start my-5">
            {steps.map((step, index) => (
              <div key={step} className="flex-1 relative text-center">
                {index < steps.length - 1 && (
                  <div
                    className={`absolute top-[13px]
                    left-[calc(50%+14px)]
                    right-[calc(-50%+14px)] h-0.5
                    ${index === 0 ? "bg-turquoise" : "bg-[#DCE9E8]"}`}
                  />
                )}

                <div
                  className={`relative z-10
                  w-7 h-7 rounded-full mx-auto mb-2
                  flex items-center justify-center
                  text-xs font-bold
                  ${
                    index < 2
                      ? "bg-[#0B766C] text-white"
                      : "bg-[#F1F7F6] border border-[#DCE9E8] text-[#648083]"
                  }
                  ${index === 1 ? "ring-[3px] ring-menthe" : ""}`}
                >
                  {index === 0 ? <Check size={14} /> : index + 1}
                </div>

                <p
                  className="text-[11px]
                  text-[#526B72] font-semibold"
                >
                  {step}
                </p>
              </div>
            ))}
          </div>

          <p className="text-xs text-[#526B72]">
            Respecter les transitions autorisées : Reçue → En étude → Entretien
            → Acceptée ou Refusée.
          </p>
        </section>
      </div>
    </CompanyLayout>
  );
}

export default CompanyApplicationsPage;
