import { defineConfig } from "astro/config";
import siteIndex from "./src/family/site-index.mjs";
export default defineConfig({ integrations: [siteIndex()], site: (process.env.SITE_ORIGIN || "https://sahillab.com").replace("http:", "https:"), base: "/strata-dynamo", trailingSlash: "always", output: "static", devToolbar: { enabled: false }, build: { inlineStylesheets: "auto" } });
