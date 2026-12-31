from PIL import Image
import numpy as np
from scipy import ndimage as nd
im=np.array(Image.open('/mnt/user-data/uploads/575528.jpg').convert('RGB')).astype(int)
# background = plain grey connected to the crop edge
def cut(box):
    x0,y0,x1,y1=box; a=im[y0:y1,x0:x1]
    r,g,b=a[...,0],a[...,1],a[...,2]
    grey=(abs(r-214)<22)&(abs(g-217)<22)&(abs(b-222)<22)
    lab,_=nd.label(grey)
    edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])
    fg=~(np.isin(lab,edge[edge>0])|(grey&(nd.uniform_filter(grey.astype(float),9)>.9)))
    fg=nd.binary_opening(fg)
    pink=(r>150)&(b>140)&(r-g>45)
    pale=fg&(b>170)&(b-g>15)&(r-g>3)
    pink=nd.binary_dilation(pink,iterations=45,mask=pink|pale)
    body=fg&~pink
    body=nd.binary_fill_holes(nd.binary_closing(body,iterations=2))
    l,n=nd.label(body); s=nd.sum(body,l,range(1,n+1))
    body=np.isin(l,np.where(s>600)[0]+1)
    return body,fg&pink&~body
boxes={'front':(70,80,720,1005),'side_arm':(880,80,1225,1005),'side_noarm':(1410,80,1755,1005),'back':(1860,80,2500,1005),'top':(35,1070,440,1365)}
out=im.copy(); sil=np.full_like(im,255)
for n,bx in boxes.items():
    x0,y0,x1,y1=bx; body,cr=cut(bx)
    Image.fromarray((body*255).astype(np.uint8)).save(f'/mnt/user-data/outputs/mask_{n}.png')
    line=nd.binary_dilation(body,iterations=2)&~nd.binary_erosion(body,iterations=2)
    out[y0:y1,x0:x1][line]=(0,200,0)
    sil[y0:y1,x0:x1][body]=(30,30,30); sil[y0:y1,x0:x1][cr]=(240,90,210)
Image.fromarray(out.astype(np.uint8)).save('/mnt/user-data/outputs/soldier_outlines.png')
Image.fromarray(sil.astype(np.uint8)).save('/mnt/user-data/outputs/soldier_silhouettes.png')
