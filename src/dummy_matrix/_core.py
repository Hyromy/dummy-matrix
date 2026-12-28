from contextlib import contextmanager
from copy import deepcopy
from math import prod

from ._validations import (
    requires_instance,
    requires_literal,
    requires_matrix_sqrt,
)
from .aliases import (
    MODIFIER_METHOD,
    UP_OR_LOW,
    VECTOR,
)


class Matrix:
    _data: list[list]

    def __init__(self, data):
        self._data = [list(row) for row in data]

        self._validate()

    @property
    def data(self):
        """Original data saved"""

        return self._data

    @property
    def size(self) -> tuple[int, int]:
        """
        Number of row and cols in the matrix

        Example:
        ```
        m = Matrix([
            [1, 2, 3],
            [4, 5, 6],
        ])

        print(m.size) # (2, 3)
        ```
        """

        return len(self._data), len(self._data[0])

    def append(self, type: VECTOR, values: list, /):
        """
        Appends a row or column to the Matrix
        """

        requires_literal(type, VECTOR, "type")

        self._modify("append", type, object=values)
        self._validate()

    def insert(self, type: VECTOR, index: int, values: list, /):
        """
        Inserts a row or column into the Matrix at a given index
        """

        requires_literal(type, VECTOR, "type")

        self._modify("insert", type, index=index, object=values)
        self._validate()

    def pop(self, type: VECTOR, index: int = -1, /) -> list:
        """
        Removes a row or column from the Matrix and returns it
        """

        requires_literal(type, VECTOR, "type")

        result = self._modify("pop", type, index=index)
        self._validate()

        return result

    def copy(self) -> Matrix:
        """
        Returns a copy of the Matrix
        """

        return deepcopy(self)

    @contextmanager
    def transaction(self):
        """
        Restores the matrix to its previous state if the block fails or leaves
        the data in an invalid state. Validates only on exit.

        Example:
        ```
        a = Matrix.Identity(2)
        b = Matrix.Identity(2)

        # Without transaction: the failed append leaves the matrix corrupted
        try:
            a.append("row", [2, 2])      # OK
            a.append("row", [3, 3, 3])   # inserted, then _validate() raises ValueError
        except ValueError:
            pass

        print(a.data)  # [[1, 0], [0, 1], [2, 2], [3, 3, 3]]

        # With transaction: any failure restores the previous state
        try:
            with b.transaction():
                b.append("row", [2, 2])      # OK
                b.append("row", [3, 3, 3])   # raises ValueError -> rollback
        except ValueError:
            pass

        print(b.data)  # [[1, 0], [0, 1]]
        ```
        """

        bak = deepcopy(self._data)

        try:
            yield self
            self._validate()

        except:
            self._data = bak
            raise

    def transpose(self) -> Matrix:
        """
        Returns the transpose of the Matrix
        """

        rows, cols = self.size

        return Matrix([[self[r, c] for r in range(rows)] for c in range(cols)])

    def diagonal(self, type: UP_OR_LOW = "upper") -> list:
        """
        Returns the diagonal of the Matrix (upper or lower)
        """

        requires_matrix_sqrt(self)
        requires_literal(type, UP_OR_LOW, "type")

        n, _ = self.size
        return [self[(i if type == "upper" else n - 1 - i), i] for i in range(n)]

    def trace(self, type: UP_OR_LOW = "upper") -> int | float:
        """
        Returns the trace of the Matrix (upper or lower)
        """

        return sum(self.diagonal(type))

    def cofactor(self, row: int, col: int, /) -> int | float:
        """
        Returns the cofactor of the Matrix at a given row and column
        """

        m = self.copy()
        m.pop("row", row)
        m.pop("col", col)

        return (-1) ** (row + col) * m.det()

    def det(self) -> int | float:
        """
        Returns the determinant of the Matrix
        """

        requires_matrix_sqrt(self)

        n, _ = self.size
        match n:
            case 1:
                return self[0, 0]

            case 2:
                return prod(self.diagonal("upper")) - prod(self.diagonal("lower"))

            case _:
                results = [None for _ in range(n)]
                for i, x in enumerate(self[0, :]):
                    results[i] = x * self.cofactor(0, i)

                return sum(results)

    def adj(self) -> Matrix:
        """
        Returns the adjugate of the Matrix
        """

        rows, cols = self.size

        return Matrix([[self.cofactor(r, c) for c in range(cols)] for r in range(rows)])

    def inverse(self) -> Matrix:
        """
        Returns the inverse of the Matrix
        """

        if (d := self.det()) == 0:
            raise ZeroDivisionError

        return self.transpose().adj() / d

    def is_sqrt(self) -> bool:
        """
        Returns if the Matrix is `n`x`n` size
        """

        return (x := self.size)[0] == x[1]

    def is_triangular(self, type: UP_OR_LOW) -> bool:
        """
        Returns if the Matrix is triangular (upper or lower)
        """

        requires_matrix_sqrt(self)
        requires_literal(type, UP_OR_LOW, "type")

        is_up = type == "upper"
        n, _ = self.size
        for i in range(n):
            if any(self[i, (0 if is_up else i + 1) : (i if is_up else n)]):
                return False

        return True

    def is_diagonal(self) -> bool:
        """
        Returns if the Matrix is diagonal (triangular in both upper and lower)
        """

        return self.is_triangular("upper") and self.is_triangular("lower")

    def is_scalar(self) -> bool:
        """
        Returns if the Matrix is a scalar matrix (all diagonal elements are equal)
        """

        return self.is_diagonal() and all(x == self[0, 0] for x in self.diagonal())

    def is_symmetric(self) -> bool:
        """
        Returns if the Matrix is symmetric (equal to its transpose)
        """

        return self == self.transpose() if self.is_sqrt() else False

    def _modify(self, method: MODIFIER_METHOD, vec: VECTOR, /, **kwargs):
        """
        Modifies the Matrix data structure
        """

        def handler(obj, method: MODIFIER_METHOD, /, **kwargs):
            cb = getattr(obj, method)
            not_none = lambda x: requires_instance(x, None, negate=True)

            match method:
                case "append":
                    not_none(object := kwargs["object"])

                    cb(object)

                case "insert":
                    not_none(index := kwargs["index"])
                    not_none(object := kwargs["object"])

                    cb(index, object)

                case "pop":
                    not_none(index := kwargs["index"])

                    return cb(index)

        match vec:
            case "row":
                return handler(
                    self._data,
                    method,
                    **kwargs,
                )

            case "col":
                return [
                    handler(
                        row,
                        method,
                        **{
                            **kwargs,
                            **(
                                {"object": kwargs["object"][i]}
                                if "object" in kwargs
                                else {}
                            ),
                        },
                    )
                    for i, row in enumerate(self)
                ]

    def _validate(self):
        """
        Validates the Matrix data integrity
        """

        _, cols = self.size
        for row in self:
            if len(row) != cols:
                raise ValueError(
                    "Matrix data integrity error. All rows must have the same number of columns"
                )

    @staticmethod
    def Null(rows: int, cols: int | None = None, /) -> Matrix:
        """
        Returns a null matrix of given size
        """

        if cols is None:
            cols = rows

        return Matrix([[0 for _ in range(cols)] for _ in range(rows)])

    @staticmethod
    def Identity(n: int, default: float = 1, /) -> Matrix:
        """
        Returns an identity matrix of given size and default value
        """

        if default == 0:
            raise ValueError("A scalar matrix cant be set with 0")

        m = Matrix.Null(n)
        for i in range(n):
            m[i, i] = default

        return m

    def __eq__(self, obj):
        """
        Returns if the Matrix is equal to another Matrix
        """

        if not isinstance(obj, Matrix):
            return NotImplemented

        return self._data == obj._data

    def __iter__(self):
        """
        Returns an iterator over the rows of the Matrix
        """

        return iter(self._data)

    def __getitem__(self, index: tuple[int | slice, int | slice]):
        """
        Returns the value at a given row and column, or a slice of the Matrix
        """

        r, c = index

        if isinstance(r, int):
            return self._data[r][c]

        if isinstance(r, slice) and isinstance(c, int):
            return tuple(row[c] for row in self._data[r])

        if isinstance(r, slice) and isinstance(c, slice):
            return Matrix([row[c] for row in self._data[r]])

        raise IndexError

    def __setitem__(self, index: tuple[int | slice, int | slice], value):
        """
        Sets the value at a given row and column, or a slice of the Matrix
        """

        r, c = index
        self._data[r][c] = value

        self._validate()

    def __neg__(self):
        """
        Returns the negation of the Matrix
        """

        return Matrix([[-x for x in row] for row in self])

    def __add__(self, obj):
        """
        Returns the sum of the Matrix and another Matrix
        """

        requires_instance(obj, Matrix)
        if self.size != obj.size:
            raise ValueError(
                f"Not possible to operate {self} and {obj}. Different sizes"
            )

        return Matrix(
            [[a + b for a, b in zip(row_a, row_b)] for row_a, row_b in zip(self, obj)]
        )

    def __sub__(self, obj):
        """
        Returns the difference of the Matrix and another Matrix
        """

        requires_instance(obj, Matrix)

        return self + (-obj)

    def __mul__(self, obj):
        """
        Returns the product of the Matrix and another Matrix or a scalar
        """

        requires_instance(obj, (int, float, Matrix))

        if isinstance(obj, (int, float)):
            return Matrix([[x * obj for x in row] for row in self])

        if isinstance(obj, Matrix):
            r1, c1 = self.size
            r2, c2 = obj.size
            if c1 != r2:
                raise ValueError(f"Not possible to multiply {self} * {obj}")

            return Matrix(
                [
                    [
                        sum(x * y for x, y in zip(self[r, :], obj[:, c]))
                        for c in range(c2)
                    ]
                    for r in range(r1)
                ]
            )

    def __rmul__(self, obj):
        """
        Returns the product of the Matrix and another Matrix or a scalar
        """

        return self.__mul__(obj)

    def __truediv__(self, obj):
        """
        Returns the division of the Matrix by a scalar
        """

        if isinstance(obj, (int | float)):
            if obj == 0:
                raise ZeroDivisionError

            return Matrix([[x / obj for x in row] for row in self])

        return NotImplemented

    def __pow__(self, power: int) -> Matrix:
        """
        Returns the Matrix raised to the power of an integer
        """

        requires_instance(power, int)
        requires_matrix_sqrt(self)

        if power == 0:
            return Matrix.Identity(self.size[0])

        if power < 0:
            base = self.inverse()
            m = base
            exp = -power
        else:
            base = self
            m = self.copy()
            exp = power

        for _ in range(exp - 1):
            m = m * base

        return m

    def __str__(self):
        """
        Returns a string representation of the Matrix
        """

        return f"Matrix<{(x := self.size)[0]}, {x[1]}>"
