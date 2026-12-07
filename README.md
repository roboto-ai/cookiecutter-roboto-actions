cookiecutter-roboto-actions
===========================

Project templates for initializing Roboto Actions.

The templates' `action.json` states every `launch_requirements` field. It needs the Roboto SDK release that includes roboto-hosted-app PR #4153; the server SDK 0.68 talks to refuses it. SDK 0.68's `roboto actions init` uses the `v0.68.0` tag of this repository, not this branch.

### Development
* `make install` to build the project locally
* `make fmt && make lint` before pushing a commit

### Testing
Run: `.venv/bin/cookiecutter --output-dir <some-temp-dir> .`

This will walk you through the workflow of creating a new action, same as `roboto actions init`.
