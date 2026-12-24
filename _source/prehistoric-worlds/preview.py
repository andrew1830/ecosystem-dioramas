"""python3 preview.py name [view...]   quick lit pictures of one animal"""
import sys,bpy,numpy as np,json,math
import common as K
from mathutils import Vector
name=sys.argv[1];Z=np.load(f'beasts/{name}.npz');J=json.load(open(f'beasts/{name}.json'))
views=sys.argv[2:] or ['side','front','head','top'];sc=K.sc
o=K.add('m',Z['V'],Z['F']);m=o.data;a=m.color_attributes.new('c','FLOAT_COLOR','POINT');c=np.ones((len(Z['V']),4),np.float32);cc=Z['C'];c[:,:3]=np.where(cc<.04045,cc/12.92,((cc+.055)/1.055)**2.4)*Z['X'][:,3:4];a.data.foreach_set('color',c.ravel())
m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
mt=K.mat;mt.use_nodes=True;nt=mt.node_tree;b=nt.nodes['Principled BSDF'];v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='c';nt.links.new(v.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.55
for e,r in J['meta'].get('eyes',[]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r,location=e);q=bpy.context.object;mm=bpy.data.materials.new('e');mm.use_nodes=True;mm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.02,.015,.01,1);mm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.05;q.data.materials.append(mm)
bpy.ops.mesh.primitive_plane_add(size=20);g=bpy.context.object;g.rotation_euler=(math.pi/2,0,0);g.location=(0,-.002,0)
w=sc.world;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.82,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.55
l=bpy.data.lights.new('s','SUN');l.energy=3.4;l.angle=.06;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);lo.rotation_mode='QUATERNION';lo.rotation_quaternion=Vector((.5,-1.2,-.8)).to_track_quat('-Z','Y')
cam=bpy.data.cameras.new('c');cam.lens=70;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co;co.rotation_mode='QUATERNION'
lo_,hi=Z['V'].min(0),Z['V'].max(0);ce=(lo_+hi)/2;R=np.linalg.norm(hi-lo_)
sc.render.resolution_x=760;sc.render.resolution_y=520;sc.cycles.samples=14;sc.cycles.use_denoising=False;sc.view_settings.view_transform='Standard'
try:sc.cycles.use_denoising=True
except Exception:pass
hd=np.array(J['meta'].get('look',ce));hs=J['meta'].get('hs',.35)
V=dict(side=(ce,(0,.12,1),R*1.75),back=(ce,(-.8,.35,1),R*1.7),front=(ce,(1,.25,.75),R*1.75),head=(hd,(.35,.12,1),hs*3.9),face=(hd,(1,.12,.45),hs*3.9),headside=(hd,(0,.03,1),hs*3.6),top=(ce,(0.02,1,.3),R*1.8),under=(hd,(.6,-.35,1),hs*3.9),foot=(np.array([ce[0],.1,0]),(.4,.25,1),R*.7))
out=[]
for k in views:
    t,d,r=V[k];d=np.array(d,float);d/=np.linalg.norm(d);p=t+d*r;co.location=p;q=Vector(-d);co.rotation_quaternion=q.to_track_quat('-Z','Y') if k!='top' else q.to_track_quat('-Z','Y');co.location=p
    # keep y up
    f=-d;s=np.cross(f,[0,1,0]);s/=np.linalg.norm(s);u=np.cross(s,f);from mathutils import Matrix
    co.rotation_mode='QUATERNION';co.rotation_quaternion=Matrix([[s[0],u[0],-f[0]],[s[1],u[1],-f[1]],[s[2],u[2],-f[2]]]).to_quaternion()
    sc.render.filepath=f'/tmp/pv_{k}.png';bpy.ops.render.render(write_still=True);out.append(sc.render.filepath)
import cv2
im=[cv2.imread(p) for p in out];
while len(im)%2:im.append(np.zeros_like(im[0]))
cv2.imwrite(f'/tmp/{name}.jpg',np.vstack([np.hstack(im[i:i+2]) for i in range(0,len(im),2)]),[1,88])
