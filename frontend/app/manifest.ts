import type { MetadataRoute } from "next";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "ORCHESTRA AI",
    short_name: "ORCHESTRA",
    description: "Coordinate AI models and agents in one workspace.",
    start_url: "/",
    display: "standalone",
    background_color: "#071329",
    theme_color: "#071329",
    icons: [
      {
        src: "/icon.svg",
        sizes: "any",
        type: "image/svg+xml",
        purpose: "any"
      }
    ]
  };
}
