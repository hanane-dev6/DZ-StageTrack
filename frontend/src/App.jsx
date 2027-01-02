import { BrowserRouter, Routes, Route } from "react-router-dom";
import { CompanyOffersProvider } from "./context/CompanyOffersContext";
import CompanyApplicationsPage from "./pages/CompanyApplicationsPage";
import RegisterChoicePage from "./pages/RegisterChoicePage";
import StudentRegisterPage from "./pages/StudentRegisterPage";
import CompanyRegisterPage from "./pages/CompanyRegisterPage";
import StudentDashboardPage from "./pages/StudentDashboardPage";
import StudentOffersPage from "./pages/StudentOffersPage";
import StudentOfferDetailsPage from "./pages/StudentOfferDetailsPage";
import StudentApplicationsPage from "./pages/StudentApplicationsPage";
import StudentCVPage from "./pages/StudentCVPage";
import StudentProfilePage from "./pages/StudentProfilePage";
import CompanyDashboardPage from "./pages/CompanyDashboardPage";
import CompanyOffersPage from "./pages/CompanyOffersPage";
import CompanyPublishOfferPage from "./pages/CompanyPublishOfferPage";
import CompanyCandidateCVPage from "./pages/CompanyCandidateCVPage";
import CompanyProfilePage from "./pages/CompanyProfilePage";
import Navbar from "./components/Navbar";
import HomePage from "./pages/HomePage";
import Footer from "./components/Footer";
import LoginPage from "./pages/LoginPage";

function App() {
  return (
    <BrowserRouter>
      <CompanyOffersProvider>
        <Routes>
          <Route
            path="/"
            element={
              <div id="accueil">
                <Navbar />
                <HomePage />
                <Footer />
              </div>
            }
          />

          <Route path="/connexion" element={<LoginPage />} />

          <Route path="/inscription" element={<RegisterChoicePage />} />

          <Route
            path="/inscription/etudiant"
            element={<StudentRegisterPage />}
          />

          <Route
            path="/inscription/entreprise"
            element={<CompanyRegisterPage />}
          />

          <Route
            path="/etudiant/tableau-de-bord"
            element={<StudentDashboardPage />}
          />

          <Route path="/etudiant/offres" element={<StudentOffersPage />} />

          <Route
            path="/etudiant/offres/:id"
            element={<StudentOfferDetailsPage />}
          />

          <Route
            path="/etudiant/candidatures"
            element={<StudentApplicationsPage />}
          />

          <Route path="/etudiant/cv" element={<StudentCVPage />} />

          <Route path="/etudiant/profil" element={<StudentProfilePage />} />

          <Route
            path="/entreprise/tableau-de-bord"
            element={<CompanyDashboardPage />}
          />

          <Route path="/entreprise/offres" element={<CompanyOffersPage />} />

          <Route
            path="/entreprise/publier-offre"
            element={<CompanyPublishOfferPage />}
          />
          <Route
            path="/entreprise/candidatures"
            element={<CompanyApplicationsPage />}
          />
          <Route
            path="/entreprise/candidatures/:id/cv"
            element={<CompanyCandidateCVPage />}
          />
          <Route path="/entreprise/profil" element={<CompanyProfilePage />} />
        </Routes>
      </CompanyOffersProvider>
    </BrowserRouter>
  );
}

export default App;
