import { defineConfig } from "astro/config";
export default defineConfig({ site: (process.env.SITE_ORIGIN || "https://sahillab.com").replace("http:", "https:"), base: "/strata-dynamo", trailingSlash: "always", output: "static", devToolbar: { enabled: false }, build: { inlineStylesheets: "auto" } });
