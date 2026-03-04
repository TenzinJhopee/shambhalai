import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="min-h-screen flex flex-col items-center justify-center text-center px-6">
      <h1 className="text-6xl font-bold mb-4">བོད་ཀྱི་གཞས།</h1>
      <p className="text-2xl mb-2" style={{ color: "#a78bfa" }}>Tibetan AI Music</p>
      <p className="text-lg mb-10" style={{ color: "rgba(167,139,250,0.6)" }}>
        Generate sacred Tibetan soundscapes with AI
      </p>
      <div className="flex gap-4">
        <Link href="/studio">
          <button style={{
            padding: "14px 32px", borderRadius: 12, border: "none",
            background: "linear-gradient(135deg, #7c3aed, #a78bfa)",
            color: "white", fontSize: 16, cursor: "pointer",
          }}>
            Open Studio ✦
          </button>
        </Link>
        <Link href="/explore">
          <button style={{
            padding: "14px 32px", borderRadius: 12,
            border: "1px solid rgba(167,139,250,0.3)",
            background: "transparent", color: "#a78bfa", fontSize: 16, cursor: "pointer",
          }}>
            Explore Sounds
          </button>
        </Link>
      </div>
    </main>
  );
}
