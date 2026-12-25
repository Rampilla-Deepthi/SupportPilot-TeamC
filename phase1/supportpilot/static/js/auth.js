const $ = (s) => document.querySelector(s);
const form = $("#authForm");
const text = {
  login: ["Welcome Back", "Log in to your TelcoAssist account.", "Login →", "New to TelcoAssist?", "Sign Up"],
  signup: ["Create Account", "Join TelcoAssist and get started.", "Create Account →", "Already have an account?", "Login"]
};
let mode = $(".glass").dataset.mode;

function clearErrors() {
  document.querySelectorAll("[data-error]").forEach((e) => (e.textContent = ""));
  $('[data-error="form"]').classList.add("d-none");
}
function setMode(next) {
  mode = next;
  ["#heading", "#sub", "#submit", "#ask", "#switchBtn"].forEach((s, i) => ($(s).textContent = text[mode][i]));
  document.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("active", b.dataset.tab === mode));
  document.querySelectorAll(".signup-only").forEach((f) => (f.hidden = mode === "login"));
  form.password.autocomplete = mode === "login" ? "current-password" : "new-password";
  history.replaceState(null, "", "/" + mode);
  clearErrors();
}
document.querySelectorAll("[data-tab]").forEach((b) => (b.onclick = () => setMode(b.dataset.tab)));
$("#switchBtn").onclick = () => setMode(mode === "login" ? "signup" : "login");
document.querySelectorAll(".toggle").forEach((b) => (b.onclick = () => {
  const input = document.getElementById(b.dataset.for);
  input.type = input.type === "password" ? "text" : "password";
  b.textContent = input.type === "password" ? "Show" : "Hide";
}));
form.onsubmit = async (event) => {
  event.preventDefault();
  clearErrors();
  $("#submit").disabled = true;
  const r = await api("/api/auth/" + (mode === "login" ? "login" : "register"), Object.fromEntries(new FormData(form)));
  if (r.ok) return (location.href = r.data.redirect);
  for (const [key, message] of Object.entries(r.data.errors || { form: "Something went wrong. Try again." })) {
    const el = $(`[data-error="${key}"]`);
    el.textContent = message;
    el.classList.remove("d-none");
  }
  $("#submit").disabled = false;
};
setMode(mode);
