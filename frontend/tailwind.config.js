/** @type {import('tailwindcss').Config} */
module.exports = {
    content: [
        "./pages/**/*.{js,ts,jsx,tsx,mdx}",
        "./components/**/*.{js,ts,jsx,tsx,mdx}",
        "./app/**/*.{js,ts,jsx,tsx,mdx}",
    ],
    theme: {
        extend: {
            colors: {
                background: {
                    base: "hsl(240, 15%, 6%)",
                    elevated: "hsl(240, 12%, 10%)",
                    panel: "hsl(240, 10%, 14%)",
                },
                authority: {
                    primary: "hsl(220, 90%, 56%)",
                    secondary: "hsl(210, 20%, 85%)",
                    accent: "hsl(45, 100%, 65%)",
                },
                status: {
                    critical: "hsl(0, 84%, 60%)",
                    warning: "hsl(38, 92%, 50%)",
                    active: "hsl(160, 84%, 39%)",
                    info: "hsl(199, 89%, 48%)",
                    neutral: "hsl(210, 10%, 60%)",
                },
            },
            fontFamily: {
                sans: ["var(--font-inter)", "system-ui", "sans-serif"],
                mono: ["var(--font-mono)", "Courier New", "monospace"],
            },
            fontSize: {
                display: ["48px", { lineHeight: "1.2", letterSpacing: "-0.02em" }],
                h1: ["32px", { lineHeight: "1.2", fontWeight: "700" }],
                h2: ["24px", { lineHeight: "1.2", fontWeight: "600" }],
                h3: ["18px", { lineHeight: "1.2", fontWeight: "600" }],
                body: ["16px", { lineHeight: "1.5" }],
                caption: ["14px", { lineHeight: "1.5", fontWeight: "500" }],
            },
            spacing: {
                xs: "4px",
                sm: "8px",
                md: "16px",
                lg: "24px",
                xl: "32px",
                "2xl": "48px",
            },
            borderRadius: {
                card: "12px",
                panel: "16px",
            },
            backdropBlur: {
                glass: "20px",
                elevated: "24px",
            },
            boxShadow: {
                glass: "0 8px 32px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1)",
                elevated:
                    "0 12px 48px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(255, 255, 255, 0.05)",
            },
            animation: {
                "fade-in": "fadeIn 0.3s ease-out",
                "slide-in": "slideIn 0.3s ease-out",
            },
            keyframes: {
                fadeIn: {
                    "0%": { opacity: "0" },
                    "100%": { opacity: "1" },
                },
                slideIn: {
                    "0%": { transform: "translateX(-100%)" },
                    "100%": { transform: "translateX(0)" },
                },
            },
        },
    },
    plugins: [],
};
