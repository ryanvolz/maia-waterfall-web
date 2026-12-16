Vue source files live in the `/packages/vue/src` directory. Vite checks if
the Vue files exist in this directory to enable conda package builds, for
which the sources are copied into this directory through source unpacking.
When the Vue files do not exist in this directory as with in-tree or
development builds, Vite will look in the vue package directory.
