# maia-waterfall and maia-waterfall-web

## Development

We recommend using [pixi](https://pixi.prefix.dev) for development.
It will automatically manage virtual environments and dependencies for you.

### Environments

There are two environments related to the js package, both entirely specified by the conda recipe. The `js` environment depends on the conda package itself and contains the `maia-waterfall` node module globally installed into its prefix, while the `js-dev` environment contains the development dependencies as defined in the build and host environments of the package recipe. The latter should be used for the development tools, while the former should be used to access the built Javascript libraries.

Unlike other packages in this repository where development tasks put artifacts in the source tree for tools to watch "live" for updates, this package has no build tasks defined outside of the recipe. The Rust build process and its intermediate artifacts are heavy enough that it does not make sense to duplicate them in multiple places. As a result, the downstream packages in this repository all consume the `maia-waterfall` node module after it has been built and installed into the `js` environment. Accordingly, updates to js package code are not visible to the other packages until this package has been rebuilt and reinstalled into the `js` environment.

### Workflow tasks

To update dependencies and lockfiles:
```sh
pixi update -e js -e js-dev
pixi run cargo-update
```

To publish the `maia-waterfall` Javascript package to npm:
```sh
pixi run npm-publish
```

## License

Licensed under either of

 * Apache License, Version 2.0
   ([LICENSE-APACHE](LICENSE-APACHE) or http://www.apache.org/licenses/LICENSE-2.0)
 * MIT license
   ([LICENSE-MIT](LICENSE-MIT) or http://opensource.org/licenses/MIT)

at your option.

## Contribution

Unless you explicitly state otherwise, any contribution intentionally submitted for inclusion in the work by you, as defined in the Apache-2.0 license, shall be dual licensed as above, without any additional terms or conditions.
