import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: "#6366f1",
          light: "rgba(99, 102, 241, 0.08)",
          soft: "rgba(99, 102, 241, 0.12)",
        },
        secondary: "#8b5cf6",
        accent: "#06b6d4",
        surface: {
          DEFAULT: "#ffffff",
          soft: "rgba(255, 255, 255, 0.7)",
        },
        background: {
          DEFAULT: "#f8fafc",
          subtle: "#f1f5f9",
        },
        text: {
          DEFAULT: "#1e293b",
          soft: "rgba(30, 41, 59, 0.7)",
          light: "rgba(30, 41, 59, 0.5)",
        },
        border: "rgba(148, 163, 184, 0.2)",
      },
      boxShadow: {
        panel: "0 4px 24px rgba(0, 0, 0, 0.06)",
        "panel-hover": "0 8px 32px rgba(0, 0, 0, 0.08)",
        glow: {
          primary: "0 8px 24px rgba(99, 102, 241, 0.4)",
          cyan: "0 8px 24px rgba(6, 182, 212, 0.4)",
        },
      },
      borderRadius: {
        panel: "24px",
      },
      animation: {
        "fade-in": "fadeIn 0.3s ease-out forwards",
        "fade-in-up": "fadeInUp 0.5s cubic-bezier(0.4, 0, 0.2, 1) forwards",
        "slide-in-left": "slideInLeft 0.4s cubic-bezier(0.4, 0, 0.2, 1) forwards",
        float: "float 3s ease-in-out infinite",
      },
      keyframes: {
        fadeIn: {
          from: { opacity: "0" },
          to: { opacity: "1" },
        },
        fadeInUp: {
          from: {
            opacity: "0",
            transform: "translateY(20px)",
          },
          to: {
            opacity: "1",
            transform: "translateY(0)",
          },
        },
        slideInLeft: {
          from: {
            opacity: "0",
            transform: "translateX(-20px)",
          },
          to: {
            opacity: "1",
            transform: "translateX(0)",
          },
        },
        float: {
          "0%, 100%": { transform: "translateY(0)" },
          "50%": { transform: "translateY(-6px)" },
        },
      },
    },
  },
  plugins: [],
};

export default config;