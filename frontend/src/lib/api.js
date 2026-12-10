import { getActivePatientId } from "./activePatient.js";

const BASE = import.meta.env.VITE_API_BASE || "/api";

const JSON_HEADERS = { "Content-Type": "application/json" };

async function request(path, options) {
  const response = await fetch(`${BASE}${path}`, { credentials: "same-origin", ...options });
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      if (typeof body.detail === "string") message = body.detail;
      else if (Array.isArray(body.detail) && body.detail[0]?.msg) message = body.detail[0].msg;
    } catch (error) {}
    if (response.status === 401 && !path.startsWith("/auth/")) {
      window.dispatchEvent(new Event("medilens:signed-out"));
    }
    const failure = new Error(message);
    failure.status = response.status;
    throw failure;
  }
  return response.status === 204 ? null : response.json();
}

const send = (method, path, body) =>
  request(path, { method, headers: JSON_HEADERS, body: body === undefined ? undefined : JSON.stringify(body) });

export async function downloadFile(path, filename) {
  const response = await fetch(`${BASE}${path}`, { credentials: "same-origin" });
  if (!response.ok) throw new Error(`Download failed (${response.status})`);
  const blob = await response.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(link.href);
}

export const fetchHealth = () => request("/health");
export const fetchOverview = (patientId = getActivePatientId()) => request(`/overview?patient_id=${patientId}`);
export const fetchMedicines = (patientId = getActivePatientId()) => request(`/medicines?patient_id=${patientId}`);
export const fetchGraph = (patientId = getActivePatientId()) => request(`/graph?patient_id=${patientId}`);
export const matchDrugs = (text) => request(`/drugs/match?q=${encodeURIComponent(text)}`);

export const addMedicine = (payload, patientId = getActivePatientId()) =>
  request(`/medicines?patient_id=${patientId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

export const removeMedicine = (id, patientId = getActivePatientId()) =>
  request(`/medicines/${id}?patient_id=${patientId}`, { method: "DELETE" });

async function upload(path, file) {
  const form = new FormData();
  form.append("file", file);
  return request(path, { method: "POST", body: form });
}

export const fetchLabs = (patientId = getActivePatientId()) => request(`/labs?patient_id=${patientId}`);
export const fetchLabCatalog = () => request("/labs/catalog");
export const parseLabReport = (file) => upload("/labs/parse", file);
export const saveLabs = (results, takenOn, patientId = getActivePatientId()) =>
  request(`/labs?patient_id=${patientId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ results, taken_on: takenOn || null }),
  });
export const deleteLab = (test, patientId = getActivePatientId()) =>
  request(`/labs/${encodeURIComponent(test)}?patient_id=${patientId}`, { method: "DELETE" });

export const fetchOrgans = (patientId = getActivePatientId()) => request(`/organs?patient_id=${patientId}`);

export const readPrescription = (file) => upload("/prescription/read", file);
export const fetchPillStatus = () => request("/pills/status");
export const identifyPill = (file) => upload("/pills/identify", file);

