# Repository Rules and Guidelines
Development is managed with **pixi** (`pixi.toml` at the root and in each package). It covers Rust/Cargo, npm/Vite, Python wheels and conda packages (one `recipe.yaml` per package). Each package has a development environment using the package name and suffixed with "-dev". Development procedures, including relevant pixi tasks, are documented in the README.md within each package directory.

The following rules and guidelines should be followed when working with this repository:

## Commands
- Always run development commands in the relevant pixi environment using pixi run.

## Cross-layer changes
- Respect package boundaries: the Rust/WASM API lives in `packages/js`, and the NiceGUI Vue components live in `packages/nicegui/src`. Use their existing APIs and events to bridge changes between layers rather than bypassing them.
- Edit source files rather than generated component bundles. Rebuild downstream artifacts using the documented Pixi task when needed.

## NiceGUI
- Keep NiceGUI on port 8080. If the port is blocked, you can kill the process using nice-vibes MCP tools.
- NiceGUI hot-reloads on file changes, so you usually don't need to restart the server.
- Do not open a browser automatically.
- Prefer the nice-vibes MCP tools for NiceGUI documentation, samples, and component details.
- If you want to verify the visual impact of your changes, you can use the nice-vibes MCP tools to capture screenshots using capture_url_screenshot (defaults to http://localhost:8080).

## Quasar
- Use the Quasar MCP for Quasar documentation, samples, and component details.
