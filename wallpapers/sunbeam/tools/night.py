import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255
H, W = im.shape[:2]
S = W / 1344.0                       # all coordinates below are in 1344x768 design units
def P(pts): return [(x*S, y*S) for x, y in pts]
def B(box): return [c*S for c in box]
from scipy import ndimage as ndi
# 1. moonlit grade: darken midtones, keep highlights, cool tint, partial desaturate
lum = (im @ np.array([0.299,0.587,0.114],np.float32))[...,None]
g = 0.7*im + 0.3*lum
night = np.power(g, 1.7) * np.array([0.72,0.80,1.0],np.float32) * 0.9
# 2. sky panes -> night sky (only bright sky/cloud/sun pixels inside the pane polygons)
# sky = the light region seen through the two panes, found by connectivity from seed points,
# minus the cat (cream, bottom of the left pane) and the plant (green)
Yd = (np.arange(H)/S)[:,None]; Xd = (np.arange(W)/S)[None,:]
win = (Xd > 800) & (Xd < 1075) & (Yd > 80) & (Yd < 560)
light = im.min(axis=2) > 0.5
warm_ = im[...,0]-im[...,2] > 0.047
cat = ((Xd < 935) & (Yd > 395) & warm_) | ((Xd >= 935) & (Yd > 405) & warm_ & ~((Xd < 948) & (Yd < 438)))
win &= ~((Xd >= 935) & (Yd > 468 + (Xd-940)*0.45))      # right pane stops at its bottom frame
green = (im[...,1] > im[...,2]+0.08) & (im[...,1] > im[...,0])
lab, _ = ndi.label(win & light & ~cat & ~green)
ids = {lab[int(y*S), int(x*S)] for x, y in [(870,250),(1000,300),(1030,450),(942,420),(943,441),(965,450),(985,462),(1050,495)]} - {0}
sky = np.isin(lab, list(ids))
sky |= (Xd > 937) & (Xd < 950) & (Yd > 428) & (Yd < 448) & light & (im.max(axis=2) < 0.88)   # glass under the mullion
sky |= win & light & ~green & (im[...,2]-im[...,0] > 0.02) & (Xd >= 940)   # sky between the leaves
pm = ndi.binary_dilation(sky, iterations=max(2, round(2*S)))
yy = np.linspace(0,1,H)[:,None]
top, bot = np.array([0.08,0.10,0.19]), np.array([0.17,0.20,0.31])
grad = (top*(1-yy[...,None]) + bot*yy[...,None]) * np.ones((1,W,1))
graded = night.copy()
night[sky] = grad[sky]
skyimg = Image.fromarray((np.clip(night,0,1)*255).astype(np.uint8))
dd = ImageDraw.Draw(skyimg)
moon = Image.new('L',(W,H),0); md = ImageDraw.Draw(moon)
cx, cy, r, ox, oy = 1000*S, 250*S, 27*S, 13*S, -7*S
md.ellipse([cx-r,cy-r,cx+r,cy+r],255); md.ellipse([cx-r+ox,cy-r+oy,cx+r+ox,cy+r+oy],0)
moonm = (np.asarray(moon)>0) & sky
arr = np.asarray(skyimg).copy(); arr[moonm] = (241,230,200)
rng = np.random.default_rng(7)
for _ in range(60):
    x, y = int(rng.uniform(824,1056)*S), int(rng.uniform(112,410)*S)
    m = int(3*S)+1
    if sky[y,x] and not moonm[max(0,y-m):y+m, max(0,x-m):x+m].any():
        s = max(1, round((1 if rng.random()<0.8 else 2)*S))
        arr[y:y+s, x:x+s] = (225,228,240)
