/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
      },
      colors: {
        canvas: "#F6F5FA",
        surface: "#FFFFFF",
        primary: {
          DEFAULT: "#6D4AFF",
          hover: "#5B37F0",
          soft: "#EFEAFF",
          foreground: "#FFFFFF",
        },
        violet: {
          muted: "#8B7EC8",
          border: "#E4E0F2",
        },
        ink: {
          DEFAULT: "#181622",
          secondary: "#5C5870",
          muted: "#8A85A0",
        },
      },
      boxShadow: {
        card: "0 1px 3px rgba(24, 22, 34, 0.06), 0 1px 2px rgba(24, 22, 34, 0.04)",
        elevated: "0 8px 24px rgba(24, 22, 34, 0.08)",
      },
    },
  },
  plugins: [],
};
