"""
This utility function transforms the pydantic schema into a more comprehensible schema.
"""


def transform_schema(pydantic_schema):
    """
    Transform the pydantic schema into a more comprehensible JSON schema.

    Args:
        pydantic_schema (dict): The pydantic schema.

    Returns:
        dict: The transformed JSON schema.
    """

    def resolve_ref(value):
        ref_key = value["$ref"].split("/")[-1]
        return pydantic_schema.get("$defs", {}).get(ref_key)

    def describe(value):
        if not isinstance(value, dict):
            return {"type": "unknown", "description": ""}

        # Optional[X] is emitted as anyOf [X, null]: describe it as X. A
        # union of several real variants keeps every variant, since dropping
        # the field would hide it from the prompt built from this schema.
        if "anyOf" in value:
            variants = [v for v in value["anyOf"] if v.get("type") != "null"]
            if len(variants) == 1:
                merged = {
                    **variants[0],
                    **{k: v for k, v in value.items() if k != "anyOf"},
                }
                return describe(merged)
            result = {"anyOf": [describe(variant) for variant in variants]}
            if value.get("description"):
                result["description"] = value["description"]
            return result

        if "allOf" in value and len(value["allOf"]) == 1:
            merged = {
                **value["allOf"][0],
                **{k: v for k, v in value.items() if k != "allOf"},
            }
            return describe(merged)

        if "$ref" in value:
            definition = resolve_ref(value)
            if definition is None:
                return {"type": "object", "description": "Missing reference"}
            if "properties" in definition:
                return process_properties(definition["properties"])
            # A reference to an enum or another scalar definition has no
            # properties to expand; describe the definition itself instead
            # of returning an empty dict.
            merged = {**definition, **{k: v for k, v in value.items() if k != "$ref"}}
            return describe(merged)

        value_type = value.get("type")

        if isinstance(value_type, list):
            variants = [t for t in value_type if t != "null"]
            if len(variants) == 1:
                return describe({**value, "type": variants[0]})
            return {"type": variants, "description": value.get("description", "")}

        if value_type == "array":
            items = value.get("items")
            if not isinstance(items, dict):
                return ["unknown"]  # fallback for malformed array
            if (
                items.get("type") not in (None, "array", "object")
                and "$ref" not in items
            ):
                return [items["type"]]
            return [describe(items)]

        if value_type == "object":
            if "properties" in value:
                return process_properties(value["properties"])
            result = {"type": "object", "description": value.get("description", "")}
            additional = value.get("additionalProperties")
            if isinstance(additional, dict):
                result["additionalProperties"] = describe(additional)
            return result

        if value_type is not None:
            result = {"type": value_type, "description": value.get("description", "")}
            if "enum" in value:
                result["enum"] = value["enum"]
            return result

        if "enum" in value:
            return {
                "type": "string",
                "description": value.get("description", ""),
                "enum": value["enum"],
            }

        return {"type": "unknown", "description": value.get("description", "")}

    def process_properties(properties):
        return {key: describe(value) for key, value in properties.items()}

    if "properties" not in pydantic_schema:
        raise ValueError("Invalid pydantic schema: missing 'properties' key")
    return process_properties(pydantic_schema["properties"])
