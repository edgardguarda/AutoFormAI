"""Explicit, bounded document rectification; no automatic corner guessing."""
import math

def rectify(image, corners, *, max_pixels=20_000_000):
    from PIL import Image
    if image.width*image.height>max_pixels: raise ValueError('Imagem excede limite de pixels')
    if not isinstance(corners,(list,tuple)) or len(corners)!=4: raise ValueError('Informe quatro cantos')
    points=[]
    for p in corners:
        if not isinstance(p,(tuple,list)) or len(p)!=2 or any(type(v) not in (float,int) or not math.isfinite(v) for v in p): raise ValueError('Coordenadas inválidas')
        x,y=p
        if not (0<=x<image.width and 0<=y<image.height): raise ValueError('Canto fora da imagem')
        points.append((float(x),float(y)))
    # Require convex polygon in TL, TR, BR, BL order in image coordinates.
    for i in range(4):
        a,b,c=(points[(i+j)%4] for j in range(3))
        if (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])<=1: raise ValueError('Cantos devem formar quadrilátero convexo em ordem horária')
    w=round(max(math.dist(points[0],points[1]),math.dist(points[3],points[2])))
    h=round(max(math.dist(points[0],points[3]),math.dist(points[1],points[2])))
    if min(w,h)<16 or w*h>max_pixels: raise ValueError('Dimensões corrigidas fora dos limites')
    # Inverse homography: output coordinates -> original image coordinates.
    rows=[]
    for (x,y),(u,v) in zip(((0,0),(w-1,0),(w-1,h-1),(0,h-1)),points):
        rows.extend(([x,y,1,0,0,0,-u*x,-u*y,u],[0,0,0,x,y,1,-v*x,-v*y,v]))
    for i in range(8):
        pivot=max(range(i,8),key=lambda j:abs(rows[j][i]))
        rows[i],rows[pivot]=rows[pivot],rows[i]
        d=rows[i][i]
        if abs(d)<1e-10: raise ValueError('Geometria degenerada')
        rows[i]=[v/d for v in rows[i]]
        for j in range(8):
            if j!=i:
                factor=rows[j][i]; rows[j]=[a-factor*b for a,b in zip(rows[j],rows[i])]
    coeff=tuple(r[-1] for r in rows)
    denominators=[1+coeff[6]*x+coeff[7]*y for x,y in ((0,0),(w-1,0),(w-1,h-1),(0,h-1))]
    if min(denominators)<=1e-8 or not all(math.isfinite(v) for v in coeff): raise ValueError('Geometria instável')
    return image.convert('RGB').transform((w,h),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC,fillcolor='white')
