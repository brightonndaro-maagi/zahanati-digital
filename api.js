/* Zahanati Digital - mteja wa API (kati ya kurasa za mbele na backend).
   Badilisha anwani ya seva kwa kuweka localStorage 'zd_api' au window.ZD_API kabla ya script hii. */
const ZD = {
  base: (typeof window !== "undefined" && window.ZD_API) || localStorage.getItem("zd_api") || "http://127.0.0.1:5000",
  token(role) { return localStorage.getItem("zd_tok_" + role) || ""; },
  setToken(role, t) { localStorage.setItem("zd_tok_" + role, t); },
  clear(role) { localStorage.removeItem("zd_tok_" + role); },

  // role: "customer" | "pharmacy" | "doctor"; adminKey kwa admin
  async call(path, { method = "GET", body, role, adminKey, form } = {}) {
    const headers = {};
    if (role && this.token(role)) headers["Authorization"] = "Bearer " + this.token(role);
    if (adminKey) headers["X-Admin-Key"] = adminKey;
    let payload;
    if (form) payload = form;
    else if (body !== undefined) { headers["Content-Type"] = "application/json"; payload = JSON.stringify(body); }
    let res;
    try { res = await fetch(this.base + path, { method, headers, body: payload }); }
    catch (e) { throw new Error("Seva haipatikani. Hakikisha backend inaendesha."); }
    const isJson = (res.headers.get("content-type") || "").includes("application/json");
    const data = isJson ? await res.json() : null;
    if (!res.ok) {
      const err = new Error((data && data.error) || "Hitilafu imetokea.");
      err.status = res.status;
      throw err;
    }
    return data;
  },

  // Faili (kama agizo la daktari au leseni) kwa mtu aliyeingia
  async blob(path, { role, adminKey } = {}) {
    const headers = {};
    if (role) headers["Authorization"] = "Bearer " + this.token(role);
    if (adminKey) headers["X-Admin-Key"] = adminKey;
    const res = await fetch(this.base + path, { headers });
    if (!res.ok) throw new Error("Faili halipatikani.");
    return res.blob();
  }
};

function zdEsc(s) {
  return String(s == null ? "" : s).replace(/[&<>"']/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
