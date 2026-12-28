from typing import TYPE_CHECKING, Any, get_args

if TYPE_CHECKING:
    from ._core import Matrix


def requires_matrix_sqrt(m: Matrix):
    """
    Raises a ValueError if the Matrix is not squared
    """

    if not m.is_sqrt():
        raise ValueError("Matrix is not squared")


def requires_literal(value: str, literal: Any, arg_name: str = "value", /):
    """
    Raises a ValueError if the value is not in the literal
    """

    if value not in (expected := get_args(literal)):
        raise ValueError(f"Unknown {arg_name} '{value}'. Expected one of {expected}")


def requires_instance(
    obj: Any,
    expect: type | tuple[type, ...] | None,
    /,
    *,
    negate: bool = False,
):
    """
    Raises a TypeError if the object is not an instance of the expected type
    (or if it is, when negate=True)
    """

    if expect is None:
        expect = type(None)

    elif isinstance(expect, tuple):
        expect = tuple(type(None) if t is None else t for t in expect)

    matches = isinstance(obj, expect)

    if matches is negate:
        prefix = "Did not expect" if negate else "Expected"
        raise TypeError(f"{prefix} {expect}, got {type(obj)}")
