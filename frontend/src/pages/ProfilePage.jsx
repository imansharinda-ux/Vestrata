import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import AppNavbar from "../components/layout/AppNavbar.jsx";
import ProfileSidebar from "../components/profile/ProfileSidebar.jsx";
import ProfileTab from "../components/profile/ProfileTab.jsx";
import SecurityTab from "../components/profile/SecurityTab.jsx";
import PreferencesTab from "../components/profile/PreferencesTab.jsx";
import AccountTab from "../components/profile/AccountTab.jsx";
import Toast from "../components/common/Toast.jsx";
import { useAuth } from "../context/AuthContext.jsx";
import { getInitials } from "../utils/validation.js";

const TOAST_DURATION_MS = 2600;

function ProfilePage() {
  const navigate = useNavigate();
  const { user, updateUser, signOut } = useAuth();
  const [activeTab, setActiveTab] = useState("profile");
  const [toast, setToast] = useState(null);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(null), TOAST_DURATION_MS);
    return () => clearTimeout(timer);
  }, [toast]);

  const showToast = (message) => {
    setToast({ message, id: Date.now() });
  };

  const saveUser = (savedUser, message) => {
    updateUser(savedUser);
    showToast(message);
  };

  const leave = () => {
    signOut();
    navigate("/login", { replace: true });
  };

  const initials = getInitials(user.fullName);

  return (
    <div className="app-page">
      <AppNavbar action={null} />

      <div className="settings">
        <ProfileSidebar
          user={user}
          initials={initials}
          activeTab={activeTab}
          onTabChange={setActiveTab}
          onSignOut={leave}
        />

        <main className="settings__content">
          {activeTab === "profile" && (
            <ProfileTab user={user} initials={initials} onSaved={(saved) => saveUser(saved, "Profile saved")} />
          )}
          {activeTab === "security" && (
            <SecurityTab user={user} onPasswordChange={() => showToast("Password updated")} onSignOut={leave} />
          )}
          {activeTab === "preferences" && (
            <PreferencesTab user={user} onSaved={(saved) => saveUser(saved, "Preferences saved")} />
          )}
          {activeTab === "account" && <AccountTab onDeleted={leave} />}
        </main>
      </div>

      {toast && <Toast key={toast.id} message={toast.message} />}
    </div>
  );
}

export default ProfilePage;
