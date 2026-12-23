from base import *
import urllib.request
import urllib.error
from fastapi import Response



router = APIRouter()



@router.get("/uploads/{foldername}/{filename}", status_code=200)
async def get_upload(request: Request, foldername: str, filename: str):
    file_path = os.path.join(foldername, filename)

    file_full_path = os.path.join(os.getcwd(),"uploads",file_path)

    print(file_full_path,"file_full_path")
    if not os.path.exists(file_full_path):
        return {"error": "File not found"}
    return FileResponse(file_full_path)


# Proxies product images from the vendor's REST product API
# (165.99.213.228:8072/meba/api/v1). Two problems with calling that API
# directly from the browser:
#   1. Its CORS header only allows https://shop.mebashop.in, so a plain
#      fetch() from localhost (or any other origin) is blocked by the
#      browser even though the request itself succeeds.
#   2. It mislabels real WebP images as "Content-Type: image/jpeg" together
#      with "X-Content-Type-Options: nosniff", which makes browsers refuse
#      to decode them via a plain <img src="...">.
# Proxying through our own backend makes the image same-origin (no CORS
# issue at all) and lets us set the correct Content-Type by sniffing the
# real magic bytes instead of trusting the vendor's.
ODOO_API_HOST = "http://165.99.213.228:8072"
ODOO_API_KEY = "a408624ff734a037895f8b56bdd92ae9ce3db22b"


def _sniff_image_media_type(image_bytes: bytes) -> str:
    if image_bytes[:4] == b"RIFF" and image_bytes[8:12] == b"WEBP":
        return "image/webp"
    if image_bytes[:8] == b"\x89PNG\r\n\x1a\n":
        return "image/png"
    if image_bytes[:3] == b"\xff\xd8\xff":
        return "image/jpeg"
    if image_bytes[:6] in (b"GIF87a", b"GIF89a"):
        return "image/gif"
    return "application/octet-stream"


@router.get("/product-image/{product_id}", status_code=200)
async def product_image_proxy(product_id: int):

    url = f"{ODOO_API_HOST}/meba/api/v1/products/{product_id}/image"

    request_obj = urllib.request.Request(
        url,
        headers={"Authorization": f"Bearer {ODOO_API_KEY}"}
    )

    try:
        with urllib.request.urlopen(request_obj, timeout=10) as upstream:
            image_bytes = upstream.read()
    except (urllib.error.URLError, urllib.error.HTTPError) as e:
        raise HTTPException(status_code=404, detail=f"Image not available: {e}")

    return Response(
        content=image_bytes,
        media_type=_sniff_image_media_type(image_bytes),
        headers={"Cache-Control": "public, max-age=86400"}
    )