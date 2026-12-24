async function api(url, body = {}) {
  const csrf = document.cookie.match(/csrf_access_token=([^;]+)/);
  try {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...(csrf && { "X-CSRF-TOKEN": csrf[1] }) },
      body: JSON.stringify(body)
    });
    return { ok: res.ok, data: await res.json() };
  } catch {
    return { ok: false, data: { errors: { form: "Could not reach the server. Try again." } } };
  }
}
