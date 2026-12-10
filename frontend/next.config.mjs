
/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,

  output: "export",

  basePath:
    process.env.NODE_ENV === "production"
      ? "/UNIVERSAL-TRADING-INTELLIGENCE-SYSTEM"
      : "",

  images: {
    unoptimized: true,
  },
};

export default nextConfig; 
