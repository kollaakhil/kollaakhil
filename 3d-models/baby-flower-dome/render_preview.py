import struct, math

with open("baby-flower-dome.stl","rb") as f:
    f.read(80)
    n = struct.unpack("<I", f.read(4))[0]
    tris=[]
    for _ in range(n):
        f.read(12)
        v0=struct.unpack("<3f", f.read(12)); v1=struct.unpack("<3f", f.read(12)); v2=struct.unpack("<3f", f.read(12))
        f.read(2); tris.append((v0,v1,v2))

# camera: rotate so we look down at ~30 deg elevation, slight azimuth
az=math.radians(35); el=math.radians(28)
ca,sa=math.cos(az),math.sin(az); ce,se=math.cos(el),math.sin(el)
def cam(p):
    x,y,z=p[0],p[1],p[2]-12.0
    x1=x*ca - y*sa; y1=x*sa + y*ca
    y2=y1*ce - z*se; z2=y1*se + z*ce
    return (x1,y2,z2)   # z2 = depth toward viewer

light=(-0.4,-0.5,0.77)
faces=[]
for v0,v1,v2 in tris:
    c0,c1,c2=cam(v0),cam(v1),cam(v2)
    ax,ay,az_=c1[0]-c0[0],c1[1]-c0[1],c1[2]-c0[2]
    bx,by,bz=c2[0]-c0[0],c2[1]-c0[1],c2[2]-c0[2]
    nx,ny,nz=ay*bz-az_*by, az_*bx-ax*bz, ax*by-ay*bx
    L=math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
    nx,ny,nz=nx/L,ny/L,nz/L
    if nz<=0: continue          # backface cull
    lam=max(0.0, nx*light[0]+ny*light[1]+nz*light[2])
    shade=0.28+0.72*lam
    depth=(c0[2]+c1[2]+c2[2])/3.0
    faces.append((depth,(c0,c1,c2),shade))

faces.sort(key=lambda t:t[0])

W,H=900,760
xs=[p[0] for _,t,_ in faces for p in t]; ys=[p[1] for _,t,_ in faces for p in t]
minx,maxx,miny,maxy=min(xs),max(xs),min(ys),max(ys)
scale=min((W-90)/(maxx-minx),(H-90)/(maxy-miny))
ox=W/2-(minx+maxx)/2*scale; oy=H/2+(miny+maxy)/2*scale
def proj(p): return (p[0]*scale+ox, -p[1]*scale+oy)

# base color (soft coral/pink toy)
base=(0xF2,0x8B,0x82)
out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
     f'<rect width="{W}" height="{H}" fill="#f7f4ef"/>',
     f'<ellipse cx="{W/2}" cy="{H*0.80}" rx="{W*0.30}" ry="{W*0.055}" fill="#000" opacity="0.10"/>']
for _,(c0,c1,c2),sh in faces:
    r=min(255,int(base[0]*sh)); g=min(255,int(base[1]*sh)); b=min(255,int(base[2]*sh))
    (x0,y0),(x1,y1),(x2,y2)=proj(c0),proj(c1),proj(c2)
    col=f'#{r:02x}{g:02x}{b:02x}'
    out.append(f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {x2:.1f},{y2:.1f}" fill="{col}" stroke="{col}" stroke-width="0.5"/>')
out.append(f'<text x="{W/2}" y="{H-26}" font-family="Helvetica,Arial,sans-serif" font-size="21" fill="#6a625a" text-anchor="middle">Baby Flower Dome  —  80mm wide x 34mm tall  —  prints flat side down, no supports</text>')
out.append('</svg>')
open("preview.svg","w").write("\n".join(out))
print("faces drawn:",len(faces))
