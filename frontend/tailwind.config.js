/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        page: "var(--color-page)",
        card: "var(--color-card)",
        border: "var(--color-border)",
        text: {
          main: "var(--color-text-main)",
          muted: "var(--color-text-muted)",
        },
        brand: {
          DEFAULT: "var(--color-brand)",
          hover: "#0D655E",
        },
        tab: {
          activeBg: "var(--color-tab-active-bg)",
          activeText: "var(--color-tab-active-text)",
          inactiveBg: "var(--color-tab-inactive-bg)",
          inactiveBorder: "var(--color-tab-inactive-border)",
          inactiveText: "var(--color-tab-inactive-text)",
        },
        verdict: {
          phishingBg: "#FEE4E2",
          phishingText: "#B42318",
          suspiciousBg: "#FEF0C7",
          suspiciousText: "#93370D",
          safeBg: "#D1FADF",
          safeText: "#05603A",
        },
        meter: {
          safe: "#75C9A0",
          suspicious: "#F2B24C",
          phishing: "#E5645A",
          marker: "#101828",
        },
        advice: {
          phishingBg: "#FEF3F2",
          phishingBorder: "#FECDCA",
          phishingText: "#7A271A",
        },
      },
      fontFamily: {
        sans: ["Inter", "-apple-system", "BlinkMacSystemFont", "Segoe UI", "Roboto", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "SFMono-Regular", "Menlo", "Monaco", "Consolas", "monospace"],
      },
      borderRadius: {
        card: "12px",
        btn: "8px",
        input: "8px",
      },
      maxWidth: {
        content: "880px",
      },
      height: {
        header: "64px",
      },
    },
  },
  plugins: [],
}
