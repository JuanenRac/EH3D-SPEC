# EH3D-SPEC - tools/schema_check.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
"""The part of JSON Schema that the schemas of this repository use (stdlib only).

An unknown keyword is an error, so a schema cannot rely on a check that is not made.
"""
import functools
import re

KEYWORDS = {"$schema", "$defs", "$ref", "title", "type", "const", "enum", "anyOf", "required", "properties",
            "additionalProperties", "items", "minItems", "maxItems", "minLength", "maxLength", "pattern",
            "minimum", "maximum"}
TYPES = {
    "null": lambda v: v is None,
    "boolean": lambda v: isinstance(v, bool),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "string": lambda v: isinstance(v, str),
    "array": lambda v: isinstance(v, list),
    "object": lambda v: isinstance(v, dict),
}


@functools.lru_cache(maxsize=None)
def pattern(text):
    """A pattern as JSON Schema reads it: `$` is only the end, and in Python also what comes before a last line feed."""
    return re.compile(re.sub(r"(?<!\\)\$", r"\\Z", text))


def errors(schema, value, root=None, path="$"):
    """Return the list of what does not fit, empty when the value is valid."""
    root = root or schema
    unknown = set(schema) - KEYWORDS
    if unknown:
        raise ValueError("unsupported keyword %s" % sorted(unknown))
    if "$ref" in schema:
        return errors(root["$defs"][schema["$ref"].split("/")[-1]], value, root, path)
    if "anyOf" in schema:
        if not any(not errors(option, value, root, path) for option in schema["anyOf"]):
            return ["%s: none of anyOf" % path]
    if "type" in schema:
        kinds = schema["type"] if isinstance(schema["type"], list) else [schema["type"]]
        if not any(TYPES[kind](value) for kind in kinds):
            return ["%s: not %s" % (path, kinds)]
    found = []
    if "const" in schema and value != schema["const"]:
        found.append("%s: not %r" % (path, schema["const"]))
    if "enum" in schema and value not in schema["enum"]:
        found.append("%s: %r not listed" % (path, value))
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", len(value)):
            found.append("%s: length" % path)
        if "pattern" in schema and not pattern(schema["pattern"]).search(value):
            found.append("%s: pattern" % path)
    if TYPES["number"](value):
        if value < schema.get("minimum", value) or value > schema.get("maximum", value):
            found.append("%s: range" % path)
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", len(value)):
            found.append("%s: item count" % path)
        if "items" in schema:
            for number, item in enumerate(value):
                found += errors(schema["items"], item, root, "%s[%d]" % (path, number))
    if isinstance(value, dict):
        found += ["%s: %s missing" % (path, key) for key in schema.get("required", []) if key not in value]
        known = schema.get("properties", {})
        other = schema.get("additionalProperties", True)
        for key, item in value.items():
            where = "%s.%s" % (path, key)
            if key in known:
                found += errors(known[key], item, root, where)
            elif other is False:
                found.append("%s: not allowed" % where)
            elif isinstance(other, dict):
                found += errors(other, item, root, where)
    return found
