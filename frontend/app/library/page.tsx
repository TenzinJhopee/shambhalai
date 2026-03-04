"use client";
import { useEffect, useState } from "react";
import { musicApi } from "@/lib/api";
import type { Track } from "@/lib/hooks/useGenerate";

export default function LibraryPage() {
  const [tracks, setTracks] = useState<Track[]>([]);

  useEffect(() => {
    musicApi.myTracks().then(({ data }) => setTracks(data.results ?? data));
  }, []);

  return (
    <div style={{ maxWidth: 1000, margin: "0 auto", padding: "60px 24px" }}>
      <h1 style={{ fontSize: 36, fontWeight: 700, marginBottom: 32 }}>Your Library</h1>
      {tracks.length === 0 ? (
        <p style={{ color: "rgba(167,139,250,0.5)" }}>No tracks yet. Go to Studio to create your first one!</p>
      ) : (
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {tracks.map((track) => (
            <div key={track.id} style={{
              padding: 20, borderRadius: 12, border: "1px solid rgba(167,139,250,0.15)",
              background: "rgba(255,255,255,0.03)", display: "flex", gap: 20, alignItems: "center",
            }}>
              <div style={{ flex: 1 }}>
                <p style={{ fontWeight: 600 }}>{track.title}</p>
                <p style={{ fontSize: 12, color: "rgba(167,139,250,0.5)" }}>{track.prompt}</p>
              </div>
              <audio controls src={track.audio_url} />
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
