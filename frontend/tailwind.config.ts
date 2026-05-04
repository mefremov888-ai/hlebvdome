import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: { orange: "#F39517", "orange-light": "#FBAA3D", green: "#517F00", "green-light": "#6DAC00" }
      },
      fontFamily: { display: ["Playfair Display", "Georgia", "serif"], body: ["Raleway", "Helvetica Neue", "sans-serif"] }
    }
  },
  plugins: [],
};
export default config;
