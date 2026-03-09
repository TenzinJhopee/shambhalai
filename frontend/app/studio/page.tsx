"use client";
import { useState } from "react";
import { useGenerate } from "@/lib/hooks/useGenerate";

const MOODS       = ["Meditative", "Devotional", "Ceremonial", "Healing", "Joyful", "Peaceful"];
const INSTRUMENTS = ["Singing Bowls", "Dungchen", "Gyaling", "Damaru", "Drilbu", "Kangling"];

export default function StudioPage() {
  const { generate, status, progress, track, error } = useGenerate();
  const [prompt, setPrompt]               = useState("");
  const [duration, setDuration]           = useState(30);
  const [selectedMoods, setMoods]         = useState<string[]>([]);
  const [selectedInstr, setInstr]         = useState<string[]>([]);

  const toggle = (arr: string[], val: string, set: (v: string[]) => void) =>
    set(arr.includes(val) ? arr.filter((x) => x !== val) : [...arr, val]);

  const handleGenerate = () => {
    const full = [prompt, ...selectedMoods, ...selectedInstr].filter(Boolean).join(", ");
    if (!full) return;
    generate(full, duration);
  };

  const isGenerating = status === "pending" || status === "processing";

  return (
    <div style={{ maxWidth: 800, margin: "0 auto", padding: "60px 24px" }}>
      <h1 style={{ fontSize: 36, fontWeight: 700, marginBottom: 8 }}>Studio</h1>
      <p style={{ color: "rgba(167,139,250,0.6)", marginBottom: 32 }}>
        Describe your Tibetan soundscape
      </p>

      <textarea
        value={prompt}
        onChange={(e) => setPrompt(e.target.value)}
        placeholder="e.g. Buddhist monks chanting at sunrise with monastery bells..."
        style={{
          width: "100%", minHeight: 100, padding: 16, marginBottom: 24,
          background: "rgba(255,255,255,0.04)", border: "1px solid rgba(167,139,250,0.2)",
          borderRadius: 12, color: "#e2d9f3", fontSize: 14, resize: "vertical",
          outline: "none", fontFamily: "inherit",
        }}
      />

      <div style={{ marginBottom: 20 }}>
        <p style={{ fontSize: 12, color: "rgba(167,139,250,0.6)", marginBottom: 8 }}>MOOD</p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          {MOODS.map((m) => (
            <button
              key={m} onClick={() => toggle(selectedMoods, m, setMoods)}
              style={{
                padding: "6px 14px", borderRadius: 20, fontSize: 12, cursor: "pointer",
                border: `1px solid ${selectedMoods.includes(m) ? "#a78bfa" : "rgba(167,139,250,0.2)"}`,
                background: selectedMoods.includes(m) ? "rgba(124,58,237,0.3)" : "transparent",
                color: selectedMoods.includes(m) ? "#c4b5fd" : "rgba(167,139,250,0.6)",
              }}
            >{m}</button>
          ))}
        </div>
      </div>

      <div style={{ marginBottom: 28 }}>
        <p style={{ fontSize: 12, color: "rgba(167,139,250,0.6)", marginBottom: 8 }}>INSTRUMENTS</p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
          {INSTRUMENTS.map((i) => (
            <button
              key={i} onClick={() => toggle(selectedInstr, i, setInstr)}
              style={{
                padding: "6px 14px", borderRadius: 20, fontSize: 12, cursor: "pointer",
                border: `1px solid ${selectedInstr.includes(i) ? "#a78bfa" : "rgba(167,139,250,0.2)"}`,
                background: selectedInstr.includes(i) ? "rgba(124,58,237,0.3)" : "transparent",
                color: selectedInstr.includes(i) ? "#c4b5fd" : "rgba(167,139,250,0.6)",
              }}
            >{i}</button>
          ))}
        </div>
      </div>

      <div style={{ marginBottom: 28 }}>
        <p style={{ fontSize: 12, color: "rgba(167,139,250,0.6)", marginBottom: 8 }}>
          DURATION: {duration}s
        </p>
        <input
          type="range" min={15} max={120} value={duration}
          onChange={(e) => setDuration(Number(e.target.value))}
          style={{ width: "100%", accentColor: "#7c3aed" }}
        />
      </div>

      <button
        onClick={handleGenerate} disabled={isGenerating}
        style={{
          width: "100%", padding: 16, borderRadius: 12, border: "none",
          background: isGenerating ? "rgba(124,58,237,0.3)" : "linear-gradient(135deg, #7c3aed, #f59e0b)",
          color: "white", fontSize: 16, fontWeight: 600, cursor: isGenerating ? "not-allowed" : "pointer",
        }}
      >
        {isGenerating ? `Generating... ${Math.round(progress)}%` : "✦ Generate"}
      </button>

      {isGenerating && (
        <div style={{ marginTop: 12, height: 3, background: "rgba(167,139,250,0.15)", borderRadius: 2 }}>
          <div style={{
            height: "100%", width: `${progress}%`, borderRadius: 2,
            background: "linear-gradient(90deg, #7c3aed, #f59e0b)", transition: "width 0.6s ease",
          }} />
        </div>
      )}

      {track && (
        <div style={{
          marginTop: 32, padding: 24, borderRadius: 16,
          background: "rgba(124,58,237,0.1)", border: "1px solid rgba(167,139,250,0.3)",
        }}>
          <p style={{ fontSize: 12, color: "#a78bfa", marginBottom: 8 }}>✓ READY</p>
          <p style={{ fontSize: 18, fontWeight: 600, marginBottom: 4 }}>{track.title}</p>
          <audio controls src={track.audio_url} style={{ width: "100%", marginTop: 12 }} />
        </div>
      )}

      {error && (
        <p style={{ marginTop: 16, color: "#f87171", fontSize: 14 }}>Error: {error}</p>
      )}
    </div>
  );
}
