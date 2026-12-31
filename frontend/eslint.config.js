import tseslint from "@typescript-eslint/parser";

export default [
  { files: ["**/*.{ts,tsx}"], languageOptions: { parser: tseslint }, rules: {} },
  { ignores: ["dist/**"] },
];
