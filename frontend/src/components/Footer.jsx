function Footer() {
  return (
    <footer className="bg-petrole text-white max-w-[1440px] mx-auto pt-[34px] pb-6">
      <div className="max-w-[1316px] mx-auto px-6">
        <h2 className="text-[29px] font-bold text-center mb-[11px]">
          Un espace pensé pour chaque ambition.
        </h2>

        <p className="text-menthe text-center text-lg mb-[35px]">
          Découvrez votre espace personnel et les possibilités offertes par
          DZ-StageTrack.
        </p>

        <div className="flex items-center justify-between gap-5 border-t border-[#467889] pt-[21px] max-[650px]:flex-wrap">
          <a href="#accueil" className="flex items-center gap-3">
            <span className="grid place-items-center w-9 h-9 rounded-[10px] bg-[#0B766C] text-xl">
              🎓
            </span>

            <span className="text-lg font-bold">
              DZ-<span className="text-[#99F6E4]">StageTrack</span>
            </span>
          </a>

          <p className="text-menthe text-sm">© 2026 DZ-StageTrack</p>
        </div>
      </div>
    </footer>
  );
}

export default Footer;
