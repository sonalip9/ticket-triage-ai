import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    projects: [
      { test: { name: "unit", include: ["src/**/*.test.ts"] } },
      { test: { name: "eval", include: ["evals/**/*.eval.ts"] } },
    ],
  },
});
