from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET

from app.question_variants.postprocess.repair_utils import canonicalize_qti_markup
from app.utils.mathml_normalization import MATHML_NS, normalize_mathml_namespace_prefixes


class MathMlNormalizationTests(unittest.TestCase):
    def test_normalize_prefixed_mathml_markup(self) -> None:
        xml_text = (
            '<p xmlns:m="http://www.w3.org/1998/Math/MathML">'
            "<m:math><m:mfrac><m:mn>1200</m:mn><m:mn>900</m:mn></m:mfrac></m:math>"
            "</p>"
        )

        normalized = normalize_mathml_namespace_prefixes(xml_text)

        self.assertNotIn("<m:", normalized)
        self.assertNotIn("xmlns:m=", normalized)
        self.assertIn(f'<math xmlns="{MATHML_NS}">', normalized)
        self.assertIn("<mfrac><mn>1200</mn><mn>900</mn></mfrac>", normalized)

    def test_canonicalize_qti_markup_outputs_browser_safe_mathml(self) -> None:
        qti_xml = f"""
        <qti-assessment-item xmlns="http://www.imsglobal.org/xsd/imsqtiasi_v3p0"
            xmlns:m="http://www.w3.org/1998/Math/MathML">
          <qti-item-body>
            <p>Paso 3: <m:math><m:mfrac><m:mn>1200</m:mn><m:mn>900</m:mn></m:mfrac></m:math></p>
          </qti-item-body>
        </qti-assessment-item>
        """

        canonical = canonicalize_qti_markup(qti_xml)

        self.assertNotIn("<m:", canonical)
        self.assertIn(f'<math xmlns="{MATHML_NS}">', canonical)

        root = ET.fromstring(canonical)
        math = root.find(f".//{{{MATHML_NS}}}math")
        self.assertIsNotNone(math)


if __name__ == "__main__":
    unittest.main()
