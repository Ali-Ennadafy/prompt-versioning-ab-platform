
import json
import re


ALLOWED_CATEGORIES = {
    "complaint",
    "refund request",
    "technical support",
    "general inquiry"
}

ALLOWED_CONFIDENCE = {
    "high",
    "medium",
    "low"
}

def validate_json_syntax(response: str) -> bool:
    """
    Check whether a response contains valid JSON.

    Markdown code fences are removed before parsing.
    """
    output = response.strip()

    output = re.sub(
        r"^```(?:json)?\s*",
        "",
        output,
        flags=re.IGNORECASE
    )
    output = re.sub(r"\s*```$", "", output)
    output = output.strip()

    try:
        json.loads(output)
        return True
    except json.JSONDecodeError:
        return False


def validate_response_format(prompt_text: str, response: str):
    """
    Validate an LLM response according to the output format
    requested by its prompt.

    Returns:
        True  -> Format is valid.
        False -> Format is invalid.
        None  -> No specific output format is required.
    """

    prompt = prompt_text.lower()
    output = response.strip()

    if not output:
        return False

    # 1. Email Classification V3 and V4: strict JSON
    if "return only a valid json object" in prompt:
        
        # Remove Markdown code fences if present
        output = re.sub(r"^```(?:json)?\s*", "", output, flags=re.IGNORECASE)
        output = re.sub(r"\s*```$", "", output)
        output = output.strip()

        try:
            data = json.loads(output)
        except json.JSONDecodeError:
            return False

        expected_keys = {
            "category",
            "reason",
            "confidence",
            "needs_review"
        }

        if not isinstance(data, dict):
            return False

        if set(data.keys()) != expected_keys:
            return False

        if not isinstance(data["category"], str):
            return False

        if data["category"].strip().lower() not in ALLOWED_CATEGORIES:
            return False

        if not isinstance(data["reason"], str) or not data["reason"].strip():
            return False

        if not isinstance(data["confidence"], str):
            return False

        if data["confidence"].strip().lower() not in ALLOWED_CONFIDENCE:
            return False

        if not isinstance(data["needs_review"], bool):
            return False

        return True

    # 2. Email Classification V2: labeled text
    if "return your result using this exact structure" in prompt:

        required_labels = ["category:", "reason:", "confidence:"]

        if not all(label in output.lower() for label in required_labels):
            return False

        category_match = re.search(
            r"(?im)^category:\s*(.+?)\s*$",
            output
        )

        reason_match = re.search(
            r"(?im)^reason:\s*(.+?)\s*$",
            output
        )

        confidence_match = re.search(
            r"(?im)^confidence:\s*(.+?)\s*$",
            output
        )

        if not category_match or not reason_match or not confidence_match:
            return False

        category = category_match.group(1).strip().lower()
        reason = reason_match.group(1).strip()
        confidence = confidence_match.group(1).strip().lower()

        return (
            category in ALLOWED_CATEGORIES
            and bool(reason)
            and confidence in ALLOWED_CONFIDENCE
        )

    # 3. Email Classification V1: one allowed category
    if (
        "email classification assistant" in prompt
        and "choose only one category" in prompt
    ):
        return output.lower() in ALLOWED_CATEGORIES

    # 4. Customer Support V2 and V3
    if "greeting:" in prompt and "understanding:" in prompt:

        required_sections = [
            "greeting",
            "understanding",
            "solution",
            "closing"
        ]

        output_lower = output.lower()

        return all(
            re.search(
                rf"(?im)^\s*(?:\d+[\.\)]\s*)?{section}\s*:",
                output_lower
            )
            for section in required_sections
        )

    # 5. Product FAQ V2
    if "direct answer:" in prompt and "product details:" in prompt:

        required_sections = [
            "direct answer",
            "product details",
            "information limitation"
        ]

        output_lower = output.lower()

        return all(
            re.search(
                rf"(?im)^\s*(?:\d+[\.\)]\s*)?{section}\s*:",
                output_lower
            )
            for section in required_sections
        )

    # 6. Product FAQ V3
    if (
        "direct answer:" in prompt
        and "supporting details:" in prompt
    ):

        required_sections = [
            "direct answer",
            "supporting details",
            "limitations or clarification"
        ]

        output_lower = output.lower()

        return all(
            re.search(
                rf"(?im)^\s*(?:\d+[\.\)]\s*)?{section}\s*:",
                output_lower
            )
            for section in required_sections
        )

    # No explicit output format
    return None
