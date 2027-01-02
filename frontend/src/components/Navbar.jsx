import Logo from "./Logo";

function Navbar() {
  return (
    <header className="bg-white border-b border-gray-200">
      <nav className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <Logo />

        <div className="flex items-center gap-8">
          <a href="/" className="font-medium text-turquoise">
            Accueil
          </a>

          <a
            href="#apropos"
            className="font-medium text-petrole hover:text-turquoise"
          >
            À propos
          </a>

          <a
            href="/connexion"
            className="border border-petrole text-petrole px-6 py-2 rounded-lg hover:bg-petrole hover:text-white transition-colors"
          >
            Connexion
          </a>
        </div>
      </nav>
    </header>
  );
}

export default Navbar;
