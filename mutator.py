"""
Mutation Testing Engine — Starter Code

Implement the two functions below according to ASSIGNMENT.md.
Submit this file (renamed/kept as `mutator.py`) when done.
"""

import io
import token
import tokenize


def find_mutations(source_code: str) -> list[dict]:
    """
    Return every mutation site in `source_code`, sorted by (line, col).

    Each entry is a dict with keys:
        type     -- "AOR" | "ROR" | "BCR" | "COR"
        line     -- 1-indexed line number
        col      -- 0-indexed column offset
        original -- the original token text
        mutants  -- list of replacement tokens
    """
    mutations = []

    # Define mutation mappings
    aor_map = {"+": ["-"], "-": ["+"], "*": ["/"], "/": ["*"]}
    ror_map = {
        "<": [">="],
        ">": ["<="],
        "<=": [">"],
        ">=": ["<"],
        "==": ["!="],
        "!=": ["=="],
    }

    try:
        tokens = tokenize.generate_tokens(io.StringIO(source_code).readline)

        for tok_type, tok_string, (srow, scol), (erow, ecol), line in tokens:
            # Skip encoding/endmarker tokens
            if tok_type in (token.ENCODING, token.ENDMARKER):
                continue

            # Check for AOR (Arithmetic Operator Replacement)
            if tok_type == token.OP and tok_string in aor_map:
                mutations.append(
                    {
                        "type": "AOR",
                        "line": srow,
                        "col": scol,
                        "original": tok_string,
                        "mutants": aor_map[tok_string],
                    }
                )

            # Check for ROR (Relational Operator Replacement)
            elif tok_type == token.OP and tok_string in ror_map:
                mutations.append(
                    {
                        "type": "ROR",
                        "line": srow,
                        "col": scol,
                        "original": tok_string,
                        "mutants": ror_map[tok_string],
                    }
                )

            # Check for BCR (Boolean Constant Replacement)
            elif tok_type == token.NAME and tok_string in ("True", "False"):
                mutations.append(
                    {
                        "type": "BCR",
                        "line": srow,
                        "col": scol,
                        "original": tok_string,
                        "mutants": ["False"] if tok_string == "True" else ["True"],
                    }
                )

            # Check for COR (Constant Integer Replacement)
            elif tok_type == token.NUMBER:
                # Check if it's a valid decimal integer
                if _is_valid_decimal_int(tok_string):
                    n = int(tok_string.replace("_", ""))
                    mutations.append(
                        {
                            "type": "COR",
                            "line": srow,
                            "col": scol,
                            "original": tok_string,
                            "mutants": [str(n - 1), str(n + 1)],
                        }
                    )

    except tokenize.TokenError:
        # If tokenization fails, return empty list
        pass

    # Sort by (line, col)
    mutations.sort(key=lambda m: (m["line"], m["col"]))
    return mutations


def _is_valid_decimal_int(tok_string: str) -> bool:
    """
    Check if tok_string is a valid decimal integer literal.
    Return False for floats, hex, octal, binary, scientific, complex.
    """
    # Reject if contains '.' (float), 'e'/'E' (scientific), 'j'/'J' (complex)
    if "." in tok_string or "e" in tok_string.lower() or "j" in tok_string.lower():
        return False

    # Reject if starts with '0x', '0o', '0b' (hex, octal, binary)
    if tok_string.startswith(("0x", "0X", "0o", "0O", "0b", "0B")):
        return False

    # Try to parse as integer (allowing underscores)
    try:
        int(tok_string.replace("_", ""))
        return True
    except ValueError:
        return False


def apply_mutation(source_code: str, line: int, col: int, replacement: str) -> str:
    """
    Replace the token at (line, col) in `source_code` with `replacement` and
    return the new source. Preserve everything else exactly.
    """
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(source_code).readline))
    except tokenize.TokenError:
        return source_code

    # Find the token at (line, col)
    target_token = None
    for tok in tokens:
        tok_type, tok_string, (srow, scol), (erow, ecol), line_text = tok
        if srow == line and scol == col:
            target_token = tok
            break

    if target_token is None:
        return source_code

    tok_type, tok_string, (srow, scol), (erow, ecol), line_text = target_token

    # Split source into lines to calculate positions
    lines = source_code.split("\n")

    # Calculate absolute character position of start and end
    start_pos = sum(len(lines[i]) + 1 for i in range(srow - 1)) + scol
    end_pos = sum(len(lines[i]) + 1 for i in range(erow - 1)) + ecol

    # Replace the token
    result = source_code[:start_pos] + replacement + source_code[end_pos:]
    return result
