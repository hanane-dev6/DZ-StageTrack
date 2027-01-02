import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { Check } from "lucide-react";

function ApplicationSuccessModal({ onClose }) {
  const dialogRef = useRef(null);

  // Ouvrir la fenêtre modale
  useEffect(() => {
    const dialog = dialogRef.current;

    if (dialog && !dialog.open) {
      dialog.showModal();
    }
  }, []);

  return (
    <dialog
      ref={dialogRef}
      aria-labelledby="confirmation-title"
      aria-describedby="confirmation-description"
      onClose={onClose}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      onClick={(e) => {
        if (e.target === e.currentTarget) {
          onClose();
        }
      }}
      className="fixed inset-0 m-auto
        w-[620px] max-w-[calc(100vw-32px)]
        max-h-[90vh] overflow-y-auto
        bg-white rounded-[20px]
        border border-[#DCE9E8]
        text-petrole shadow-xl
        backdrop:bg-black/40"
    >
      <div
        className="flex flex-col items-center
        text-center px-10 py-10 gap-4"
      >
        {/* Icône de confirmation */}
        <div
          className="w-[76px] h-[76px]
          rounded-full bg-menthe
          flex items-center justify-center
          text-turquoise"
        >
          <Check size={42} strokeWidth={3} />
        </div>

        {/* Titre */}
        <h2
          id="confirmation-title"
          className="text-[30px] font-bold
            leading-tight text-petrole"
        >
          Candidature envoyée !
        </h2>

        {/* Message de démonstration */}
        <p id="confirmation-description" className="text-base text-[#526B72]">
          Votre candidature et votre CV ont été transmis à l'entreprise avec
          succès dans ce scénario de démonstration.
        </p>

        {/* Statut */}
        <div
          className="w-full bg-fond
          border border-[#DCE9E8] rounded-xl
          py-3 px-4 flex items-center
          justify-center gap-2 text-sm"
        >
          <span
            className="w-2.5 h-2.5
            rounded-full bg-amber-500"
          />

          <span>
            Statut : <strong>En attente</strong>
          </span>
        </div>

        {/* Voir les candidatures */}
        <Link
          to="/etudiant/candidatures"
          onClick={onClose}
          className="w-full bg-turquoise text-white
            rounded-xl py-4 px-4 font-semibold
            text-sm text-center hover:bg-[#0B766C]"
        >
          Voir mes candidatures
        </Link>

        {/* Continuer la recherche */}
        <Link
          to="/etudiant/offres"
          onClick={onClose}
          className="text-turquoise font-semibold
            text-sm hover:underline py-1"
        >
          Continuer ma recherche
        </Link>

        <p className="text-[11px] text-[#526B72]">
          Mode démonstration : aucun CV réel n'a été envoyé.
        </p>
      </div>
    </dialog>
  );
}

export default ApplicationSuccessModal;
