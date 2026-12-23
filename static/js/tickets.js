document.getElementById("logout").onclick = async () => {
  const r = await api("/api/auth/logout");
  location.href = r.data.redirect || "/login";
};
document.querySelectorAll("[data-action]").forEach((b) => (b.onclick = async () => {
  b.disabled = true;
  const r = await api(b.dataset.action);
  if (r.ok) return location.reload();
  b.textContent = "Failed. Refresh and try again.";
}));
document.querySelectorAll("[data-status]").forEach((s) => (s.onchange = async () => {
  s.disabled = true;
  const r = await api(`/api/tickets/${s.dataset.status}/status`, { status: s.value });
  if (r.ok) return location.reload();
  s.options[s.selectedIndex].text = "Failed. Refresh and retry.";
}));
const ticketForm = document.getElementById("ticketForm");
if (ticketForm) ticketForm.onsubmit = async (event) => {
  event.preventDefault();
  const button = ticketForm.querySelector("button");
  ticketForm.querySelectorAll("[data-error]").forEach((e) => (e.textContent = ""));
  ticketForm.querySelector(".alert").classList.add("d-none");
  button.disabled = true;
  const r = await api("/api/tickets", Object.fromEntries(new FormData(ticketForm)));
  if (r.ok) return (location.href = r.data.redirect);
  for (const [key, message] of Object.entries(r.data.errors || { form: "Could not save the ticket. Try again." })) {
    const el = ticketForm.querySelector(`[data-error="${key}"]`);
    el.textContent = message;
    el.classList.remove("d-none");
  }
  button.disabled = false;
};
