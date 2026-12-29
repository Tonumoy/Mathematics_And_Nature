import numpy as np
def eqs():
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; plt.rcParams['mathtext.fontset']='cm'; f=plt.figure(figsize=(10.8,2.2),dpi=100); f.patch.set_alpha(0)
    f.text(.5,.66,r'$\vec{n}=\sum_{dots}\frac{s-v}{\|s-v\|}\qquad v_{new}=v+d\,\frac{\vec{n}}{\|\vec{n}\|}$',color='w',fontsize=36,ha='center',va='center'); f.canvas.draw(); a=np.asarray(f.canvas.buffer_rgba())[...,3].astype('f4')/255; plt.close(f); return a
EQ=eqs()