night = arr.astype(np.float32)/255
a = np.asarray(Image.fromarray((sky*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.9*S))).astype(np.float32)[...,None]/255
a = np.maximum(a, sky[...,None]*1.0) * pm[...,None]
night = graded*(1-a) + night*a
# 3. desk lamp hidden past the left image edge, on the part of the desk that is out of frame.
# Isometric frame measured from the day image: screen x = u + v, screen y = Y0 - K*(u - v) - z
# (u along the left wall, v away from it, z up). Floor meets the left wall at y=732 for x=0.
Y0, K, DESK_Z, DESK_U, DESK_V = 732.0, 0.44, 175.0, 300.0, 122.0
LAMP = np.array([-45.0, 45.0, DESK_Z + 160.0])          # head position
AIM = np.array([110.0, 60.0, DESK_Z]) - LAMP             # pointed at the laptop
AIM /= np.linalg.norm(AIM)
xs, ys = np.meshgrid(np.arange(W, dtype=np.float32)/S, np.arange(H, dtype=np.float32)/S)
def lamp(u, v, z, normal):
    d = LAMP[None, None, :] - np.stack([u, v, z], -1)
    dist = np.linalg.norm(d, axis=-1); dn = d / dist[..., None]
    cos_in = np.clip((dn * np.array(normal)).sum(-1), 0, 1)
    cos_ax = (-dn * AIM).sum(-1)
    spot = np.clip((cos_ax - 0.35) / (0.80 - 0.35), 0, 1); spot = spot * spot * (3 - 2 * spot)
    return spot * cos_in * (210.0 / dist) ** 2
def mask_from(poly):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(P(poly), 255); return np.asarray(m) > 0
amber = np.array([0.95, 0.62, 0.30], np.float32)
# desk top (z = DESK_Z): laptop and mug ride on it
uv = (Y0 - DESK_Z - ys) / K
u, v = (xs + uv) / 2, (xs - uv) / 2
desk = mask_from([(0, 557), (300, 425), (422, 479), (422, 492), (0, 682)])
e_desk = np.clip(lamp(u, v, np.full_like(u, DESK_Z), (0, 0, 1)) * 1.6, 0, 1) * desk
warm = np.clip(im * np.array([1.08, 0.92, 0.72], np.float32), 0, 1)
lit = np.maximum(warm * 0.95, night + amber * 0.40)
night = night + (lit - night) * e_desk[..., None]
# left wall (v = 0): everything above the floor line, left of the room corner, that still looks like wall
z_w = Y0 - K * xs - ys
wallpx = (xs < 625) & (z_w > 0) & ~desk & (np.abs(im[..., 0] - im[..., 2]) < 0.16) & (im.min(-1) > 0.30)
e_wall = np.clip(lamp(xs, np.zeros_like(xs), z_w, (0, 1, 0)) * 1.3, 0, 1) * wallpx
night = 1 - (1 - night) * (1 - e_wall[..., None] * 0.55 * amber)
# floor (z = 0) in front of the desk, minus the desk top's shadow and the chair
uv_f = (Y0 - ys) / K
uf, vf = (xs + uv_f) / 2, (xs - uv_f) / 2
t = (LAMP[2] - DESK_Z) / LAMP[2]                          # where the ray to the lamp crosses the desk plane
cu, cv = uf + (LAMP[0] - uf) * (1 - t), vf + (LAMP[1] - vf) * (1 - t)
shadow = (cu <= DESK_U) & (cv >= 0) & (cv <= DESK_V)
woodish = (im[..., 0] - im[..., 2] > 0.12)
floorpx = (ys > Y0 - K * xs) & ~desk & woodish & ~shadow & (xs < 700)
e_floor = np.clip(lamp(uf, vf, np.zeros_like(uf), (0, 0, 1)) * 1.3, 0, 1) * floorpx
e_floor = np.asarray(Image.fromarray((e_floor * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3*S))).astype(np.float32) / 255
night = 1 - (1 - night) * (1 - e_floor[..., None] * 0.45 * amber)
# soft halo of moonlight around the window on the wall
halo = Image.new('L',(W,H),0); hd = ImageDraw.Draw(halo); hd.polygon(P([(800,90),(1080,215),(1080,440),(800,440)]),255)
halo = np.asarray(halo.filter(ImageFilter.GaussianBlur(40*S))).astype(np.float32)[...,None]/255
night = 1-(1-night)*(1-halo*~pm[...,None]*0.10*np.array([0.6,0.7,1.0],np.float32))
Image.fromarray((np.clip(night,0,1)*255).astype(np.uint8)).save(dst)
