// ABOUTME: Deployment config for selfmail.alltuner.com, an assets-only Worker (selfmail-alltuner-com) serving ./site.
// ABOUTME: Workers Builds runs `cf deploy ./site` on the production branch and `cf previews deploy ./site` on others.
import { defineConfig } from "cf/config";

export default defineConfig({
	accountId: "7c68c577dbb1358c9476cf9eb252ea2d",
	worker: {
		name: "selfmail-alltuner-com",
		compatibilityDate: "2026-10-26",
		// Branch preview URLs live on workers.dev and need it enabled; a custom
		// domain would otherwise switch both off.
		workersDev: true,
		previewUrls: true,
		assets: {
			notFoundHandling: "404-page",
		},
		domains: ["selfmail.alltuner.com"],
	},
});
