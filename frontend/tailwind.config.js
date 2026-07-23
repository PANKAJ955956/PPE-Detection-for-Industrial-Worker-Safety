/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: "#0E1117",
        panelBg: "#161B22",
        borderDark: "#30363D",
        safeGreen: "#00E676",
        warningOrange: "#FF9100",
        dangerRed: "#FF1744"
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
