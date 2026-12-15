"""End-to-end Flask API verification for all 6 language sample documents."""

import io
import sys

from app import app


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    client = app.test_client()
    for code in ["en", "fr", "es", "de", "hi", "ta"]:
        r_img = client.get(f"/api/sample-image?lang={code}")
        assert r_img.status_code == 200, f"sample-image failed for {code}"

        r_ocr = client.post(
            "/api/ocr",
            data={
                "lang": code,
                "file": (io.BytesIO(r_img.data), f"sample_{code}.png"),
            },
            content_type="multipart/form-data",
        )
        assert r_ocr.status_code == 200, f"ocr failed for {code}: {r_ocr.data}"

        data = r_ocr.get_json()
        wc = data["wordCount"]
        assert wc >= 40, f"Too few words for {code}: {wc}"
        preview = [(w["word"], w["unicode"]) for w in data["words"][:4]]
        print(f"[{code.upper()}] HTTP 200 | {data['brailleStandard']} | {wc} words | {preview}")

    print("ALL 6 FLASK API SAMPLE ENDPOINTS PASSED!")


if __name__ == "__main__":
    main()
