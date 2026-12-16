# mariano

## Run the tests

Run `uv sync --locked` to install the development dependencies, including JPype.

For an in-process run, install a local JDK and extract the JanusGraph 1.2.0
binary distribution. Set `JAVA_HOME` to the JDK directory if Java is not already
discoverable, and set `MARIANO_JANUSGRAPH_LIB` to the distribution's `lib/`
directory. Then run:

```bash
uv run --locked python -m pytest -q
```

The same variables are passed through by the tox `dev` environment. Embedded mode
uses a fresh in-memory graph; it needs neither a running database nor Podman.
Without `MARIANO_JANUSGRAPH_LIB`, tests use a running Gremlin server on port
8182. Use a disposable server: the test fixture clears its graph.

