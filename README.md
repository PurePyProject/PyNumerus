# PyNumerus

A pure-Python port of [NumPy](https://github.com/numpy/numpy), for places where C extensions are hard to run, such as ARMv6 Raspberry Pi boards.

```python
import numerus as np
```

> **Status: planning.** Only the package skeleton exists. No array features are implemented yet, and nothing has been released on PyPI.

- **Goal:** full compatibility with NumPy's Python API (currently targeting NumPy 2.5.5)
- **No dependencies:** only the Python standard library
- **Python:** developed on 3.15, supports 3.13 and later
- **Trade-off:** much slower than NumPy. If NumPy runs on your machine, use NumPy.

NumPy's C API is out of scope, so packages compiled against NumPy (SciPy, Numba, Matplotlib) cannot use PyNumerus arrays directly.

The roadmap and design are in [PLAN.md](PLAN.md) (Korean).

## Name conflict

An unrelated PyPI package called `numerus` installs a module with the same import name. Do not install it alongside `pynumerus`.

## Development

```
uv sync
uv run pytest
```

## License

BSD-3-Clause, the same as NumPy. See [LICENSE](LICENSE).

- Copyright (c) 2005-2025, NumPy Developers.
- Copyright (c) 2026, HY Project (PPP division).

PyNumerus is part of the [Pure Python Project](https://github.com/PurePyProject). It is not affiliated with or endorsed by the NumPy project.
