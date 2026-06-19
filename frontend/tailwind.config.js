// 
// CropSense  Tailwind CSS Configuration
// Defines custom theme colors, fonts & breakpoints
// 

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,jsx}",
  ],
  theme: {
    extend: {
      //  Custom Color Palette 
      colors: {
        primary: {
          50  : "#e8f5ee",
          100 : "#c8e0d0",
          200 : "#9bc9aa",
          300 : "#6eb184",
          400 : "#4caf7d",
          500 : "#2d8a5c",
          600 : "#1a5c38",   // Main brand green
          700 : "#15482c",
          800 : "#103420",
          900 : "#0b2014",
        },
        accent: {
          amber : "#f59e0b",
          red   : "#ef4444",
          blue  : "#4a90d9",
          gray  : "#f5f5f5",
        },
        severity: {
          low    : "#22c55e",
          medium : "#f59e0b",
          high   : "#ef4444",
        }
      },

      //  Custom Font Family 
      fontFamily: {
        sans  : ["Inter", "system-ui", "sans-serif"],
        heading: ["'Space Grotesk'", "system-ui", "sans-serif"],
      },

      //  Custom Breakpoints 
      screens: {
        xs: "375px",
        sm: "640px",
        md: "768px",
        lg: "1024px",
        xl: "1280px",
      },

      //  Custom Spacing 
      spacing: {
        18 : "4.5rem",
        88 : "22rem",
      },

      //  Custom Border Radius 
      borderRadius: {
        xl2: "1.25rem",
      },

      //  Custom Animations 
      keyframes: {
        fadeUp: {
          "0%"  : { opacity: 0, transform: "translateY(10px)" },
          "100%": { opacity: 1, transform: "translateY(0)" },
        },
        pulse: {
          "0%, 100%": { opacity: 1, transform: "scale(1)" },
          "50%"     : { opacity: 0.6, transform: "scale(1.1)" },
        },
        slideIn: {
          "0%"  : { opacity: 0, transform: "translateX(-10px)" },
          "100%": { opacity: 1, transform: "translateX(0)" },
        }
      },
      animation: {
        fadeUp  : "fadeUp 0.4s ease forwards",
        pulse   : "pulse 2s ease-in-out infinite",
        slideIn : "slideIn 0.3s ease forwards",
      },

      //  Box Shadow 
      boxShadow: {
        card    : "0 4px 16px rgba(26, 92, 56, 0.08)",
        cardHover: "0 8px 24px rgba(26, 92, 56, 0.15)",
      }
    },
  },
  plugins: [],
}