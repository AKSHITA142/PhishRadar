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
          hover: "#0C95A8",
        },
        tab: {
          activeBg: "var(--color-tab-active-bg)",
          activeText: "var(--color-tab-active-text)",
          inactiveBg: "var(--color-tab-inactive-bg)",
          inactiveBorder: "var(--color-tab-inactive-border)",
          inactiveText: "var(--color-tab-inactive-text)",
        },
        verdict: {
          phishingBg: "#350810",
          phishingText: "#FF334E",
          suspiciousBg: "#2C1018",
          suspiciousText: "#FF7588",
          safeBg: "#202027",
          safeText: "#C4C2CA",
        },
        meter: {
          safe: "#686A72",
          suspicious: "#B8324D",
          phishing: "#FF315B",
          marker: "#F5F6F8",
        },
        advice: {
          phishingBg: "#25090F",
          phishingBorder: "#761729",
          phishingText: "#FF526B",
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
