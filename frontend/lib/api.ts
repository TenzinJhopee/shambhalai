import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000/api",
  headers: { "Content-Type": "application/json" },
});

// Attach JWT on every request
api.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("access_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auto-refresh on 401
api.interceptors.response.use(
  (r) => r,
  async (err) => {
    if (err.response?.status === 401) {
      const refresh = localStorage.getItem("refresh_token");
      if (refresh) {
        const { data } = await axios.post(
          `${process.env.NEXT_PUBLIC_API_URL}/auth/token/refresh/`,
          { refresh }
        );
        localStorage.setItem("access_token", data.access);
        err.config.headers.Authorization = `Bearer ${data.access}`;
        return api(err.config);
      }
    }
    return Promise.reject(err);
  }
);

export const authApi = {
  register: (data: { username: string; email: string; password: string; confirm_password: string }) =>
    api.post("/auth/register/", data),
  login: (data: { username: string; password: string }) =>
    api.post("/auth/login/", data),
  me: () => api.get("/auth/me/"),
};

export const musicApi = {
  generate: (data: { prompt: string; duration: number; temperature?: number }) =>
    api.post("/music/generate/", data),
  pollStatus: (jobId: string) =>
    api.get(`/music/generate/${jobId}/status/`),
  myTracks: () =>
    api.get("/music/tracks/?mine=true"),
  explore: () =>
    api.get("/music/tracks/"),
  likeTrack: (id: string) =>
    api.post(`/music/tracks/${id}/like/`),
  playTrack: (id: string) =>
    api.post(`/music/tracks/${id}/play/`),
};

export default api;
