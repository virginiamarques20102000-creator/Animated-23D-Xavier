// Junta src/ em cena/app.js. Precisa de three@0.187 e esbuild instalados (caminho em NODE_DEPS).
import { createRequire } from "node:module";
const deps = process.env.NODE_DEPS || "../node_modules";
const esbuild = createRequire(deps + "/")("esbuild");
await esbuild.build({ entryPoints: [process.env.ENTRADA || "src/filme.js"], bundle: true, format: "esm", outfile: process.env.SAIDA || "cena/app.js", nodePaths: [deps], logLevel: "warning" });
console.log("ok");
