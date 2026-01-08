/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                background: '#0d0d12',
                surface: '#1a1a24',
                accent: '#6c5ce7',
                success: '#00b894',
                textPrimary: '#ffffff',
                textSecondary: '#a0a0a0',
            },
            fontFamily: {
                sans: ['"Outfit"', 'sans-serif'],
            }
        },
    },
    plugins: [],
}
