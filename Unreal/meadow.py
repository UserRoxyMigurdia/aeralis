"""Place meadow grass on the exported triangles. No physics collision required."""
from collections import defaultdict
import struct,json,math

def terrain_surface(path):
    with path.open('rb') as f:
        f.seek(12)
        length=struct.unpack('<I4x',f.read(8))[0]
        glb=json.loads(f.read(length))
        binary=f.tell()+8
        def read(index):
            a=glb['accessors'][index]
            view=glb['bufferViews'][a['bufferView']]
            f.seek(binary+view.get('byteOffset',0)+a.get('byteOffset',0))
            fmt={5126:'<fff',5125:'<III',5123:'<HHH'}[a['componentType']]
            count=a['count'] if a['type']=='VEC3' else a['count']//3
            return list(struct.iter_unpack(fmt,f.read(struct.calcsize(fmt)*count)))
        cells=defaultdict(list)
        mesh=next(m for m in glb['meshes'] if m['name'].startswith('Valley'))
        for prim in mesh['primitives']:
            v=read(prim['attributes']['POSITION'])
            for i,j,k in read(prim['indices']):
                (x,z,ny),(a,b,c),(d,e,g)=v[i],v[j],v[k]
                if not (-520<x<1910 and -935<ny<1010):continue
                y=-ny
                x1,x2=min(x,a,d),max(x,a,d)
                y1,y2=min(y,-c,-g),max(y,-c,-g)
                dx,dy,ex,ey=a-x,-c-y,d-x,-g-y
                det=dx*ey-dy*ex
                if abs(det)<1e-6:continue
                tri=(x,y,z,ey/det,-ex/det,-dy/det,dx/det,b-z,e-z)
                for xi in range(math.floor(x1/8),math.floor(x2/8)+1):
                    for yi in range(math.floor(y1/8),math.floor(y2/8)+1):
                        cells[xi,yi].append(tri)
    def height(x,y):
        for a,b,h,xx,xy,yx,yy,h1,h2 in cells.get((math.floor(x/8),math.floor(y/8)),()):
            u=xx*(x-a)+xy*(y-b)
            v=yx*(x-a)+yy*(y-b)
            if u>=-1e-6 and v>=-1e-6 and u+v<=1.000001:
                return h+u*h1+v*h2
        return None
    return height
