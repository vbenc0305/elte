import { Navigate, Route, Routes, useLocation } from 'react-router-dom';
import { Layout } from './components/Layout';
import { SourceProvider } from './components/SourceDrawer';
import { Spinner } from './components/ui';
import { AssessmentPage } from './pages/AssessmentPage';
import { AssessmentsPage } from './pages/AssessmentsPage';
import { AuthPage } from './pages/AuthPage';
import { ChapterPage } from './pages/ChapterPage';
import { ConceptPage, ConceptsPage } from './pages/ConceptsPage';
import { Dashboard } from './pages/Dashboard';
import { LearningPath } from './pages/LearningPath';
import { LessonPage } from './pages/LessonPage';
import { LibraryPage } from './pages/LibraryPage';
import { MaterialPage } from './pages/MaterialPage';
import { PracticePage } from './pages/PracticePage';
import { ReviewPage } from './pages/ReviewPage';
import { SettingsPage } from './pages/SettingsPage';
import { StatsPage } from './pages/StatsPage';
import { useAuth } from './state';

function RequireAuth() {
  const { user, loading } = useAuth();
  const loc = useLocation();
  if (loading) return <Spinner label="Starting" />;
  if (!user) return <Navigate to="/login" replace state={{ from: loc.pathname }} />;
  return (
    <SourceProvider>
      <Layout />
    </SourceProvider>
  );
}

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<AuthPage />} />
      <Route element={<RequireAuth />}>
        <Route index element={<Dashboard />} />
        <Route path="path" element={<LearningPath />} />
        <Route path="chapters/:id" element={<ChapterPage />} />
        <Route path="lessons/:id" element={<LessonPage />} />
        <Route path="review" element={<ReviewPage />} />
        <Route path="practice" element={<PracticePage />} />
        <Route path="concepts" element={<ConceptsPage />} />
        <Route path="concepts/:id" element={<ConceptPage />} />
        <Route path="assessments" element={<AssessmentsPage />} />
        <Route path="assessments/:id" element={<AssessmentPage />} />
        <Route path="stats" element={<StatsPage />} />
        <Route path="library" element={<LibraryPage />} />
        <Route path="library/:id" element={<MaterialPage />} />
        <Route path="settings" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
}
