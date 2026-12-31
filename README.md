# Frida CModule locked inline assembly reproducer

Frida 17.32.3 rejects a GNU-style x86-64 inline assembly statement beginning
with the `lock` prefix in an internal CModule. Frida 17.27.5 compiles and
runs the same statement.

The script starts and attaches to its own short-lived Python child. It compiles
one C function and calls it once on a locally allocated integer.

## Reproduce

Run from this directory on x86-64 with Python and uv installed:

```sh
uv run --no-project --with frida==17.27.5 python reproduce.py
uv run --no-project --with frida==17.32.3 python reproduce.py
```

## Observed results

Verified with Python 3.12.3 on Linux x86-64 using the Frida Python packages.

| Frida | Result |
| --- | --- |
| 17.27.5 | Exit 0 and `{'previous': 41, 'current': 42}` |
| 17.32.3 | Exit 1 and `Error: compilation failed: module.c:5: unsupported inline assembly 'lock'` |

A separate Windows x64 fixture using the Node bindings hit the same compile
error on 17.32.3 with both QJS and V8.

Frida 17.32.0 changed the internal CModule compiler to CFabric on x86-64 and
arm64. The [17.32.0 release notes](https://frida.re/news/2026/12/15/frida-17-32-0-released/)
describe the compiler change.
