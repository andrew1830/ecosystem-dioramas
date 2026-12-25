"""python3 view.py out.jpg part[,part] cx,cy,cz dx,dy,dz dist [name ...]   a quick lit look at packed parts"""
import sys,numpy as np,json,math,cv2
import common as K,bpy
from mathutils import Matrix
out,parts,c,d,dist=sys.argv[1:6];names=sys.argv[6:];c=np.array(eval('['+c+']'),float);d=np.array(eval('['+d+']'),float);d/=np.linalg.norm(d);sc=K.sc
mt=K.mat;mt.use_nodes=True;nt=mt.node_tree;b=nt.nodes['Principled BSDF'];v=nt.nodes.new('ShaderNodeVertexColor');v.layer_name='c';nt.links.new(v.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.7
for p in parts.split(','):
    Z=np.load(p if '/' in p else f'parts/{p}.npz');J=json.load(open((p[:-4] if '/' in p else f'parts/{p}')+'.json'));I=J.get('inst',{})
    ks=['']if 'V' in Z.files else list(dict.fromkeys(q.split('|')[0] for q in Z.files))
    for k in ks:
        if names and k and k not in names:continue
        g=lambda q:Z[f'{k}|{q}'] if k else Z[q]
        o=K.add('m_'+k,g('V'),g('F'));m=o.data;a=m.color_attributes.new('c','FLOAT_COLOR','POINT');cc=np.asarray(g('C'),float);q=np.ones((len(cc),4),np.float32);q[:,:3]=np.where(cc<.04045,cc/12.92,((cc+.055)/1.055)**2.4)*np.asarray(g('X'))[:,3:4]**.5;a.data.foreach_set('color',q.ravel());m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
        if k in I:
            for r in I[k]:e=bpy.data.objects.new('i',m);sc.collection.objects.link(e);e.location=r[:3];e.scale=(r[3],)*3;e.rotation_mode='QUATERNION';e.rotation_quaternion=(r[7],r[4],r[5],r[6])
            o.location=(500,0,0)
w=sc.world;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.9,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7
from mathutils import Vector
l=bpy.data.lights.new('s','SUN');l.energy=3.6;l.angle=.03;lo=bpy.data.objects.new('s',l);sc.collection.objects.link(lo);lo.rotation_mode='QUATERNION';lo.rotation_quaternion=Vector((.62,-1.0,-.80)).to_track_quat('-Z','Y')
cam=bpy.data.cameras.new('c');cam.lens=70;cam.clip_end=200;co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);sc.camera=co
f=-d;s=np.cross(f,[0,1,0]);s/=np.linalg.norm(s);u=np.cross(s,f);co.rotation_mode='QUATERNION';co.rotation_quaternion=Matrix([[s[0],u[0],-f[0]],[s[1],u[1],-f[1]],[s[2],u[2],-f[2]]]).to_quaternion();co.location=c+d*float(dist)
sc.render.resolution_x=1000;sc.render.resolution_y=1000;sc.cycles.samples=12;sc.view_settings.view_transform='Standard'
try:sc.cycles.use_denoising=True
except Exception:pass
sc.render.filepath='/tmp/v.png';bpy.ops.render.render(write_still=True);cv2.imwrite(out,cv2.imread('/tmp/v.png'),[1,86])
