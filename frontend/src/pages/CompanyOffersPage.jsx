import { useState } from "react";
import { Link } from "react-router-dom";
import { Plus } from "lucide-react";

import CompanyLayout from "../layouts/CompanyLayout";
import { useCompanyOffers } from "../context/CompanyOffersContext";

const inputStyle = `w-full h-[42px] bg-white
  border border-[#C8DBD9] rounded-lg
  px-3 text-[13px] outline-none
  focus:border-turquoise`;

function CompanyOffersPage() {
  const { offers, setOffers } = useCompanyOffers();
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("");
  const [message, setMessage] = useState("");

  // Recherche et filtrage
  const filteredOffers = offers.filter((offer) => {
    const matchesSearch = offer.title
      .toLowerCase()
      .includes(search.trim().toLowerCase());

    const matchesStatus = !status || offer.status === status;

    return matchesSearch && matchesStatus;
  });

  // Clôturer une offre
  function closeOffer(id) {
    const confirmed = window.confirm(
      "Voulez-vous vraiment clôturer cette offre ?",
    );

    if (!confirmed) return;

    setOffers((previous) =>
      previous.map((offer) =>
        offer.id === id ? { ...offer, status: "Clôturée" } : offer,
      ),
    );

    setMessage("Offre clôturée dans la démonstration.");
  }

  return (
    <CompanyLayout title="Mes offres">
      <div className="flex flex-col gap-6">
        {/* Titre et publication */}
        <section
          className="flex flex-wrap
          items-center justify-between gap-4"
        >
          <div>
            <h1
              className="text-[29px] font-bold
              text-[#153D4D]"
            >
              Mes offres
            </h1>

            <p className="text-sm text-[#526B72] mt-2">
              Consultez, modifiez et clôturez vos offres de stage.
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

        {/* Message de confirmation */}
        {message && (
          <p
            role="status"
            className="bg-[#E5F6F2]
              text-[#0B766C] rounded-lg p-3 text-sm"
          >
            {message}
          </p>
        )}

        {/* Filtres */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-xl p-4
          grid sm:grid-cols-2 gap-3"
        >
          <div>
            <label
              htmlFor="offerSearch"
              className="block text-xs font-semibold mb-1.5"
            >
              Recherche
            </label>

            <input
              id="offerSearch"
              className={inputStyle}
              placeholder="Titre de l'offre"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div>
            <label
              htmlFor="offerStatus"
              className="block text-xs font-semibold mb-1.5"
            >
              Statut
            </label>

            <select
              id="offerStatus"
              className={inputStyle}
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">Toutes les offres</option>
              <option value="Publiée">Publiée</option>
              <option value="Clôturée">Clôturée</option>
            </select>
          </div>
        </section>

        {/* Tableau des offres */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <h2 className="text-[17px] font-bold mb-4">
            {filteredOffers.length}{" "}
            {filteredOffers.length === 1 ? "offre" : "offres"}
          </h2>

          <div className="overflow-x-auto">
            <table
              className="w-full min-w-[720px]
              text-left text-[13px]"
            >
              <thead
                className="bg-[#F4F8F7]
                text-[#526B72] text-[11px]"
              >
                <tr>
                  <th className="p-3">Offre</th>
                  <th className="p-3">Statut</th>
                  <th className="p-3">Candidatures</th>
                  <th className="p-3">Date limite</th>
                  <th className="p-3">Actions</th>
                </tr>
              </thead>

              <tbody>
                {filteredOffers.map((offer) => (
                  <tr
                    key={offer.id}
                    className="border-b border-[#DCE9E8]
                      last:border-b-0"
                  >
                    {/* Titre et lieu */}
                    <td className="p-3">
                      <p className="font-bold text-[#153D4D]">{offer.title}</p>

                      <p className="text-xs text-[#526B72]">
                        {offer.location} · {offer.duration}
                      </p>
                    </td>

                    {/* Statut */}
                    <td className="p-3">
                      <span
                        className={`inline-flex
                        items-center gap-1.5
                        px-2 py-1 rounded-md
                        text-[11px] font-bold whitespace-nowrap
                        ${
                          offer.status === "Publiée"
                            ? "bg-[#E1F5EA] text-[#197548]"
                            : "bg-[#EDF1F2] text-[#526B72]"
                        }`}
                      >
                        <span
                          className="w-1.5 h-1.5
                          rounded-full bg-current"
                        />

                        {offer.status}
                      </span>
                    </td>

                    {/* Nombre de candidatures */}
                    <td className="p-3">{offer.applications}</td>

                    {/* Date limite */}
                    <td className="p-3 whitespace-nowrap">{offer.deadline}</td>

                    {/* Actions */}
                    <td className="p-3">
                      <div
                        className="flex flex-wrap items-center
                        gap-2 text-xs font-semibold
                        text-[#0B766C]"
                      >
                        {offer.status === "Publiée" ? (
                          <>
                            <Link
                              to={`/entreprise/publier-offre?modifier=${offer.id}`}
                              className="hover:underline"
                            >
                              Modifier
                            </Link>

                            <span>·</span>

                            <Link
                              to={`/entreprise/candidatures?offre=${offer.id}`}
                              className="hover:underline"
                            >
                              Candidats
                            </Link>

                            <span>·</span>

                            <button
                              type="button"
                              onClick={() => closeOffer(offer.id)}
                              className="hover:underline"
                            >
                              Clôturer
                            </button>
                          </>
                        ) : (
                          <Link
                            to={`/entreprise/candidatures?offre=${offer.id}`}
                            className="hover:underline"
                          >
                            Voir les candidats
                          </Link>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}

                {/* Aucun résultat */}
                {filteredOffers.length === 0 && (
                  <tr>
                    <td
                      colSpan={5}
                      className="text-center p-6
                        text-[#526B72]"
                    >
                      Aucune offre trouvée.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </section>

        {/* Informations sur la gestion */}
        <section
          className="bg-white border
          border-[#DCE9E8] rounded-[13px] p-5"
        >
          <h2 className="text-[17px] font-bold">Gestion des offres</h2>

          <p className="text-xs text-[#526B72] mt-2">
            Une offre clôturée n'accepte plus de nouvelles candidatures. Les
            candidatures existantes restent consultables.
          </p>
        </section>
      </div>
    </CompanyLayout>
  );
}

export default CompanyOffersPage;
