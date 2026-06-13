/**
 * Top header bar. The title is read from `configs/config.yaml`
 * (project.name / project.title via /config) so it isn't hardcoded,
 * with a sensible default.
 */
export default function Header({ title }) {
  return (
    <header className="app-header">
      <h1>{title || "Corrosion Detector and Assistant"}</h1>
    </header>
  );
}
