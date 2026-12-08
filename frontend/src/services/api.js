const API_BASE = '';

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  health: () => request('/health'),
  getHospital: () => request('/api/hospital'),
  getDepartments: () => request('/api/departments'),
  getDoctors: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') qs.set(k, String(v));
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : '';
    return request(`/api/doctors${suffix}`);
  },
  getServices: () => request('/api/services'),
  getEmergency: () => request('/api/emergency'),
  getMlInsights: () => request('/api/ml-insights'),
  sendChat: (payload) =>
    request('/api/chat', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  submitAppointmentRequest: (payload) =>
    request('/api/appointments/request', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  doctorLogin: (payload) =>
    request('/api/doctor-portal/login', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  doctorMe: (token) =>
    request('/api/doctor-portal/me', {
      headers: { Authorization: `Bearer ${token}` },
    }),
  doctorUpdate: (token, payload) =>
    request('/api/doctor-portal/me', {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(payload),
    }),
};
