/**
 * Auth logic for the login/signup page.
 * Uses Supabase JS client v2.
 */

// Initialize Supabase client
const supabase = window.supabase.createClient(CONFIG.SUPABASE_URL, CONFIG.SUPABASE_ANON_KEY);

// ── DOM refs ──────────────────────────────────────────────────
const loginForm = document.getElementById("login-form");
const signupForm = document.getElementById("signup-form");
const loginTab = document.getElementById("tab-login");
const signupTab = document.getElementById("tab-signup");
const errorMsg = document.getElementById("error-msg");
const successMsg = document.getElementById("success-msg");
const submitBtn = document.getElementById("submit-btn");

// ── Tab switching ─────────────────────────────────────────────
let currentMode = "login";

loginTab.addEventListener("click", () => switchTab("login"));
signupTab.addEventListener("click", () => switchTab("signup"));

function switchTab(mode) {
  currentMode = mode;
  clearMessages();

  if (mode === "login") {
    loginForm.classList.remove("hidden");
    signupForm.classList.add("hidden");
    loginTab.classList.add("tab-active");
    signupTab.classList.remove("tab-active");
    submitBtn.textContent = "Sign In";
  } else {
    loginForm.classList.add("hidden");
    signupForm.classList.remove("hidden");
    signupTab.classList.add("tab-active");
    loginTab.classList.remove("tab-active");
    submitBtn.textContent = "Create Account";
  }
}

// ── Form submission ───────────────────────────────────────────
document.getElementById("auth-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  clearMessages();
  setLoading(true);

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  if (currentMode === "login") {
    await handleLogin(email, password);
  } else {
    const confirmPassword = document.getElementById("confirm-password").value;
    await handleSignup(email, password, confirmPassword);
  }

  setLoading(false);
});

async function handleLogin(email, password) {
  const { data, error } = await supabase.auth.signInWithPassword({ email, password });

  if (error) {
    showError(error.message);
    return;
  }

  // Store session
  localStorage.setItem("access_token", data.session.access_token);
  localStorage.setItem("refresh_token", data.session.refresh_token);

  showSuccess("Logged in! Redirecting...");
  setTimeout(() => {
    window.location.href = CONFIG.AFTER_LOGIN_REDIRECT;
  }, 800);
}

async function handleSignup(email, password, confirmPassword) {
  if (password !== confirmPassword) {
    showError("Passwords do not match.");
    return;
  }
  if (password.length < 8) {
    showError("Password must be at least 8 characters.");
    return;
  }

  const { data, error } = await supabase.auth.signUp({ email, password });

  if (error) {
    showError(error.message);
    return;
  }

  showSuccess("Account created! Check your email to confirm your address, then log in.");
  switchTab("login");
}

// ── OAuth (placeholder — implement in Phase 2) ────────────────
document.getElementById("btn-google")?.addEventListener("click", async () => {
  showError("Google sign-in coming soon.");
});

document.getElementById("btn-github")?.addEventListener("click", async () => {
  showError("GitHub sign-in coming soon.");
});

// ── Check if already logged in ────────────────────────────────
(async function checkSession() {
  const { data } = await supabase.auth.getSession();
  if (data.session) {
    window.location.href = CONFIG.AFTER_LOGIN_REDIRECT;
  }
})();

// ── Helpers ───────────────────────────────────────────────────
function showError(msg) {
  errorMsg.textContent = msg;
  errorMsg.classList.remove("hidden");
  successMsg.classList.add("hidden");
}

function showSuccess(msg) {
  successMsg.textContent = msg;
  successMsg.classList.remove("hidden");
  errorMsg.classList.add("hidden");
}

function clearMessages() {
  errorMsg.classList.add("hidden");
  successMsg.classList.add("hidden");
}

function setLoading(loading) {
  submitBtn.disabled = loading;
  submitBtn.textContent = loading
    ? "Please wait..."
    : currentMode === "login"
    ? "Sign In"
    : "Create Account";
}
