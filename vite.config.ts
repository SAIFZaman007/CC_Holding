/// <reference types="vitest/config" />
import { defineConfig, loadEnv, type Plugin } from "vite";
import react from "@vitejs/plugin-react";

/**
 * Fills index.html tokens: the absolute-URL tags (canonical, Open Graph, JSON-LD) from VITE_SITE_URL and the robots meta from VITE_ROBOTS.
 * If it is not set, the tags that need an absolute URL are removed rather than guessed, and the build says so.
 */
function htmlTokens(url: string, robots: string): Plugin {
  const clean = url.replace(/\/+$/, "");
  return {
    name: "html-tokens",
    transformIndexHtml(html) {
      const withRobots = html.replaceAll("%ROBOTS%", robots);
      if (!clean) {
        console.warn("\n[html-tokens] VITE_SITE_URL is not set: canonical / og:url / structured data were left out. Set it for production.\n");
        return withRobots.replace(/[ \t]*<!--site-url-->[\s\S]*?<!--\/site-url-->\n?/g, "").replaceAll("%SITE_URL%", "");
      }
      return withRobots.replace(/[ \t]*<!--\/?site-url-->\n?/g, "").replaceAll("%SITE_URL%", clean);
    },
  };
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");
  return {
    plugins: [react(), htmlTokens(env.VITE_SITE_URL ?? "", env.VITE_ROBOTS ?? "index, follow")],
    build: {
      target: "es2022",
      sourcemap: false,
      assetsInlineLimit: 0, // never inline as data: URIs, so the CSP can stay at img-src 'self'
      cssMinify: true,
    },
    test: {
      globals: true,
      environment: "jsdom",
      setupFiles: ["./src/test/setup.ts"],
      css: false,
    },
  };
});
