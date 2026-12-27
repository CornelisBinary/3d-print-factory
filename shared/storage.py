"""Keep the result of slow CadQuery functions on disk."""

import functools
import hashlib
import io
import os

import cadquery as cq


def _source(function, seen, names_of):
    """Text of a function and of everything from its module that it uses."""
    if function.__name__ in seen:
        return ""
    seen.add(function.__name__)
    codes, names = [function.__code__], set()
    text = ""
    while codes:
        code = codes.pop()
        names.update(code.co_names)
        text += code.co_code.hex() + repr([c for c in code.co_consts if not hasattr(c, "co_code")]) + repr(code.co_names)
        codes += [c for c in code.co_consts if hasattr(c, "co_code")]
    for name in sorted(names):
        value = names_of.get(name)
        value = getattr(value, "__wrapped__", value)
        if hasattr(value, "__code__"):
            text += _source(value, seen, names_of)
        elif isinstance(value, (int, float, str, list, tuple)):
            text += name + repr(value)
    return text + repr(function.__defaults__)


def _key(value):
    if isinstance(value, cq.Shape):
        data = io.BytesIO()
        value.exportBrep(data)
        return hashlib.sha256(data.getvalue()).hexdigest()
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(map(_key, value)) + "]"
    if isinstance(value, dict):
        return "{" + ",".join(f"{n}:{_key(v)}" for n, v in sorted(value.items())) + "}"
    if isinstance(value, cq.Vector):
        return repr(value.toTuple())
    return repr(value)


def stored_in(folder, variant=""):
    """Decorator that keeps results as BREP in folder; a change in the code, arguments or variant gives a new file."""
    def stored(function):
        @functools.wraps(function)
        def inner(*args, **options):
            source = _source(function, set(), function.__globals__)
            text = cq.__version__ + function.__name__ + str(variant) + source + _key(args) + _key(options)
            path = folder / f"{function.__name__}-{hashlib.sha256(text.encode()).hexdigest()[:20]}.brep"
            if path.exists():
                return cq.Shape.importBrep(str(path))
            shape = function(*args, **options)
            folder.mkdir(parents=True, exist_ok=True)
            partial = path.with_suffix(f".{os.getpid()}")
            shape.exportBrep(str(partial))
            os.replace(partial, path)
            # Read back: a fresh shape and a stored one would give different keys further on.
            return cq.Shape.importBrep(str(path))
        return inner
    return stored
