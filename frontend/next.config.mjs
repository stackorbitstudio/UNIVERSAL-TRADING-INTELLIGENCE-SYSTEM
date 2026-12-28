
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,

  // Vercel deployment at the domain root.
  // No GitHub Pages basePath or static export.
  images: {
    unoptimized: true,
  },
};

export default nextConfig;
