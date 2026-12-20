
import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        utis: {
          background: "#080b14",
          surface: "#111827",
          green: "#34d399",
          violet: "#a855f7"
        }
      }
    }
  },
  plugins: []
};

export default config;
