import { Navigate, Route, Routes } from "react-router-dom";
import { TopBar } from "./components/TopBar";
import { GamesProvider } from "./hooks/games";
import { GameDashboard } from "./pages/GameDashboard";
import { Home } from "./pages/Home";
import { MyTeam } from "./pages/MyTeam";
import { NewGame } from "./pages/NewGame";
import { RosterPage } from "./pages/RosterPage";

export function App() {
  return (
    <GamesProvider>
      <div className="app">
        <TopBar />
        <main>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/games/new" element={<NewGame />} />
            <Route path="/games/:id" element={<GameDashboard />} />
            <Route path="/games/:id/roster" element={<RosterPage />} />
            <Route path="/my-team" element={<MyTeam />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </GamesProvider>
  );
}
