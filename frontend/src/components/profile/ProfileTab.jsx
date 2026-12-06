import { useState } from "react";
import { accountStats, profileStates } from "../../data/profile.js";
import { checkUsername } from "../../utils/validation.js";

function ProfileTab({ user, initials, onSave }) {
  const [fullName, setFullName] = useState(user.fullName);
  const [username, setUsername] = useState(user.username);
  const [contactEmail, setContactEmail] = useState(user.email);
  const [phone, setPhone] = useState("");
  const [state, setState] = useState(user.state);
  const [city, setCity] = useState(user.city);

  const usernameCheck = checkUsername(username, user.username);
  const cleanUsername = username.trim().toLowerCase();
  const hasChanges = fullName.trim() !== user.fullName || cleanUsername !== user.username;
  const canSave = hasChanges && usernameCheck.isValid && fullName.trim() !== "";

  const resetForm = () => {
    setFullName(user.fullName);
    setUsername(user.username);
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    if (!canSave) return;
    setUsername(cleanUsername);
    onSave({ fullName: fullName.trim(), username: cleanUsername });
  };

  return (
    <div className="settings-stage">
      <div className="settings-stage__heading">
        <h1 className="settings-stage__title">Profile</h1>
        <p className="stage__subtitle">Your name and username show on saved reports you share.</p>
      </div>

      <div className="stat-grid">
        {accountStats.map((stat) => (
          <div key={stat.label} className="settings-card settings-card--small">
            <span className="settings-card__label">{stat.label}</span>
            <strong className="settings-card__value">{stat.value}</strong>
          </div>
        ))}
      </div>

      <form className="settings-card settings-card--form" onSubmit={handleSubmit}>
        <div className="avatar-row">
          <span className="avatar-row__avatar">{initials}</span>
          <div className="avatar-row__actions">
            <button type="button" className="btn btn--line btn--small-pill">
              Upload photo
            </button>
            <button type="button" className="btn btn--ghost btn--small-pill">
              Remove
            </button>
          </div>
        </div>

        <div className="settings-grid">
          <label className="form-field">
            <span className="settings-label">Full name</span>
            <input
              className="settings-input"
              type="text"
              value={fullName}
              onChange={(event) => setFullName(event.target.value)}
              autoComplete="name"
            />
          </label>

          <label className="form-field">
            <span className="settings-label">Username</span>
            <span className="username-input">
              <span className="username-input__at">@</span>
              <input
                className="settings-input username-input__field"
                type="text"
                value={username}
                onChange={(event) => setUsername(event.target.value)}
                autoComplete="username"
              />
            </span>
            <span className={usernameCheck.isValid ? "field-message text-good" : "field-message text-bad"}>
              {usernameCheck.message}
            </span>
          </label>

          <label className="form-field">
            <span className="settings-label">Sign-in email</span>
            <input className="settings-input" type="email" value={user.email} readOnly />
            <span className="field-help">From Google. Change it in your Google account.</span>
          </label>

          <label className="form-field">
            <span className="settings-label">Contact email</span>
            <input
              className="settings-input"
              type="email"
              value={contactEmail}
              onChange={(event) => setContactEmail(event.target.value)}
              autoComplete="email"
            />
            <span className="field-help">Where we send your alerts.</span>
          </label>

          <label className="form-field">
            <span className="settings-label">Phone</span>
            <input
              className="settings-input"
              type="tel"
              value={phone}
              onChange={(event) => setPhone(event.target.value)}
              placeholder="Optional"
              autoComplete="tel"
            />
          </label>

          <div className="settings-grid settings-grid--tight">
            <label className="form-field">
              <span className="settings-label">State</span>
              <select className="settings-input" value={state} onChange={(event) => setState(event.target.value)}>
                {profileStates.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </select>
            </label>
            <label className="form-field">
              <span className="settings-label">City</span>
              <input
                className="settings-input"
                type="text"
                value={city}
                onChange={(event) => setCity(event.target.value)}
                autoComplete="address-level2"
              />
            </label>
          </div>
        </div>

        <div className="settings-actions">
          <button type="button" className="btn btn--line btn--small-pill" onClick={resetForm}>
            Cancel
          </button>
          <button type="submit" className="btn btn--primary btn--small-pill" disabled={!canSave}>
            Save changes
          </button>
        </div>
      </form>
    </div>
  );
}

export default ProfileTab;

import { useEffect, useState } from "react";
import { usStates } from "../../data/formOptions.js";
import { checkUsername } from "../../utils/validation.js";
import { checkUsernameAvailable, updateMe } from "../../services/authApi.js";

const CHECK_DELAY_MS = 350;
const EMAIL_PATTERN = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function formatMemberSince(date) {
  return new Date(date).toLocaleDateString("en-US", { month: "short", year: "numeric" });
}

function getFormValues(user) {
  return {
    fullName: user.fullName,
    username: user.username,
    contactEmail: user.contactEmail || "",
    phone: user.phone || "",
    state: user.state || usStates[0],
    city: user.city || "",
  };
}

function ProfileTab({ user, initials, onSaved }) {
  const [form, setForm] = useState(() => getFormValues(user));
  const [serverCheck, setServerCheck] = useState(null);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState("");

  const cleanUsername = form.username.trim().toLowerCase();
  const localCheck = checkUsername(form.username, user.username);
  const usernameCheck =
    localCheck.isValid && cleanUsername !== user.username && serverCheck && serverCheck.username === cleanUsername
      ? { isValid: serverCheck.available, message: serverCheck.message }
      : localCheck;

  useEffect(() => {
    if (!localCheck.isValid || cleanUsername === user.username) return undefined;
    const controller = new AbortController();
    const timer = setTimeout(() => {
      checkUsernameAvailable(cleanUsername, controller.signal)
        .then((result) => setServerCheck({ ...result, username: cleanUsername }))
        .catch(() => {});
    }, CHECK_DELAY_MS);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [cleanUsername, localCheck.isValid, user.username]);

  const original = getFormValues(user);
  const hasChanges = Object.keys(form).some((key) => form[key].trim() !== original[key]);
  const isUsernameReady = cleanUsername === user.username || (usernameCheck.isValid && usernameCheck.message !== "Checking…");
  const isEmailValid = !form.contactEmail.trim() || EMAIL_PATTERN.test(form.contactEmail.trim());
  const canSave = hasChanges && isUsernameReady && isEmailValid && form.fullName.trim().length > 1 && !isSaving;

  const updateField = (field, value) => {
    setForm((current) => ({ ...current, [field]: value }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    if (!canSave) return;
    setIsSaving(true);
    setError("");
    try {
      const saved = await updateMe({
        fullName: form.fullName.trim(),
        username: cleanUsername,
        contactEmail: form.contactEmail.trim() || null,
        phone: form.phone.trim(),
        state: form.state,
        city: form.city.trim(),
      });
      setForm(getFormValues(saved));
      onSaved(saved);
    } catch (saveError) {
      setError(saveError.message);
    } finally {
      setIsSaving(false);
    }
  };

  const stats = [
    { label: "Member since", value: formatMemberSince(user.createdAt) },
    { label: "Signs in with", value: user.hasGoogle ? "Google" : "Email" },
    { label: "Home state", value: user.state || "Not set" },
  ];

  return (
    <div className="settings-stage">
      <div className="settings-stage__heading">
        <h1 className="settings-stage__title">Profile</h1>
        <p className="stage__subtitle">Your name and username show on saved reports you share.</p>
      </div>

      <div className="stat-grid">
        {stats.map((stat) => (
          <div key={stat.label} className="settings-card settings-card--small">
            <span className="settings-card__label">{stat.label}</span>
            <strong className="settings-card__value">{stat.value}</strong>
          </div>
        ))}
      </div>

      <form className="settings-card settings-card--form" onSubmit={handleSubmit}>
        <div className="avatar-row">
          <span className="avatar-row__avatar">{initials}</span>
        </div>

        <div className="settings-grid">
          <label className="form-field">
            <span className="settings-label">Full name</span>
            <input
              className="settings-input"
              type="text"
              value={form.fullName}
              onChange={(event) => updateField("fullName", event.target.value)}
              autoComplete="name"
            />
          </label>

          <label className="form-field">
            <span className="settings-label">Username</span>
            <span className="username-input">
              <span className="username-input__at">@</span>
              <input
                className="settings-input username-input__field"
                type="text"
                value={form.username}
                onChange={(event) => updateField("username", event.target.value)}
                autoComplete="username"
              />
            </span>
            <span className={usernameCheck.isValid ? "field-message text-good" : "field-message text-bad"}>
              {usernameCheck.message}
            </span>
          </label>

          <label className="form-field">
            <span className="settings-label">Sign-in email</span>
            <input className="settings-input" type="email" value={user.email} readOnly />
            <span className="field-help">
              {user.hasGoogle ? "From Google. Change it in your Google account." : "The email you sign in with."}
            </span>
          </label>

          <label className="form-field">
            <span className="settings-label">Contact email</span>
            <input
              className="settings-input"
              type="email"
              value={form.contactEmail}
              onChange={(event) => updateField("contactEmail", event.target.value)}
              autoComplete="email"
            />
            <span className={isEmailValid ? "field-help" : "field-message text-bad"}>
              {isEmailValid ? "Where we send your alerts." : "Please check this email."}
            </span>
          </label>

          <label className="form-field">
            <span className="settings-label">Phone</span>
            <input
              className="settings-input"
              type="tel"
              value={form.phone}
              onChange={(event) => updateField("phone", event.target.value)}
              placeholder="Optional"
              autoComplete="tel"
            />
          </label>

          <div className="settings-grid settings-grid--tight">
            <label className="form-field">
              <span className="settings-label">State</span>
              <select
                className="settings-input"
                value={form.state}
                onChange={(event) => updateField("state", event.target.value)}
              >
                {usStates.map((name) => (
                  <option key={name}>{name}</option>
                ))}
              </select>
            </label>
            <label className="form-field">
              <span className="settings-label">City</span>
              <input
                className="settings-input"
                type="text"
                value={form.city}
                onChange={(event) => updateField("city", event.target.value)}
                autoComplete="address-level2"
              />
            </label>
          </div>
        </div>

        {error && (
          <p className="field-message text-bad" role="alert">
            {error}
          </p>
        )}

        <div className="settings-actions">
          <button
            type="button"
            className="btn btn--line btn--small-pill"
            onClick={() => setForm(getFormValues(user))}
            disabled={!hasChanges || isSaving}
          >
            Cancel
          </button>
          <button type="submit" className="btn btn--primary btn--small-pill" disabled={!canSave}>
            {isSaving ? "Saving…" : "Save changes"}
          </button>
        </div>
      </form>
    </div>
  );
}

export default ProfileTab;
