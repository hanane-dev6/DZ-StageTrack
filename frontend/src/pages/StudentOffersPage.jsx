import { useState } from "react";
import { Link } from "react-router-dom";
import { MapPin, CalendarDays } from "lucide-react";

import StudentLayout from "../layouts/StudentLayout";
import { useStudentOffers } from "../context/CompanyOffersContext";

// Données provisoires des offres
export const offers = [
  {
    id: 1,
    initials: "DN",
    title: "Stage en Data Science",
    company: "Data Nova",
    wilaya: "Annaba",
    duration: "4 mois",
    description:
      "Analyser des données et créer des visualisations pour accompagner les décisions.",
    skills: ["Python", "SQL"],
    matching: 100,
    accessible: true,
  },
  {
    id: 2,
    initials: "AN",
    title: "Stage en développement web",
    company: "Atelier Numérique",
    wilaya: "Alger",
    duration: "3 mois",
    description:
      "Participer à la création d’une application web et à la gestion de sa base de données.",
    skills: ["Python", "SQL", "Git", "React"],
    matching: 75,
    accessible: true,
  },
  {
    id: 3,
    initials: "HA",
    title: "Stage en développement logiciel",
    company: "Horizon Apps",
    wilaya: "Alger",
    duration: "6 mois",
    description:
      "Développer des outils internes et contribuer à la documentation technique.",
    skills: ["Python", "SQL", "Git"],
    matching: 100,
    accessible: false,
  },
];

const inputStyle = `w-full h-[42px] border
  border-[#C8DBD9] rounded-lg bg-white
  px-3 text-[13px] outline-none
  focus:border-turquoise`;

