# Clean the bottom of both window panes on a night image (behind the cat and the small plant):
# each pixel there becomes night sky or stays the moonlit object by how blue it is in the day image,
# with a soft blend on the anti-aliased edge pixels. Only that strip of glass is touched.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
day_p, night_p, out_p = sys.argv[1:4]
day = np.asarray(Image.open(day_p).convert('RGB')).astype(np.float32)/255
nt = np.asarray(Image.open(night_p).convert('RGB')).astype(np.float32)/255
H, W = day.shape[:2]; S = W/1344.0
def P(pts): return [(x*S, y*S) for x, y in pts]
top = lambda x: 137 + (x-870)*0.469
botL = lambda x: 413 + (x-850)*0.45          # left pane: top of its bottom bar (hidden by the cat)
botR = lambda x: 473 + (x-967)*0.45          # right pane: top of its dark bottom bar
zone = Image.new('L', (W, H), 0); z = ImageDraw.Draw(zone)
z.polygon(P([(825.5, max(top(825.5), 370)), (927.6, 370), (927.6, botL(927.6)), (825.5, botL(825.5))]), 255)
z.polygon(P([(946.8, 425), (1056.6, 425), (1056.6, botR(1056.6)), (946.8, botR(946.8))]), 255)
zone = np.asarray(zone) > 0
# moonlit grade + window halo, as used for the night image
lum = (day @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
graded = np.power(0.7*day + 0.3*lum, 1.7) * np.array([0.72, 0.80, 1.0], np.float32) * 0.9
halo = Image.new('L', (W, H), 0); ImageDraw.Draw(halo).polygon(P([(800, 90), (1080, 215), (1080, 440), (800, 440)]), 255)
halo = np.asarray(halo.filter(ImageFilter.GaussianBlur(40*S))).astype(np.float32)[..., None]/255
graded = 1-(1-graded)*(1-halo*0.10*np.array([0.6, 0.7, 1.0], np.float32))
# night sky colour at each row (same gradient as the rest of the sky)
yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
grad = np.array([0.08, 0.10, 0.19], np.float32)*(1-yy) + np.array([0.17, 0.20, 0.31], np.float32)*yy
painted = (nt[..., 2]-nt[..., 0] > 0.06) & (nt.max(-1) < 0.45)
Ydes = (np.arange(H)/S)[:, None]
star = (nt.max(-1) > 0.6) & (Ydes < 412) & (day[..., 2]-day[..., 0] > 0.02)   # keep stars, clean gradient elsewhere
sky_col = np.where(star[..., None], nt, np.broadcast_to(grad, nt.shape))
# sky in the day image is blue (B-R ~ +0.10); cat, cushion, sill, frame and leaves are not (B-R <= -0.06)
br = day[..., 2] - day[..., 0]
alpha = np.clip((br + 0.06) / 0.08, 0, 1)
# edge pixels between sky and a much less blue object (leaves): unmix them against the local object colour
from scipy import ndimage as ndi
k = max(3, round(2.5*S)) | 1
fg_br = ndi.minimum_filter(br, k); sky_br = ndi.maximum_filter(br, k)
mixed = (sky_br > 0.05) & (sky_br - fg_br > 0.15)
alpha = np.where(mixed, np.clip((br - fg_br) / np.maximum(sky_br - fg_br, 1e-3), 0, 1), alpha)
alpha = np.where(alpha > 0.85, 1.0, np.where(alpha < 0.1, 0.0, alpha))[..., None]
sky_day = np.array([207, 229, 236], np.float32)/255
fg_day = np.clip((day - alpha*sky_day) / np.maximum(1-alpha, 0.05), 0, 1)
lum_f = (fg_day @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
graded_f = np.power(0.7*fg_day + 0.3*lum_f, 1.7) * np.array([0.72, 0.80, 1.0], np.float32) * 0.9
graded_f = 1-(1-graded_f)*(1-halo*0.10*np.array([0.6, 0.7, 1.0], np.float32))
fixed = sky_col*alpha + graded_f*(1-alpha)
edge = (mixed[..., None] & (alpha > 0) & (alpha < 1))
fixed = np.where(edge, ndi.median_filter(fixed, size=(3, 3, 1)), fixed)   # drop single-pixel specks on leaf edges
z = np.asarray(Image.fromarray((zone*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.5*S))).astype(np.float32)[..., None]/255
out = nt*(1-z) + fixed*z
print('pixels in zone:', int(zone.sum()), ' changed noticeably:', int(((np.abs(out-nt).max(-1) > 0.04) & zone).sum()))
Image.fromarray((np.clip(out, 0, 1)*255+0.5).astype(np.uint8)).save(out_p)
