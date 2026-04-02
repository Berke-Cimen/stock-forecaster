/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        'buy-green': '#10B981',
        'sell-red': '#EF4444',
        'wait-yellow': '#F59E0B',
      }
    },
  },
  plugins: [],
}
