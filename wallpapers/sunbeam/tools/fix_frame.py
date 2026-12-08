# Put the window frame back on a night image: every pixel inside the window area that is NOT glass
# but was painted night-sky gets the plain moonlit grade of the day image instead. Nothing else changes.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
day_p, night_p, out_p = sys.argv[1:4]
day = np.asarray(Image.open(day_p).convert('RGB')).astype(np.float32)/255
nt = np.asarray(Image.open(night_p).convert('RGB')).astype(np.float32)/255
H, W = day.shape[:2]; S = W/1344.0
def P(pts): return [(x*S, y*S) for x, y in pts]
top = lambda x: 137 + (x-870)*0.469
botL = lambda x: 413 + (x-850)*0.45
botR = lambda x: 471 + (x-967)*0.45
glass = Image.new('L', (W, H), 0); g = ImageDraw.Draw(glass)
g.polygon(P([(825.5, top(825.5)), (927.6, top(927.6)), (927.6, botL(927.6)), (825.5, botL(825.5))]), 255)
g.polygon(P([(946.8, top(946.8)), (1056.6, top(1056.6)), (1056.6, botR(1056.6)), (946.8, botR(946.8))]), 255)
glass = np.asarray(glass) > 0
# moonlit grade, identical to the one the night image was made with
lum = (day @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
graded = np.power(0.7*day + 0.3*lum, 1.7) * np.array([0.72, 0.80, 1.0], np.float32) * 0.9
halo = Image.new('L', (W, H), 0); ImageDraw.Draw(halo).polygon(P([(800, 90), (1080, 215), (1080, 440), (800, 440)]), 255)
halo = np.asarray(halo.filter(ImageFilter.GaussianBlur(40*S))).astype(np.float32)[..., None]/255
graded = 1-(1-graded)*(1-halo*0.10*np.array([0.6, 0.7, 1.0], np.float32))
Yd = (np.arange(H)/S)[:, None]; Xd = (np.arange(W)/S)[None, :]
area = (Xd > 805) & (Xd < 1060) & (Yd > 100) & (Yd < 530)
skyish = (nt[..., 2] - nt[..., 0] > 0.06) & (nt.max(-1) < 0.45)     # navy painted by the night pass
wrong = area & ~glass & skyish
m = Image.fromarray((wrong*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.6*S))
a = (np.asarray(m).astype(np.float32)/255)[..., None] * (~glass)[..., None]
out = nt*(1-a) + graded*a
ref = area & ~glass & ~skyish & (day.max(-1) < 0.7)
print('frame pixels fixed:', int(wrong.sum()), ' grade match on untouched frame (mean abs diff):', float(np.abs(nt-graded)[ref].mean()))
Image.fromarray((np.clip(out, 0, 1)*255+0.5).astype(np.uint8)).save(out_p)
