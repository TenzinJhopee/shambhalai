"use client";
import { useState } from "react";
import { authApi } from "@/lib/api";
import { useAuthStore } from "@/lib/store";
import { useRouter } from "next/navigation";

export default function LoginPage() {
  const [form, setForm]   = useState({ username: "", password: "" });
  const [error, setError] = useState("");
  const setAuth           = useAuthStore((s) => s.setAuth);
  const router            = useRouter();

  const handleLogin = async () => {
    try {
      const { data } = await authApi.login(form);
      const { data: me } = await authApi.me();
      setAuth(me, data.access, data.refresh);
      router.push("/studio");
    } catch {
      setError("Invalid credentials");
    }
  };

  const inputStyle = {
    width: "100%", padding: "12px 16px", borderRadius: 10, marginBottom: 12,
    background: "rgba(255,255,255,0.05)", border: "1px solid rgba(167,139,250,0.2)",
    color: "#e2d9f3", fontSize: 14, outline: "none", fontFamily: "inherit",
  } as const;

  return (
    <div style={{ maxWidth: 400, margin: "100px auto", padding: "0 24px" }}>
      <h1 style={{ fontSize: 28, fontWeight: 700, marginBottom: 8 }}>Sign In</h1>
      <p style={{ color: "rgba(167,139,250,0.6)", marginBottom: 32 }}>Welcome back</p>
      <input
        style={inputStyle} placeholder="Username"
        value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })}
      />
      <input
        style={inputStyle} type="password" placeholder="Password"
        value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })}
      />
      {error && <p style={{ color: "#f87171", fontSize: 13, marginBottom: 12 }}>{error}</p>}
      <button
        onClick={handleLogin}
        style={{
          width: "100%", padding: 14, borderRadius: 10, border: "none",
          background: "linear-gradient(135deg, #7c3aed, #a78bfa)",
          color: "white", fontSize: 15, fontWeight: 600, cursor: "pointer",
        }}
      >Sign In</button>
    </div>
  );
}
