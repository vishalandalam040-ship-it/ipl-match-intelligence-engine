const API_BASE = import.meta.env.VITE_API_URL || "/api/v1";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  const data = await res.json();
  if (!res.ok) {
    const msg =
      typeof data.detail === "string"
        ? data.detail
        : Array.isArray(data.detail)
        ? data.detail.map((d) => d.msg).join("; ")
        : "Request failed";
    throw new Error(msg);
  }
  return data;
}

export const fetchMetadata = () => request("/metadata");
export const runFeature = (num, payload) =>
  request(`/features/${num}`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
