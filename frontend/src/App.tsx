import { BrowserRouter, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import CaseDetailPage from "./pages/CaseDetailPage";
import CasesPage from "./pages/CasesPage";
import Dashboard from "./pages/Dashboard";
import MessagePage from "./pages/MessagePage";
import PrivacyPage from "./pages/PrivacyPage";
import ScreenshotPage from "./pages/ScreenshotPage";
import UrlPage from "./pages/UrlPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="message" element={<MessagePage />} />
          <Route path="url" element={<UrlPage />} />
          <Route path="screenshot" element={<ScreenshotPage />} />
          <Route path="cases" element={<CasesPage />} />
          <Route path="cases/:id" element={<CaseDetailPage />} />
          <Route path="privacy" element={<PrivacyPage />} />
          <Route path="*" element={<div className="p-8">Page not found.</div>} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
