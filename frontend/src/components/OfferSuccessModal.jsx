import { useEffect, useRef } from "react";
import { Check } from "lucide-react";
import { Link } from "react-router-dom";

function OfferSuccessModal({ onClose }) {
  const dialogRef = useRef(null);

  useEffect(() => {
    if (!dialogRef.current.open) {
      dialogRef.current.showModal();
    }
  }, []);

  return (
    <dialog
      ref={dialogRef}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      className="fixed m-auto w-[calc(100%-2rem)] max-w-[480px]
      rounded-2xl border border-[#D5E5E5] bg-white
      p-8 text-center shadow-xl backdrop:bg-black/50"
    >
      <div
        className="mx-auto mb-4 flex h-14 w-14
      items-center justify-center rounded-full bg-[#CCFBF1]"
      >
        <Check size={30} className="text-[#0D9488]" />
      </div>

      <h2 className="text-2xl font-bold text-[#164E63]">
        Offre publiée avec succès !
      </h2>

      <p className="mt-3 text-[#64748B]">
        Votre offre de stage a été ajoutée à votre espace entreprise en mode
        démonstration.
      </p>

      <div
        className="my-4 rounded-lg border border-[#D5E5E5]
      bg-[#F1FAF9] p-3 text-sm text-[#164E63]"
      >
        <span className="mr-2 text-green-600">●</span>
        Statut : <strong>Publiée</strong>
      </div>

      <Link
        to="/entreprise/offres"
        onClick={onClose}
        className="block rounded-lg bg-[#0D9488]
        py-3 font-semibold text-white"
      >
        Voir mes offres
      </Link>

      <Link
        to="/entreprise/tableau-de-bord"
        onClick={onClose}
        className="mt-4 block font-semibold text-[#0D9488]"
      >
        Retour au tableau de bord
      </Link>
    </dialog>
  );
}

export default OfferSuccessModal;
