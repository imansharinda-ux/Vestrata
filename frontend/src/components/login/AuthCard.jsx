import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import LineMask from "../LineMask.jsx";
import SignInForm from "./SignInForm.jsx";
import AccountForm from "./AccountForm.jsx";
import ProfileForm from "./ProfileForm.jsx";
import { useAuth } from "../../context/AuthContext.jsx";
import { updateMe } from "../../services/authApi.js";

const HEADINGS = {
  signin: {
    title: "Welcome back.",
    subtitle: "Sign in to analyze, save and compare properties.",
  },
  account: {
    title: "Create your account.",
    subtitle: "Vestrata is completely free. Create an account to start.",
  },
  profile: {
    title: "A bit about you.",
    subtitle: "We use this to set up your alerts and local numbers.",
  },
};

const EMPTY_ACCOUNT = {
  fullName: "",
  email: "",
  password: "",
};

function AuthCard() {
  const navigate = useNavigate();
  const location = useLocation();
  const auth = useAuth();
  const [mode, setMode] = useState("signin");
  const [step, setStep] = useState(1);
  const [account, setAccount] = useState(EMPTY_ACCOUNT);
  const [fromGoogle, setFromGoogle] = useState(false);
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState("");

  const isSignIn = mode === "signin";
  const view = isSignIn ? "signin" : step === 1 ? "account" : "profile";
  const heading = HEADINGS[view];
  const nextPage = (location.state && location.state.from) || "/analyze";

  const switchMode = (nextMode) => {
    setMode(nextMode);
    setStep(1);
    setError("");
  };

  const updateAccount = (field, value) => {
    setAccount({ ...account, [field]: value });
  };

  const runTask = async (task) => {
    setIsBusy(true);
    setError("");
    try {
      await task();
    } catch (taskError) {
      setError(taskError.message);
    } finally {
      setIsBusy(false);
    }
  };

  const signInWithEmail = (email, password, remember) =>
    runTask(async () => {
      await auth.signIn(email, password, remember);
      navigate(nextPage, { replace: true });
    });

  const continueWithGoogle = () =>
    runTask(async () => {
      const data = await auth.signInWithGoogle();
      if (!data.isNewUser) {
        navigate(nextPage, { replace: true });
        return;
      }
      setAccount({ ...EMPTY_ACCOUNT, fullName: data.user.fullName, email: data.user.email });
      setFromGoogle(true);
      setMode("signup");
      setStep(2);
    });

  const continueWithForm = () => {
    setFromGoogle(false);
    setError("");
    setStep(2);
  };

  const createAccount = (profile) =>
    runTask(async () => {
      if (fromGoogle) {
        auth.updateUser(await updateMe(profile));
      } else {
        await auth.signUp({ fullName: account.fullName.trim(), email: account.email.trim(), password: account.password, ...profile });
      }
      navigate(nextPage, { replace: true });
    });

  return (
    <section className="auth-card" aria-label="Sign in or create an account">
      <div className="auth-card__header">
        <h1 className="auth-card__title">
          <LineMask key={heading.title}>{heading.title}</LineMask>
        </h1>
        <p key={heading.subtitle} className="auth-card__subtitle pop-in">
          {heading.subtitle}
        </p>
      </div>

      {view !== "profile" && (
        <div className="auth-tabs pop-in" role="tablist">
          <button
            type="button"
            role="tab"
            aria-selected={isSignIn}
            className={isSignIn ? "auth-tabs__tab auth-tabs__tab--active" : "auth-tabs__tab"}
            onClick={() => switchMode("signin")}
          >
            Sign in
          </button>
          <button
            type="button"
            role="tab"
            aria-selected={!isSignIn}
            className={isSignIn ? "auth-tabs__tab" : "auth-tabs__tab auth-tabs__tab--active"}
            onClick={() => switchMode("signup")}
          >
            Create account
          </button>
        </div>
      )}

      {!isSignIn && (
        <div className="auth-steps">
          <span className="auth-steps__count">STEP {step} OF 2</span>
          <span className="auth-steps__name">{step === 1 ? "Your account" : "About you"}</span>
          <span className="auth-steps__bars">
            <span className="auth-steps__bar auth-steps__bar--done"></span>
            <span className={step === 2 ? "auth-steps__bar auth-steps__bar--done" : "auth-steps__bar"}></span>
          </span>
        </div>
      )}

      {view === "signin" && (
        <SignInForm onSignIn={signInWithEmail} onGoogle={continueWithGoogle} isBusy={isBusy} error={error} />
      )}

      {view === "account" && (
        <AccountForm
          account={account}
          onChange={updateAccount}
          onContinue={continueWithForm}
          onGoogle={continueWithGoogle}
          isBusy={isBusy}
          error={error}
        />
      )}

      {view === "profile" && (
        <ProfileForm
          defaultEmail={account.email}
          fromGoogle={fromGoogle}
          onBack={fromGoogle ? null : () => setStep(1)}
          onSubmit={createAccount}
          isBusy={isBusy}
          error={error}
        />
      )}

      {view !== "profile" && (
        <p className="auth-card__switch">
          {isSignIn ? "New to Vestrata?" : "Already have an account?"}{" "}
          <button type="button" className="text-link" onClick={() => switchMode(isSignIn ? "signup" : "signin")}>
            {isSignIn ? "Create an account" : "Sign in"}
          </button>
        </p>
      )}

      <p className="auth-card__legal">
        By continuing you agree to our{" "}
        <a className="text-link" href="#">
          Terms
        </a>{" "}
        and{" "}
        <a className="text-link" href="#">
          Privacy Policy
        </a>
        . We never share your data.
      </p>
    </section>
  );
}

export default AuthCard;
