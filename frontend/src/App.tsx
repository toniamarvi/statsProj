import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { TopBar } from "./components/TopBar";
import { GamesProvider } from "./hooks/games";
import { Landing } from "./landing/Landing";
import { GameDashboard } from "./pages/GameDashboard";
import { Home } from "./pages/Home";
import { MyTeam } from "./pages/MyTeam";
import { NewGame } from "./pages/NewGame";
import { RosterPage } from "./pages/RosterPage";

/** The product: top bar plus the current page. The marketing page at / sits outside it. */
function ProductLayout() {
  return (
    <GamesProvider>
      <div className="app">
        <TopBar />
        <main>
          <Outlet />
        </main>
      </div>
    </GamesProvider>
  );
}

export function App() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route element={<ProductLayout />}>
        <Route path="/app" element={<Home />} />
        <Route path="/games/new" element={<NewGame />} />
        <Route path="/games/:id" element={<GameDashboard />} />
        <Route path="/games/:id/roster" element={<RosterPage />} />
        <Route path="/my-team" element={<MyTeam />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
