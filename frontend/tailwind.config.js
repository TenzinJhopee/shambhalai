/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary:   { DEFAULT: "#7c3aed", light: "#a78bfa", dark: "#5b21b6" },
        gold:      { DEFAULT: "#f59e0b", light: "#fcd34d" },
        surface:   { DEFAULT: "#0a0612", card: "rgba(255,255,255,0.04)" },
      },
      fontFamily: {
        serif: ["Georgia", "serif"],
      },
    },
  },
  plugins: [],
};