function StudentOffersPage() {
  const availableOffers = useStudentOffers(offers);
  const [search, setSearch] = useState("");
  const [wilaya, setWilaya] = useState("");
  const [eligibility, setEligibility] = useState("");
  const [sort, setSort] = useState("accessible");

  const [filters, setFilters] = useState({
    search: "",
    wilaya: "",
    eligibility: "",
  });

  function handleSearch(e) {
    e.preventDefault();

    setFilters({
      search,
      wilaya,
      eligibility,
    });
  }

  // Filtrage des offres
  const filteredOffers = availableOffers.filter((offer) => {
    const keywords = [offer.title, offer.company, ...offer.skills]
      .join(" ")
      .toLowerCase();

    const matchesSearch = keywords.includes(
      filters.search.trim().toLowerCase(),
    );

    const matchesWilaya = !filters.wilaya || offer.wilaya === filters.wilaya;

    const matchesEligibility = !filters.eligibility || offer.accessible;

    return matchesSearch && matchesWilaya && matchesEligibility;
  });

  // Tri des résultats
  const sortedOffers = [...filteredOffers].sort((a, b) => {
    if (sort === "matching") {
      return b.matching - a.matching;
    }

    return Number(b.accessible) - Number(a.accessible);
  });

  const accessibleCount = filteredOffers.filter(
    (offer) => offer.accessible,
  ).length;

  return (
    <StudentLayout title="Offres de stage">
      <div className="flex flex-col gap-6">
        {/* Titre de la page */}
        <section>
          <h1
            className="text-[29px] font-bold
            text-[#153D4D]"
          >
            Offres de stage
          </h1>

          <p className="text-sm text-[#526B72] mt-2">
            Recherchez les opportunités qui correspondent à votre profil.
          </p>
        </section>

        {/* Filtres */}
        <form
          onSubmit={handleSearch}
          className="bg-white border border-[#DCE9E8]
            rounded-xl p-4 grid sm:grid-cols-2
            min-[1001px]:grid-cols-[1.45fr_0.8fr_1fr_auto]
            gap-3 items-end"
        >
          <div>
            <label
              htmlFor="search"
              className="block text-xs font-semibold mb-1.5"
            >
              Recherche
            </label>

            <input
              id="search"
              className={inputStyle}
              placeholder="Poste, entreprise ou compétence"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <div>
            <label
              htmlFor="wilaya"
              className="block text-xs font-semibold mb-1.5"
            >
              Wilaya
            </label>

            <select
              id="wilaya"
              className={inputStyle}
              value={wilaya}
              onChange={(e) => setWilaya(e.target.value)}
            >
              <option value="">Toutes les wilayas</option>
              <option value="Alger">Alger</option>
              <option value="Annaba">Annaba</option>
              <option value="Oran">Oran</option>
            </select>
          </div>

          <div>
            <label
              htmlFor="eligibility"
              className="block text-xs font-semibold mb-1.5"
            >
              Admissibilité
            </label>

            <select
              id="eligibility"
              className={inputStyle}
              value={eligibility}
              onChange={(e) => setEligibility(e.target.value)}
            >
              <option value="">Toutes les offres</option>
              <option value="accessible">Offres accessibles</option>
            </select>
          </div>

          <button
            type="submit"
            className="bg-[#0B766C] text-white
              h-[42px] px-4 rounded-lg
              text-[13px] font-semibold
              hover:bg-[#075F58]"
          >
            Rechercher
          </button>
        </form>

        {/* Nombre de résultats et tri */}
        <section
          className="flex flex-wrap items-center
          justify-between gap-3"
        >
          <div>
            <h2 className="text-[17px] font-bold">
              {filteredOffers.length} offre(s) trouvée(s)
            </h2>

            <p className="text-xs text-[#526B72] mt-1">
              {accessibleCount} offre(s) accessible(s) à votre établissement
            </p>
          </div>

          <select
            aria-label="Trier les offres"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
            className="border border-[#C8DBD9]
              rounded-lg bg-white py-2 px-3
              text-xs text-[#526B72]"
          >
            <option value="accessible">
              Trier : offres accessibles d'abord
            </option>

            <option value="matching">Trier : meilleur matching</option>
          </select>
        </section>

        {/* Liste des offres */}
        <section className="flex flex-col gap-3">
          {sortedOffers.map((offer) => (
            <article
              key={offer.id}
              className="bg-white border border-[#DCE9E8]
                rounded-xl p-5 grid
                min-[701px]:grid-cols-[minmax(0,1fr)_minmax(145px,190px)]
                gap-5"
            >
              {/* Informations de l'offre */}
              <div className="flex flex-col gap-3">
                <div className="flex items-center gap-3">
                  <div
                    className="w-[49px] h-[49px]
                    bg-[#E3F0ED] text-[#0B766C]
                    rounded-[10px] shrink-0 font-bold
                    flex items-center justify-center"
                  >
                    {offer.initials}
                  </div>

                  <div>
                    <h3 className="text-[17px] font-bold">{offer.title}</h3>

                    <p className="text-xs text-[#526B72]">{offer.company}</p>
                  </div>
                </div>

                {/* Localisation et durée */}
                <div
                  className="flex flex-wrap gap-4
                  text-xs text-[#526B72]"
                >
                  <span className="flex items-center gap-1">
                    <MapPin size={14} />
                    {offer.wilaya}
                  </span>

                  <span className="flex items-center gap-1">
                    <CalendarDays size={14} />
                    {offer.duration}
                  </span>
                </div>

                <p className="text-[13px] text-[#526B72]">
                  {offer.description}
                </p>

                {/* Compétences */}
                <div className="flex flex-wrap gap-1.5">
                  {offer.skills.map((skill) => (
                    <span
                      key={skill}
                      className="bg-[#EFF5F4]
                        text-[#42646A] px-2 py-1
                        rounded text-[11px]"
                    >
                      {skill}
                    </span>
                  ))}
                </div>

                {/* Admissibilité */}
                {offer.accessible ? (
                  <p
                    className="text-[11px] font-semibold
                    text-[#0B766C]"
                  >
                    {offer.access === "all" || !offer.companyOfferId
                      ? "✓ Ouverte à tous les établissements"
                      : "✓ Votre établissement est admissible"}
                  </p>
                ) : (
                  <p
                    className="text-[11px] font-semibold
                    text-[#9B5F1A]"
                  >
                    {offer.companyOfferId
                      ? "⚠ Admissibilité non confirmée pour votre établissement"
                      : "⚠ Réservée aux étudiants de l'ESI Alger"}
                  </p>
                )}
              </div>

              {/* Score de matching */}
              <div
                className="flex flex-col justify-center
                gap-2 border-t pt-3
                min-[701px]:border-t-0 min-[701px]:pt-0
                min-[701px]:border-l min-[701px]:pl-5
                border-[#DCE9E8]"
              >
                <p className="text-xs text-[#526B72]">Score de matching</p>

                <p
                  className="text-[25px] font-bold
                  text-[#0B766C]"
                >
                  {offer.matching === null
                    ? "Non calculé"
                    : `${offer.matching} %`}
                </p>

                <div
                  className="h-[5px] bg-[#DCE9E8]
                  rounded-full overflow-hidden"
                >
                  <div
                    className="h-full bg-turquoise rounded-full"
                    style={{ width: `${offer.matching ?? 0}%` }}
                  />
                </div>

                {offer.accessible ? (
                  <Link
                    to={`/etudiant/offres/${offer.id}`}
                    className="border border-[#B8DCD6]
                      rounded-lg text-center text-[#0B766C]
                      font-semibold text-[13px] py-3 mt-1
                      hover:bg-fond"
                  >
                    Voir l'offre →
                  </Link>
                ) : (
                  <button
                    disabled
                    className="bg-[#F1F4F4]
                      border border-[#DCE9E8]
                      text-[#687E82] rounded-lg
                      py-3 text-xs font-semibold
                      cursor-not-allowed mt-1"
                  >
                    Candidature non autorisée
                  </button>
                )}
              </div>
            </article>
          ))}

          {/* Si aucune offre ne correspond */}
          {sortedOffers.length === 0 && (
            <div
              className="bg-white border border-[#DCE9E8]
              rounded-xl p-8 text-center text-[#526B72]"
            >
              Aucune offre ne correspond à votre recherche.
            </div>
          )}
        </section>
      </div>
    </StudentLayout>
  );
}

export default StudentOffersPage;
