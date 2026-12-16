# projects/

A vendored contract goes here, as `projects/<name>.yaml`, for a registered
project whose repository cannot take a `watermill.yaml` yet. The registry points
at it with a `contract:` key in `projects.yaml`, and the project's own file
always wins once it exists (`docs/CONTRACT.md`, "Where it lives").

None is in use: every registered project carries its own `watermill.yaml`.
