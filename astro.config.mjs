import { defineConfig } from "astro/config";
export default defineConfig({ site: process.env.SITE_ORIGIN || "https://sahiljangra12.github.io", base: "/strata-dynamo", trailingSlash: "always", output: "static", devToolbar: { enabled: false }, build: { inlineStylesheets: "auto" } });
