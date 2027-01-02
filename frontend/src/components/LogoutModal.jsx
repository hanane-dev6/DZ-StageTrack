import { useEffect, useRef } from "react";
import { LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";

function LogoutModal({ onClose }) {
  const dialogRef = useRef(null);
  const navigate = useNavigate();

  useEffect(() => {
    if (!dialogRef.current.open) {
      dialogRef.current.showModal();
    }
  }, []);

  function handleLogout() {
    onClose();
    navigate("/connexion");
  }

  return (
    <dialog
      ref={dialogRef}
      onCancel={(e) => {
        e.preventDefault();
        onClose();
      }}
      className="fixed m-auto w-[calc(100%-2rem)]
      max-w-[480px] rounded-2xl border border-[#D5E5E5]
      bg-white p-8 text-center shadow-xl backdrop:bg-black/50"
    >
      <div
        className="mx-auto mb-5 flex h-16 w-16
      items-center justify-center rounded-full bg-[#CCFBF1]"
      >
        <LogOut size={32} className="text-[#0D9488]" />
      </div>

      <h2 className="text-2xl font-bold text-[#164E63]">Se déconnecter ?</h2>

      <p className="mt-4 text-[#64748B]">
        Êtes-vous sûr de vouloir vous déconnecter de votre compte DZ-StageTrack
        ?
      </p>

      <div className="mt-7 flex gap-3">
        <button
          type="button"
          onClick={onClose}
          className="flex-1 rounded-lg border
          border-[#D5E5E5] py-3 font-semibold
          text-[#164E63]"
        >
          Annuler
        </button>

        <button
          type="button"
          onClick={handleLogout}
          className="flex-1 rounded-lg bg-[#0D9488]
          py-3 font-semibold text-white"
        >
          Se déconnecter
        </button>
      </div>
    </dialog>
  );
}

export default LogoutModal;
