import { useCallback, useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import AppNavbar from "../components/layout/AppNavbar.jsx";
import PickView from "../components/compare/PickView.jsx";
import CompareDashboard from "../components/compare/CompareDashboard.jsx";
import ScoreDrawer from "../components/compare/ScoreDrawer.jsx";
import { MAX_SELECTED, MIN_SELECTED } from "../data/savedProperties.js";
import { fetchSavedProperties } from "../services/listingsApi.js";

const navbarAction = { label: "Analyze a new property", to: "/analyze", style: "primary" };
const DEFAULT_PICK_COUNT = 3;

function ComparePage() {
  const location = useLocation();
  const [properties, setProperties] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState("");
  const [selectedIds, setSelectedIds] = useState([]);
  const [view, setView] = useState("pick");
  const [explainedId, setExplainedId] = useState(null);

  useEffect(() => {
    const controller = new AbortController();
    fetchSavedProperties(controller.signal)
      .then((saved) => {
        setProperties(saved);
        setSelectedIds(saved.slice(0, DEFAULT_PICK_COUNT).map((property) => property.id));
      })
      .catch((requestError) => {
        if (requestError.name !== "AbortError") setError(requestError.message);
      })
      .finally(() => setIsLoading(false));
    return () => controller.abort();
  }, []);

  const selectedProperties = selectedIds
    .map((id) => properties.find((property) => property.id === id))
    .filter(Boolean);
  const explainedProperty = properties.find((property) => property.id === explainedId);
  const justSaved = location.state && location.state.savedId;

  const toggleProperty = (id) => {
    if (selectedIds.includes(id)) {
      const remaining = selectedIds.filter((selectedId) => selectedId !== id);
      setSelectedIds(remaining);
      if (remaining.length < MIN_SELECTED) setView("pick");
    } else if (selectedIds.length < MAX_SELECTED) {
      setSelectedIds([...selectedIds, id]);
    }
  };

  const closeDrawer = useCallback(() => setExplainedId(null), []);

  let content;
  if (isLoading) {
    content = <p className="page-loading">Loading your saved properties…</p>;
  } else if (error) {
    content = <p className="page-loading">{error}</p>;
  } else if (properties.length < MIN_SELECTED) {
    content = (
      <section className="compare-empty">
        <h1 className="compare-stage__title">Compare properties</h1>
        <p className="stage__subtitle stage__subtitle--large">
          {properties.length === 0
            ? "You have no saved properties yet. Analyze a home and press Save & add to compare."
            : "You have 1 saved property. Save at least one more to compare them side by side."}
        </p>
        <Link className="btn btn--primary" to="/analyze">
          Analyze a property
        </Link>
      </section>
    );
  } else if (view === "pick") {
    content = (
      <PickView
        properties={properties}
        selectedIds={selectedIds}
        onToggle={toggleProperty}
        onCompare={() => setView("dashboard")}
      />
    );
  } else {
    content = (
      <CompareDashboard
        properties={selectedProperties}
        onChangeSelection={() => setView("pick")}
        onRemove={toggleProperty}
        onExplain={setExplainedId}
      />
    );
  }

  return (
    <div className="app-page">
      <AppNavbar action={navbarAction} />

      {justSaved && !isLoading && !error && <p className="compare-saved">Saved. It is now in your list below.</p>}

      {content}

      {explainedProperty && (
        <ScoreDrawer property={explainedProperty} comparedProperties={selectedProperties} onClose={closeDrawer} />
      )}
    </div>
  );
}

export default ComparePage;
