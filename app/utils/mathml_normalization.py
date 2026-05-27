"""Helpers to normalize MathML markup for HTML-based renderers.

Some generated QTI artifacts serialize MathML using namespace prefixes such as
``m:`` or ``mml:``. XML parsers accept those prefixes, but browser HTML parsers
do not consistently render prefixed MathML when it is later injected with
``innerHTML``. This module rewrites prefixed MathML to the browser-friendly
shape used by the finalized source bank:

    <m:math><m:mfrac>...</m:mfrac></m:math>

becomes

    <math xmlns="http://www.w3.org/1998/Math/MathML"><mfrac>...</mfrac></math>
"""

from __future__ import annotations

import re

MATHML_NS = "http://www.w3.org/1998/Math/MathML"

_MATHML_PREFIX_DECL_RE = re.compile(
    r"""\sxmlns:(?:m|mml)=(['"])"""
    + re.escape(MATHML_NS)
    + r"""\1""",
)
_MATHML_PREFIX_TAG_RE = re.compile(r"<(/?)(?:m|mml):([A-Za-z][\w.-]*)([^>]*)>")
_MATH_OPEN_TAG_RE = re.compile(r"<math(?![^>]*\bxmlns=)([^>]*)>")


def normalize_mathml_namespace_prefixes(xml_text: str) -> str:
    """Convert prefixed MathML tags into inline default-namespace MathML.

    The returned string remains valid XML/QTI but becomes safe to inject into an
    HTML document where native MathML rendering is expected.
    """
    if not xml_text or ("<m:" not in xml_text and "<mml:" not in xml_text):
        return xml_text

    normalized = _MATHML_PREFIX_DECL_RE.sub("", xml_text)
    normalized = _MATHML_PREFIX_TAG_RE.sub(r"<\1\2\3>", normalized)
    normalized = _MATH_OPEN_TAG_RE.sub(
        rf'<math xmlns="{MATHML_NS}"\1>',
        normalized,
    )
    return normalized
