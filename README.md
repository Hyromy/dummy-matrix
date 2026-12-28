# dummy-matrix

A pure-Python package for algebraic matrix operations.
Requires Python >= 3.14.

## Installation

From PyPI, with `pip`:

```bash
pip install dummy-matrix
```

Or with `uv`:

```bash
uv add dummy-matrix
```

## Quick start

```python
from dummy_matrix import Matrix

a = Matrix([
    [1, 2],
    [3, 4],
])

print(a.size)                 # (2, 2)
print(a.det())                # -2
print(a.transpose().data)     # [[1, 3], [2, 4]]
print((a * a).data)           # [[7, 10], [15, 22]]
print((a ** 2).data)          # [[7, 10], [15, 22]]
print(a.inverse().data)       # [[-2.0, 1.0], [1.5, -0.5]]
```

## API

### Creation

| Constructor | Description |
| --- | --- |
| `Matrix(data)` | Builds a matrix from a list of rows. Validates that every row has the same number of columns. |
| `Matrix.Null(rows, cols=None)` | Creates a zero matrix of shape `rows x cols` (square when `cols` is omitted). |
| `Matrix.Identity(n, default=1)` | Creates an `n x n` identity/scalar matrix. `default` cannot be `0`. |

### Properties

- `data`: the underlying nested list of rows.
- `size`: tuple `(rows, cols)`.

### Methods

- **Structure (mutating)**: `append("row" | "col", values)`, `insert("row" | "col", index, values)`, `pop("row" | "col", index=-1)`.
- **Algebra**: `transpose()`, `det()`, `adj()`, `cofactor(row, col)`, `inverse()`, `diagonal("upper" | "lower")`, `trace("upper" | "lower")`.
- **Predicates**: `is_sqrt()`, `is_triangular("upper" | "lower")`, `is_diagonal()`, `is_scalar()`, `is_symmetric()`.
- **Utilities**: `copy()`, `transaction()` — context manager that rolls back the matrix if the block raises or leaves the data invalid.

### Operators

- `+`, `-`, `*` (matrix-matrix and matrix-scalar), `/` (scalar divisor only), `**` (integer powers, including negative powers via the inverse).
- `==` between matrices, unary `-`, indexing `m[r, c]`, slicing `m[r, :]` and `m[:, c]`, and rectangular slices `m[a:b, c:d]`.
- Assignment `m[r, c] = value`.
- Iteration over rows (`for row in m:`).
- `str(m)` returns `Matrix<rows, cols>`.

## Design notes

- Strict dimension validation with clear `ValueError` / `TypeError` messages.
- Determinant and inverse require square matrices.
- `inverse()` raises `ZeroDivisionError` when the determinant is `0`.
- `Matrix.__setitem__` only supports scalar indices (`m[r, c] = value`), not slice assignment.

## Development

Clone the repository and install the project environment with `uv`:

```bash
git clone https://github.com/Hyromy/dummy-matrix
cd dummy-matrix
uv sync
```

Or install it from the local checkout:

```bash
pip install .
```
