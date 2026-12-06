import { useEffect, useState } from "react";
import { Link, NavLink } from "react-router-dom";
import { navLinks } from "../../data/navLinks.js";
import { useAuth } from "../../context/AuthContext.jsx";
import { getInitials } from "../../utils/validation.js";
import { fetchSavedCount } from "../../services/listingsApi.js";

const savedAction = {
  label: "My saved",
  to: "/compare",
  style: "dark",
};

function AppNavbar({ action = savedAction }) {
  const { user } = useAuth();
  const [savedCount, setSavedCount] = useState(null);
  const showsSavedCount = action === savedAction && Boolean(user);

  useEffect(() => {
    if (!showsSavedCount) return undefined;
    const controller = new AbortController();
    fetchSavedCount(controller.signal)
      .then((result) => setSavedCount(result.count))
      .catch(() => {});
    return () => controller.abort();
  }, [showsSavedCount]);

  const actionLabel = showsSavedCount && savedCount !== null ? `${action.label} (${savedCount})` : action && action.label;

  return (
    <nav className="app-navbar" aria-label="Main">
      <div className="app-navbar__left">
        <Link className="brand brand--small" to="/" aria-label="Vestrata home">
          <img src="/logo.svg" alt="" width="34" height="34" />
          <span className="brand__name">Vestrata</span>
        </Link>
        <ul className="app-navbar__links">
          {navLinks.map((link) => (
            <li key={link.href}>
              <NavLink
                to={link.href}
                className={({ isActive }) => (isActive ? "app-navbar__link app-navbar__link--active" : "app-navbar__link")}
              >
                {link.label}
              </NavLink>
            </li>
          ))}
        </ul>
      </div>
      <div className="app-navbar__right">
        {user ? (
          <NavLink
            to="/profile"
            className={({ isActive }) => (isActive ? "account-chip account-chip--active" : "account-chip")}
            aria-label="My account"
          >
            <span className="account-chip__avatar">{getInitials(user.fullName)}</span>
            My account
          </NavLink>
        ) : (
          <Link className="account-chip" to="/login">
            Sign in
          </Link>
        )}
        {action && (
          <Link className={`btn btn--${action.style} btn--compact`} to={action.to}>
            {actionLabel}
          </Link>
        )}
      </div>
    </nav>
  );
}

export default AppNavbar;
