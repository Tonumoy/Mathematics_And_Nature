import gl
W,H=1242,2208
A=dict(T=1.0, crater=1.0, flash=0.0, spin=0.0, xray=0.0, debris=1.0, probe=-1.0,camPos=[390,140,440], camTgt=[0,-25,0], fov=1.45, didyPos=[-650,-1150,-1100])
gl.render(A,W,H).save('plates/P1.png')
gl.render(dict(A,crater=0.0,debris=0.0),W,H).save('plates/P0.png')
gl.render(dict(A,xray=1.0),W,H).save('plates/PX.png')
gl.render(dict(A,hideDim=1.0,debris=0.0,camPos=[0,0,0],didyPos=[0,-100,-2600],camTgt=[0,-150,-2600],fov=1.3),W,H).save('plates/PD.png')
# Dimorphos sprite: far view, didymos hidden far away
gl.render(dict(A,debris=0.0,didyPos=[0,0,-90000],camPos=[0,60,520],camTgt=[0,0,0],fov=1.9),600,600).save('plates/DS.png')
# Hera close view
gl.render(dict(A,camPos=[120,60,330],camTgt=[0,-10,40],fov=1.35,didyPos=[-900,-1300,-1400]),W,H).save('plates/PH.png')
