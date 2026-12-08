/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        avengers: {
          navy: '#0B1D3A',
          deep: '#071428',
          blue: '#1E40AF',
          medical: '#0284C7',
          sky: '#EFF6FF',
          silver: '#CBD5E1',
          accent: '#DC2626',
        },
      },
    },
  },
  plugins: [],
};
