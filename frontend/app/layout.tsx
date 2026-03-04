import type { Metadata } from "next";
import { Toaster } from "react-hot-toast";
import "./globals.css";

export const metadata: Metadata = {
  title: "Tibetan AI Music — བོད་ཀྱི་གཞས།",
  description: "AI-powered Tibetan music generation platform",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        {children}
        <Toaster
          position="bottom-right"
          toastOptions={{
            style: {
              background: "#1a0f2e",
              color: "#e2d9f3",
              border: "1px solid rgba(167,139,250,0.3)",
            },
          }}
        />
      </body>
    </html>
  );
}
