import { lazy, Suspense } from "react";
import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { TopBar } from "./components/TopBar";
import { GamesProvider } from "./hooks/games";
import { Landing } from "./landing/Landing";
import { GameDashboard } from "./pages/GameDashboard";
import { Home } from "./pages/Home";
import { MyTeam } from "./pages/MyTeam";
import { NewGame } from "./pages/NewGame";
import { RosterPage } from "./pages/RosterPage";

const Simulation = lazy(() => import("./pages/Simulation").then((m) => ({ default: m.Simulation })));

/** The product: top bar plus the current page. The marketing page at / sits outside it. */
function ProductLayout() {
  return (
    <GamesProvider>
      <div className="app">
        <TopBar />
        <main>
          <Suspense fallback={<p className="muted">Loading…</p>}>
            <Outlet />
          </Suspense>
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
        <Route path="/games/:id/simulate" element={<Simulation />} />
        <Route path="/my-team" element={<MyTeam />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
