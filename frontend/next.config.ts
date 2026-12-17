import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Built to static files in out/ and served by FastAPI.
  output: "export",
  // Emit problem/index.html rather than problem.html so FastAPI's StaticFiles(html=True) serves /problem/.
  trailingSlash: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
