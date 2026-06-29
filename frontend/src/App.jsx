import { BrowserRouter, Routes, Route } from "react-router-dom";
import Sidebar from "./components/Sidebar";
import "./style.css";

import Dashboard from "./pages/Dashboard";
import MaterialAnalysis from "./pages/MaterialAnalysis";
import ExamFocus from "./pages/ExamFocus";
import StudyPlan from "./pages/StudyPlan";
import DayStudy from "./pages/DayStudy";
import ReadingCoach from "./pages/ReadingCoach";
import WritingCoach from "./pages/WritingCoach";
import SpeakingCoach from "./pages/SpeakingCoach";
import ListeningCoach from "./pages/ListeningCoach";
import ErrorNotebook from "./pages/ErrorNotebook";
import Progress from "./pages/Progress";

export default function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Sidebar />
        <main className="main">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/materials" element={<MaterialAnalysis />} />
            <Route path="/focus" element={<ExamFocus />} />
            <Route path="/plan" element={<StudyPlan />} />
            <Route path="/day/:day" element={<DayStudy />} />
            <Route path="/reading" element={<ReadingCoach />} />
            <Route path="/writing" element={<WritingCoach />} />
            <Route path="/speaking" element={<SpeakingCoach />} />
            <Route path="/listening" element={<ListeningCoach />} />
            <Route path="/errors" element={<ErrorNotebook />} />
            <Route path="/progress" element={<Progress />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
