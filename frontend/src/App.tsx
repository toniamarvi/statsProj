import { NavLink, Route, Routes } from "react-router-dom";
import { Dashboard } from "./pages/Dashboard";
import { MyTeam } from "./pages/MyTeam";

export function App() {
  return (
    <div className="app">
      <header className="topbar">
        <span className="brand">statsProj</span>
        <select className="game-select" disabled aria-label="Select game">
          <option>No games yet</option>
        </select>
        <nav>
          <NavLink to="/" end>
            Dashboard
          </NavLink>
          <NavLink to="/my-team">My Team</NavLink>
        </nav>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/my-team" element={<MyTeam />} />
        </Routes>
      </main>
    </div>
  );
}
