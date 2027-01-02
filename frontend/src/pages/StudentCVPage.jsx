import { useState } from "react";
import { Check, Plus, X } from "lucide-react";
import { useCompanyOffers } from "../context/CompanyOffersContext";
import StudentLayout from "../layouts/StudentLayout";

const inputStyle = `w-full border border-[#C8DBD9]
  rounded-[7px] bg-white px-3 py-2.5
  text-[13px] outline-none focus:border-turquoise`;

const buttonStyle = `border border-[#B8DCD6]
  rounded-lg text-[#0B766C] px-3 py-2.5
  text-xs font-semibold hover:bg-fond`;

// Composant réutilisable pour les champs
function Field({ label, children, full = false }) {
  return (
    <label className={full ? "col-span-full" : ""}>
      <span className="block text-xs font-semibold mb-1.5">{label}</span>

      {children}
    </label>
  );
}

// Composant pour les sections du formulaire
function Panel({ title, children }) {
  return (
    <section
      className="bg-white border border-[#DCE9E8]
      rounded-xl p-5 min-w-0"
    >
      <h2 className="text-base font-bold mb-[15px]">{title}</h2>

      {children}
    </section>
  );
}

// Composant pour les sections de l'aperçu
function PreviewSection({ title, children }) {
  return (
    <section>
      <h3
        className="text-[11px] uppercase tracking-wider
        font-bold text-[#0B766C] border-b
        border-[#DCE9E8] pb-1.5 mb-2"
      >
        {title}
      </h3>

      <div className="text-xs text-[#345661] leading-relaxed">{children}</div>
    </section>
  );
}

function StudentCVPage() {
  // Informations personnelles
  const { studentCV, setStudentCV, studentProfile, setStudentProfile } =
    useCompanyOffers();

  const [cv, setCv] = useState(() => ({
    summary:
      "Étudiant en informatique, intéressé par le développement web et l’analyse de données. Je recherche un stage pour mettre en pratique mes compétences.",
    github: "",
    ...studentCV?.cv,
    ...studentProfile,
  }));

  // Compétences techniques
  const [skills, setSkills] = useState(
    studentCV?.skills ?? ["Python", "SQL", "Git"],
  );
  const [newSkill, setNewSkill] = useState("");

  const availableSkills = [
    "Python",
    "SQL",
    "Git",
    "React",
    "Java",
    "JavaScript",
    "HTML",
    "CSS",
    "C",
    "C++",
  ];

  // Projets et expériences
  const [projects, setProjects] = useState(
    studentCV?.projects ?? [
      {
        title: "Application de gestion de bibliothèque",
        technologies: "Projet universitaire · Python, SQL",
        description:
          "Conception d’une base de données et développement de l’application.",
      },
    ],
  );

  const [editingProject, setEditingProject] = useState(null);

  const [message, setMessage] = useState("");

  // Modifier les informations du CV
  function updateField(name, value) {
    setCv((previous) => ({
      ...previous,
      [name]: value,
    }));
    setMessage("");
  }

  // Ajouter une compétence
  function addSkill() {
    const skill = availableSkills.find(
      (item) => item.toLowerCase() === newSkill.trim().toLowerCase(),
    );

    if (!skill) {
      setMessage("Sélectionnez une compétence du référentiel.");
      return;
    }

    if (!skills.includes(skill)) {
      setSkills([...skills, skill]);
    }

    setNewSkill("");
    setMessage("");
  }

  // Supprimer une compétence
  function removeSkill(skill) {
    setSkills(skills.filter((item) => item !== skill));
    setMessage("");
  }

  // Ajouter un projet
  function addProject() {
    setProjects([
      ...projects,
      {
        title: "",
        technologies: "",
        description: "",
      },
    ]);

    setEditingProject(projects.length);
    setMessage("");
  }

  // Modifier un projet
  function updateProject(index, field, value) {
    setProjects(
      projects.map((project, i) =>
        i === index ? { ...project, [field]: value } : project,
      ),
    );

    setMessage("");
  }

  // Enregistrement provisoire
  function handleSave(e) {
    e.preventDefault();

    setStudentProfile((previous) => ({
      ...previous,
      firstName: cv.firstName,
      lastName: cv.lastName,
      email: cv.email,
      wilaya: cv.wilaya,
      phone: cv.phone,
      university: cv.university,
      speciality: cv.speciality,
      level: cv.level,
    }));

    setStudentCV({
      cv: { ...cv },
      skills: skills,
      projects: projects.filter((project) => project.title.trim()),
    });

    setMessage("Votre CV a été enregistré avec succès !");
  }
  return (
    <StudentLayout title="Mon CV">
      <div className="flex flex-col gap-6">
        {/* Titre et bouton enregistrer */}
        <section
          className="flex flex-wrap items-center
          justify-between gap-4"
        >
          <div>
            <h1 className="text-[29px] font-bold text-[#153D4D]">Mon CV</h1>

            <p className="text-sm text-[#526B72] mt-2">
              Complétez votre CV pour le joindre à vos candidatures.
            </p>
          </div>

          <button
            type="submit"
            form="cv-form"
            className="bg-[#0B766C] text-white
              rounded-lg px-4 py-3 text-[13px]
              font-semibold flex items-center gap-2"
          >
            <Check size={17} />
            Enregistrer le CV
          </button>
        </section>

        {message && (
          <p
            role="status"
            className="bg-[#E5F6F2] text-[#0B766C]
              rounded-lg p-3 text-sm"
          >
            {message}
          </p>
        )}

        <div
          className="grid min-[1051px]:grid-cols-[1.35fr_1fr]
          gap-[18px] items-start"
        >
          {/* ÉDITEUR DU CV */}
          <form
            id="cv-form"
            onSubmit={handleSave}
            className="flex flex-col gap-4 min-w-0"
          >
            {/* Informations personnelles */}
            <Panel title="Informations personnelles">
              <div
                className="grid min-[451px]:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Prénom">
                  <input
                    className={inputStyle}
                    value={cv.firstName}
                    onChange={(e) => updateField("firstName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Nom">
                  <input
                    className={inputStyle}
                    value={cv.lastName}
                    onChange={(e) => updateField("lastName", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Adresse e-mail" full>
                  <input
                    type="email"
                    className={inputStyle}
                    value={cv.email}
                    onChange={(e) => updateField("email", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Wilaya">
                  <input
                    className={inputStyle}
                    value={cv.wilaya}
                    onChange={(e) => updateField("wilaya", e.target.value)}
                    required
                  />
                </Field>

                <Field label="Téléphone (facultatif)">
                  <input
                    type="tel"
                    className={inputStyle}
                    placeholder="Ajouter un numéro"
                    value={cv.phone}
                    onChange={(e) => updateField("phone", e.target.value)}
                  />
                </Field>

                <Field label="Présentation" full>
                  <textarea
                    className={`${inputStyle}
                      min-h-[90px] resize-y`}
                    value={cv.summary}
                    onChange={(e) => updateField("summary", e.target.value)}
                  />
                </Field>
              </div>
            </Panel>

            {/* Formation */}
            <Panel title="Formation">
              <div
                className="grid min-[451px]:grid-cols-2
                gap-x-[14px] gap-y-3"
              >
                <Field label="Établissement" full>
                  <select
                    className={inputStyle}
                    value={cv.university}
                    onChange={(e) => updateField("university", e.target.value)}
                  >
                    <option>Université d’Annaba</option>
                    <option>ESI Alger</option>
                    <option>Université de Béjaïa</option>
                  </select>
                </Field>

                <Field label="Spécialité">
                  <select
                    className={inputStyle}
                    value={cv.speciality}
                    onChange={(e) => updateField("speciality", e.target.value)}
                  >
                    <option>Informatique</option>
                    <option>Génie logiciel</option>
                    <option>Data Science</option>
                  </select>
                </Field>

                <Field label="Niveau d'études">
                  <select
                    className={inputStyle}
                    value={cv.level}
                    onChange={(e) => updateField("level", e.target.value)}
                  >
                    <option>1CS</option>
                    <option>2CS</option>
                    <option>3CS</option>
                    <option>Licence</option>
                    <option>Master</option>
                  </select>
                </Field>
              </div>
            </Panel>

            {/* Compétences techniques */}
            <Panel title="Compétences techniques">
              <p className="text-[13px] text-[#526B72] mb-3">
                Sélectionnez vos compétences dans le référentiel. Elles servent
                au calcul du matching.
              </p>

              <div className="flex flex-wrap gap-2">
                {skills.map((skill) => (
                  <span
                    key={skill}
                    className="bg-[#E1F5F1]
                      text-[#0B766C] text-xs font-semibold
                      rounded-md px-2.5 py-1.5
                      flex items-center gap-2"
                  >
                    {skill}

                    <button
                      type="button"
                      aria-label={`Supprimer ${skill}`}
                      onClick={() => removeSkill(skill)}
                    >
                      <X size={13} />
                    </button>
                  </span>
                ))}
              </div>

              <div
                className="flex flex-wrap items-center
                gap-2 mt-3"
              >
                <input
                  list="skills-list"
                  aria-label="Rechercher une compétence"
                  className={`${inputStyle} flex-1 min-w-[100px]`}
                  placeholder="Rechercher une compétence..."
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                />

                <datalist id="skills-list">
                  {availableSkills
                    .filter((skill) => !skills.includes(skill))
                    .map((skill) => (
                      <option key={skill} value={skill} />
                    ))}
                </datalist>

                <button
                  type="button"
                  onClick={addSkill}
                  className={`${buttonStyle}
                    flex items-center gap-1`}
                >
                  <Plus size={14} />
                  Ajouter
                </button>
              </div>
            </Panel>

            {/* Projets et expériences */}
            <Panel title="Projets et expériences">
              {projects.map((project, index) => (
                <div
                  key={index}
                  className="border border-[#DCE9E8]
                    rounded-lg p-3 mb-3"
                >
                  {editingProject === index ? (
                    <div className="flex flex-col gap-2">
                      <Field label="Titre du projet">
                        <input
                          className={inputStyle}
                          value={project.title}
                          onChange={(e) =>
                            updateProject(index, "title", e.target.value)
                          }
                        />
                      </Field>

                      <Field label="Technologies">
                        <input
                          className={inputStyle}
                          value={project.technologies}
                          onChange={(e) =>
                            updateProject(index, "technologies", e.target.value)
                          }
                        />
                      </Field>

                      <Field label="Description">
                        <textarea
                          className={inputStyle}
                          value={project.description}
                          onChange={(e) =>
                            updateProject(index, "description", e.target.value)
                          }
                        />
                      </Field>

                      <button
                        type="button"
                        onClick={() => {
                          if (!project.title.trim()) {
                            setMessage("Renseignez le titre du projet.");
                            return;
                          }
                          setEditingProject(null);
                        }}
                        className={buttonStyle}
                      >
                        Terminer
                      </button>
                    </div>
                  ) : (
                    <>
                      <div
                        className="flex justify-between
                        items-start gap-2"
                      >
                        <h3 className="text-[13px] font-bold">
                          {project.title}
                        </h3>

                        <button
                          type="button"
                          onClick={() => setEditingProject(index)}
                          className="text-xs text-[#0B766C]
                            font-semibold"
                        >
                          Modifier
                        </button>
                      </div>

                      <p className="text-xs text-[#526B72] mt-1">
                        {project.technologies}
                      </p>

                      <p className="text-xs text-[#526B72] mt-1">
                        {project.description}
                      </p>
                    </>
                  )}
                </div>
              ))}

              <button
                type="button"
                onClick={addProject}
                disabled={editingProject !== null}
                className={`${buttonStyle} disabled:opacity-50`}
              >
                + Ajouter un projet ou une expérience
              </button>
            </Panel>

            {/* Profil GitHub */}
            <Panel title="Profil GitHub">
              <label
                htmlFor="githubUsername"
                className="block text-xs font-semibold mb-2"
              >
                Nom d'utilisateur GitHub (facultatif)
              </label>

              <div className="flex flex-wrap gap-2">
                <input
                  id="githubUsername"
                  className={`${inputStyle} flex-1 min-w-[100px]`}
                  placeholder="exemple-utilisateur"
                  value={cv.github}
                  onChange={(e) => updateField("github", e.target.value)}
                />

                <button
                  type="button"
                  className={buttonStyle}
                  onClick={() =>
                    setMessage(
                      "La synchronisation GitHub sera reliée au backend.",
                    )
                  }
                >
                  Synchroniser
                </button>
              </div>

              <p className="text-[13px] text-[#526B72] mt-2">
                Importez les dépôts publics et les langages principaux de votre
                profil.
              </p>
            </Panel>
          </form>

          {/* APERÇU DU CV */}
          <aside
            className="bg-white border
            border-[#DCE9E8] rounded-xl overflow-hidden"
          >
            <header
              className="flex flex-wrap items-center
              justify-between gap-2 px-4 py-4
              border-b border-[#DCE9E8]"
            >
              <h2 className="text-[15px] font-bold">Aperçu du CV</h2>

              <span
                className="text-xs
                font-semibold text-[#0B766C]"
              >
                Version actuelle
              </span>
            </header>

            <div className="m-4 border border-[#DCE9E8]">
              {/* En-tête du CV */}
              <div className="bg-petrole text-white p-5">
                <h2 className="text-[23px] font-bold break-words">
                  {cv.firstName} {cv.lastName}
                </h2>

                <p className="text-xs text-[#D6EDEB] mt-1">
                  Étudiant en {cv.speciality.toLowerCase()}
                  {" · "}
                  {cv.level}
                </p>

                <p
                  className="text-[11px] text-[#D6EDEB]
                  mt-3 break-words"
                >
                  {cv.email} · {cv.wilaya}, Algérie
                </p>

                {cv.phone && (
                  <p className="text-[11px] text-[#D6EDEB] mt-1">{cv.phone}</p>
                )}
              </div>

              {/* Corps du CV */}
              <div className="p-[17px] flex flex-col gap-[18px]">
                <PreviewSection title="Présentation">
                  <p className="whitespace-pre-wrap break-words">
                    {cv.summary}
                  </p>
                </PreviewSection>

                <PreviewSection title="Formation">
                  <p className="font-bold">{cv.university}</p>

                  <p className="mt-1">
                    {cv.speciality} ·{" "}
                    {cv.level === "1CS"
                      ? "Première année cycle supérieur (1CS)"
                      : cv.level}
                  </p>
                </PreviewSection>

                <PreviewSection title="Compétences">
                  <div className="flex flex-wrap gap-1.5">
                    {skills.map((skill) => (
                      <span
                        key={skill}
                        className="bg-[#EFF5F4]
                          rounded px-2 py-1 text-[11px]"
                      >
                        {skill}
                      </span>
                    ))}
                  </div>
                </PreviewSection>

                <PreviewSection title="Projets et expériences">
                  {projects
                    .filter((project) => project.title.trim())
                    .map((project, index) => (
                      <div key={index} className="mb-3">
                        <p className="font-bold break-words">{project.title}</p>

                        <p className="mt-1 break-words">
                          {project.technologies}
                        </p>

                        <p className="mt-1 break-words">
                          {project.description}
                        </p>
                      </div>
                    ))}
                </PreviewSection>
              </div>
            </div>

            <p className="px-4 pb-4 text-[11px] text-[#526B72]">
              Le CV est consultable par les entreprises auxquelles vous envoyez
              une candidature.
            </p>
          </aside>
        </div>
      </div>
    </StudentLayout>
  );
}

export default StudentCVPage;
