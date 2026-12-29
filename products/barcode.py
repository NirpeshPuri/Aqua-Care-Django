from io import BytesIO
import barcode
from barcode.writer import ImageWriter


def generate_barcode_image(code, ean=False):
    code_type = "ean13" if ean else "code128"
    if ean and len(code) != 12:
        raise ValueError("EAN13 requires 12 digits")
    cls = barcode.get_barcode_class(code_type)
    instance = cls(code, writer=ImageWriter())
    buffer = BytesIO()
    instance.write(buffer, options={"write_text": True, "module_height": 8})
    return buffer.getvalue()