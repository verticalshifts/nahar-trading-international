import sys, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src)[:, 52:568]          # drop the blurred side fill
up = cv2.resize(im, None, fx=2, fy=2, interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
blur = cv2.GaussianBlur(up, (0,0), 1.4)
up = np.clip(up * 1.3 - blur * 0.3, 0, 255).astype(np.uint8)
cv2.imwrite(out + "/hero-collection.webp", up, [cv2.IMWRITE_WEBP_QUALITY, 86])
cv2.imwrite(out + "/hero-collection.jpg", up, [cv2.IMWRITE_JPEG_QUALITY, 86])
# Open Graph image 1200x630: photo centred on warm linen
og = np.full((630, 1200, 3), (223, 236, 243), np.uint8)
h = 630; w = int(up.shape[1] * h / up.shape[0])
ph = cv2.resize(up, (w, h), interpolation=cv2.INTER_AREA)
og[:, 1200 - w:] = ph
cv2.imwrite(out + "/og-image.jpg", og, [cv2.IMWRITE_JPEG_QUALITY, 86])
print(up.shape, w)
