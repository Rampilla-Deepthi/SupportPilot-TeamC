document.getElementById("logout").onclick = async () => {
  const r = await api("/api/auth/logout");
  location.href = r.data.redirect || "/login";
};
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
