import { createContext, useContext, useState, useEffect } from "react";

const CompanyOffersContext = createContext(null);

const initialStudentProfile = {
  firstName: "Amine",
  lastName: "Ahmed",
  email: "amine@example.com",
  wilaya: "Annaba",
  phone: "",
  university: "Université d’Annaba",
  speciality: "Informatique",
  level: "1CS",
};

const initialCompanyProfile = {
  companyName: "Atelier Numérique",
  wilaya: "Alger",
  sector: "Développement logiciel",
  address: "Alger, Algérie",
  description:
    "Entreprise spécialisée dans les solutions numériques et les applications web.",
  firstName: "Sara",
  lastName: "Benali",
  email: "contact@exemple.com",
};

const initialOffers = [
  {
    id: 1,
    title: "Stage en développement web",
    location: "Alger",
    duration: "3 mois",
    deadline: "15/01/2027",
    type: "Stage",
    description:
      "Participer à la création d’une application web et à la gestion de sa base de données.",
    missions: "Développer des fonctionnalités, tester et documenter.",
    skills: ["Python", "SQL", "Git", "React"],
    access: "all",
    universities: [],
    applications: 3,
    status: "Publiée",
  },
  {
    id: 2,
    title: "Stage UI/UX",
    location: "Alger",
    duration: "2 mois",
    deadline: "20/01/2027",
    access: "all",
    universities: [],
    applications: 2,
    status: "Publiée",
  },
  {
    id: 3,
    title: "Stage en qualité logicielle",
    location: "Alger",
    duration: "4 mois",
    deadline: "10/12/2026",
    access: "all",
    universities: [],
    applications: 1,
    status: "Clôturée",
  },
];

const initialCandidates = [
  {
    id: 1,
    offerId: 1,
    name: "Amine Ahmed",
    university: "Université d’Annaba",
    matching: 75,
    date: "23/12/2026",
    status: "Reçue",
  },
  {
    id: 2,
    offerId: 1,
    name: "Sarah Benali",
    university: "ESI Alger",
    matching: 100,
    date: "22/12/2026",
    status: "En étude",
  },
  {
    id: 3,
    offerId: 1,
    name: "Yacine Karim",
    university: "USTHB",
    matching: 50,
    date: "18/12/2026",
    status: "Entretien",
  },
];

// Récupération des données
function loadData(key, initialData) {
  try {
    const saved = sessionStorage.getItem(key);
    return saved ? JSON.parse(saved) : initialData;
  } catch {
    return initialData;
  }
}

export function CompanyOffersProvider({ children }) {
  // Déclaration des états

  const [offers, setOffers] = useState(() =>
    loadData("dz-offers", initialOffers),
  );

  const [candidates, setCandidates] = useState(() =>
    loadData("dz-candidates", initialCandidates),
  );

  const [studentCV, setStudentCV] = useState(() =>
    loadData("dz-student-cv", null),
  );

  const [studentProfile, setStudentProfile] = useState(() =>
    loadData("dz-student-profile", initialStudentProfile),
  );

  const [companyProfile, setCompanyProfile] = useState(() =>
    loadData("dz-company-profile", initialCompanyProfile),
  );

  // Sauvegarde des données

  useEffect(() => {
    sessionStorage.setItem("dz-offers", JSON.stringify(offers));
  }, [offers]);

  useEffect(() => {
    sessionStorage.setItem("dz-candidates", JSON.stringify(candidates));
  }, [candidates]);

  useEffect(() => {
    sessionStorage.setItem("dz-student-cv", JSON.stringify(studentCV));
  }, [studentCV]);

  useEffect(() => {
    sessionStorage.setItem(
      "dz-student-profile",
      JSON.stringify(studentProfile),
    );
  }, [studentProfile]);

  useEffect(() => {
    sessionStorage.setItem(
      "dz-company-profile",
      JSON.stringify(companyProfile),
    );
  }, [companyProfile]);

  // Partage des données

  return (
    <CompanyOffersContext.Provider
      value={{
        offers,
        setOffers,
        candidates,
        setCandidates,
        studentCV,
        setStudentCV,
        studentProfile,
        setStudentProfile,
        companyProfile,
        setCompanyProfile,
      }}
    >
      {children}
    </CompanyOffersContext.Provider>
  );
}

export function useCompanyOffers() {
  return useContext(CompanyOffersContext);
}

// Calcul des initiales
export function getCompanyInitials(companyName) {
  return companyName
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((word) => word.charAt(0))
    .join("")
    .toUpperCase();
}

// Calcul du matching
function calculateMatching(skills, studentSkills) {
  if (!skills.length) return null;

  const matchedSkills = skills.filter((skill) =>
    studentSkills.some((s) => s.toLowerCase() === skill.toLowerCase()),
  );

  return Math.round((matchedSkills.length / skills.length) * 100);
}

// Vérification de l'admissibilité
function checkAccessibility(access, universities, studentUniversity) {
  if (access === "all") return true;

  return universities.some(
    (university) =>
      university.trim().toLowerCase().replace(/’/g, "'") ===
      studentUniversity.trim().toLowerCase().replace(/’/g, "'"),
  );
}

// Offres de l'espace étudiant
export function useStudentOffers(baseOffers) {
  const { offers, studentCV, studentProfile, companyProfile } =
    useCompanyOffers();

  const studentSkills = studentCV?.skills ?? ["Python", "SQL", "Git"];

  const studentUniversity = studentProfile.university;

  const sharedOffers = offers
    .filter((offer) => offer.status === "Publiée")
    .map((offer) => {
      const skills = offer.skills || [];
      const universities = offer.universities || [];

      const access =
        offer.access ?? (universities.length ? "restricted" : "all");

      return {
        ...offer,
        id: offer.id === 1 ? 2 : `company-${offer.id}`,
        companyOfferId: offer.id,
        initials: getCompanyInitials(companyProfile.companyName),
        company: companyProfile.companyName,
        wilaya: offer.location,
        skills,
        universities,
        access,
        matching: calculateMatching(skills, studentSkills),
        accessible: checkAccessibility(access, universities, studentUniversity),
      };
    });

  const demoOffers = baseOffers
    .filter((offer) => offer.id !== 2)
    .map((offer) => {
      const skills = offer.skills || [];

      const universities =
        offer.universities ?? (offer.id === 3 ? ["ESI Alger"] : []);

      const access =
        offer.access ?? (universities.length ? "restricted" : "all");

      return {
        ...offer,
        skills,
        universities,
        access,
        matching: calculateMatching(skills, studentSkills),
        accessible: checkAccessibility(access, universities, studentUniversity),
      };
    });

  return [...demoOffers, ...sharedOffers];
}
