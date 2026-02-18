import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        serif: ["Georgia", "Cambria", "Times New Roman", "Times", "serif"],
        greek: ["GFS Didot", "Georgia", "serif"],
      },
      colors: {
        parchment: "#f5f0e6",
        ink: "#2c1810",
        accent: "#8b4513",
      },
    },
  },
  plugins: [],
};
export default config;
