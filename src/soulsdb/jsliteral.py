"""Reads JavaScript literals: objects, arrays, strings and numbers, written the way people type them in mongosh.

The questions for MongoDB are kept as mongosh code, and one of the two data sources is a JavaScript file.
Nothing is executed, only literals and names passed in `names` are understood.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

_SPACE = re.compile(r"(?:\s+|//[^\n]*|/\*.*?\*/)*", re.S)
_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")
_NAME = re.compile(r"[A-Za-z_$][\w$]*")
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "\n": ""}
_CONSTANTS = {"true": True, "false": False, "null": None}


class LiteralError(ValueError):
    """The text is not a literal this module understands."""


class _Reader:
    def __init__(self, text: str, position: int, names: Mapping[str, Any]):
        self.text, self.at, self.names = text, position, {**_CONSTANTS, **names}

    def fail(self, expected: str) -> LiteralError:
        line = self.text.count("\n", 0, self.at) + 1
        return LiteralError(f"line {line}: expected {expected}, found {self.text[self.at : self.at + 20]!r}")

    def skip(self) -> None:
        self.at = _SPACE.match(self.text, self.at).end()

    def accept(self, mark: str) -> bool:
        self.skip()
        if self.text.startswith(mark, self.at):
            self.at += len(mark)
            return True
        return False

    def value(self) -> Any:
        self.skip()
        first = self.text[self.at : self.at + 1]
        if first == "{":
            return self.object()
        if first == "[":
            return self.array()
        if first and first in "\"'`":
            return self.string()
        if number := _NUMBER.match(self.text, self.at):
            self.at = number.end()
            return float(number[0]) if "." in number[0] else int(number[0])
        return self.name()

    def object(self) -> dict[str, Any]:
        result = {}
        self.accept("{")
        while not self.accept("}"):
            self.skip()
            if self.text[self.at] in "\"'":
                key = self.string()
            elif found := _NAME.match(self.text, self.at):
                key, self.at = found[0], found.end()
            else:
                raise self.fail("a key")
            if not self.accept(":"):
                raise self.fail("':'")
            result[key] = self.value()
            if not self.accept(",") and not self.text.startswith("}", self.at):
                raise self.fail("',' or '}'")
        return result

    def array(self) -> list[Any]:
        result = []
        self.accept("[")
        while not self.accept("]"):
            result.append(self.value())
            if not self.accept(",") and not self.text.startswith("]", self.at):
                raise self.fail("',' or ']'")
        return result

    def string(self) -> str:
        quote, start = self.text[self.at], self.at
        self.at += 1
        out = []
        while self.at < len(self.text):
            char = self.text[self.at]
            self.at += 1
            if char == quote:
                return "".join(out)
            if char == "\\":
                char = self.text[self.at]
                self.at += 1
                char = _ESCAPES.get(char, char)
            out.append(char)
        self.at = start
        raise self.fail("a closed string")

    def name(self) -> Any:
        found = _NAME.match(self.text, self.at)
        if not found or found[0] not in self.names:
            raise self.fail("a value")
        self.at = found.end()
        value = self.names[found[0]]
        if self.accept("["):
            value = value[self.value()]
            if not self.accept("]"):
                raise self.fail("']'")
        return value


def parse(text: str, position: int = 0, names: Mapping[str, Any] | None = None) -> tuple[Any, int]:
    """Read one literal that starts at `position`; returns the value and the position after it."""
    reader = _Reader(text, position, names or {})
    return reader.value(), reader.at


def arguments(text: str, position: int, names: Mapping[str, Any] | None = None) -> list[Any]:
    """Arguments of a call; `position` is just after its opening bracket."""
    reader, result = _Reader(text, position, names or {}), []
    while not reader.accept(")"):
        result.append(reader.value())
        if not reader.accept(",") and not reader.text.startswith(")", reader.at):
            raise reader.fail("',' or ')'")
    return result


def constant(text: str, name: str, names: Mapping[str, Any] | None = None) -> Any:
    """Value of `const name = ...` in JavaScript code."""
    found = re.search(rf"^const {re.escape(name)}\s*=", text, re.M)
    if not found:
        raise LiteralError(f"no constant {name}")
    return parse(text, found.end(), names)[0]