export const fetchPatients = () => request("/patients");
export const createPatient = (payload) =>
  request("/patients", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
export const deletePatient = (id) => request(`/patients/${id}`, { method: "DELETE" });

export const checkMedicine = (brandId, patientId = getActivePatientId()) =>
  request(`/check?brand_id=${brandId}&patient_id=${patientId}`);

export const fetchReminders = (patientId = getActivePatientId()) => request(`/reminders?patient_id=${patientId}`);
export const markDose = (entry, patientId = getActivePatientId()) =>
  request(`/reminders/taken?patient_id=${patientId}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(entry),
  });
export const saveReminderSettings = (settings, patientId = getActivePatientId()) =>
  request(`/reminders/settings?patient_id=${patientId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(settings),
  });

export const updateMedicine = (id, payload, patientId = getActivePatientId()) =>
  request(`/medicines/${id}?patient_id=${patientId}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
export const updatePatient = (id, payload) =>
  request(`/patients/${id}`, {
    method: "PUT",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });

export const fetchMe = () => request("/auth/me");
export const signIn = (username, password) => send("POST", "/auth/login", { username, password });
export const signUp = (payload) => send("POST", "/auth/register", payload);
export const checkUsername = (name) => request(`/auth/username-available?name=${encodeURIComponent(name)}`);
export const fetchAuthConfig = () => request("/auth/config");
export const demoSignIn = () => send("POST", "/auth/demo");
export const signOutRequest = () => send("POST", "/auth/logout");
export const resetPassword = (payload) => send("POST", "/auth/reset", payload);

export const fetchAccount = () => request("/account");
export const saveAccountName = (name) => send("PUT", "/account/profile", { name });
export const saveAssistantSetting = (value) => send("PUT", "/account/settings", { assistant_personalise: value });
export const changePassword = (payload) => send("POST", "/account/password", payload);
export const endAllSessions = () => send("POST", "/account/sessions/end-all");
export const deleteAccount = (password) => send("POST", "/account/delete", { password });
export const uploadAvatar = (file) => {
  const body = new FormData();
  body.append("file", file);
  return request("/account/avatar", { method: "PUT", body });
};
export const removeAvatar = () => send("DELETE", "/account/avatar");
export const avatarUrl = (version) => `${BASE}/account/avatar?v=${version}`;
export const exportMyData = () => downloadFile("/account/export", "medilens-my-data.json");
export const exportMyReport = () => downloadFile("/account/export/pdf", "medilens-health-report.pdf");

export async function fetchSpeechAudio(messageId) {
  const response = await fetch(`${BASE}/assistant/messages/${messageId}/speech`, { credentials: "same-origin" });
  if (!response.ok) {
    let message = "Urdu speech is not available right now.";
    try {
      const body = await response.json();
      if (typeof body.detail === "string") message = body.detail;
    } catch (error) {}
    throw new Error(message);
  }
  return response.blob();
}

export const askAssistant = (payload) => send("POST", "/assistant/ask", payload);
export const fetchChatSessions = () => request("/assistant/sessions");
export const fetchChatSession = (id) => request(`/assistant/sessions/${id}`);
export const renameChatSession = (id, title) => send("PUT", `/assistant/sessions/${id}`, { title });
export const deleteChatSession = (id) => send("DELETE", `/assistant/sessions/${id}`);
export const clearChatHistory = () => send("DELETE", "/assistant/history");
export const fetchAssistantStatus = () => request("/assistant/status");

const query = (params) => {
  const parts = Object.entries(params)
    .filter(([, value]) => value !== "" && value !== null && value !== undefined)
    .map(([key, value]) => `${key}=${encodeURIComponent(value)}`);
  return parts.length ? `?${parts.join("&")}` : "";
};

export const adminDashboard = () => request("/admin/dashboard");
export const adminUsers = (params = {}) => request(`/admin/users${query(params)}`);
export const adminCreateUser = (payload) => send("POST", "/admin/users", payload);
export const adminUserDetail = (id) => request(`/admin/users/${id}`);
export const adminUserAction = (id, action, body) => send("POST", `/admin/users/${id}/${action}`, body);
export const adminDeleteUser = (id) => send("DELETE", `/admin/users/${id}`);
export const adminActivity = (params = {}) => request(`/admin/activity${query(params)}`);
export const adminActivityCsv = (params = {}) => downloadFile(`/admin/activity.csv${query(params)}`, "medilens-activity.csv");
export const adminLogins = () => request("/admin/logins");
export const adminEndSession = (handle) => send("DELETE", `/admin/sessions/${handle}`);
export const adminSecurity = () => request("/admin/security");
export const adminDrugs = (params = {}) => request(`/admin/drugs${query(params)}`);
export const adminVerify = (id, payload) => send("POST", `/admin/drugs/interactions/${id}/verify`, payload);
export const adminEditInteraction = (id, payload) => send("PUT", `/admin/drugs/interactions/${id}`, payload);
export const adminAddInteraction = (payload) => send("POST", "/admin/drugs/interactions", payload);
export const adminAddBrand = (payload) => send("POST", "/admin/drugs/brands", payload);
export const adminKnowledge = () => request("/admin/knowledge");
export const adminSaveDoc = (id, payload) => (id ? send("PUT", `/admin/knowledge/${id}`, payload) : send("POST", "/admin/knowledge", payload));
export const adminDeleteDoc = (id) => send("DELETE", `/admin/knowledge/${id}`);
export const adminRebuild = () => send("POST", "/admin/knowledge/rebuild");
export const adminSystem = () => request("/admin/system");
export const adminBackup = () => send("POST", "/admin/system/backup");
export const adminRestore = (name) => send("POST", "/admin/system/restore", { name });
