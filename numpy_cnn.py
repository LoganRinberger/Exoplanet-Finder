"""A tiny CPU-only 1D CNN with trainable filters, using only NumPy.

Each view is convolved, ReLU-rectified, then averaged over six spatial
regions. The classifier learns from both views jointly.
"""
import numpy as np

def views(data):
    return tuple(np.clip(data[k]/data['noise'][:,None],-40,40).astype('float32')/8
                 for k in ('global_curve','local_curve'))

def sigmoid(z):
    return 1/(1+np.exp(-np.clip(z,-50,50)))

class TinyCNN:
    def __init__(self, seed=439):
        g=np.random.default_rng(seed)
        self.params={k:g.normal(0,s,shape) for k,s,shape in [
            ('wg',.5,(7,12)),('wl',.5,(7,12)),('dense',.1,(144,24)),('out',.15,(24,))]}
        self.params.update(bg=np.zeros(12),bl=np.zeros(12),bd=np.zeros(24),bo=np.zeros(1))
        self.m={k:np.zeros_like(x) for k,x in self.params.items()}
        self.v={k:np.zeros_like(x) for k,x in self.params.items()}
        self.t=0

    def forward(self,g,l, keep=False):
        p=self.params
        towers=[]; states=[]
        for k,x in zip(('g','l'),(g,l)):
            w=np.lib.stride_tricks.sliding_window_view(np.pad(x,((0,0),(3,3))),7,axis=1)
            v=w @ p['w'+k] + p['b'+k]
            slices=np.array_split(np.arange(v.shape[1]),6)
            towers.append(np.column_stack([np.maximum(v[:,i,:],0).mean(axis=1) for i in slices]))
            states.append((w,v,slices))
        h=np.column_stack(towers)
        u=h@p['dense']+p['bd']
        emb=np.maximum(u,0)
        z=emb @ p['out'] + p['bo']
        return (z,(states,h,u,emb)) if keep else z

    def gradients(self, g,l,y,weights):
        p=self.params
        z,(states,h,u,emb)=self.forward(g,l,keep=True)
        dz=(sigmoid(z)-y)*weights/len(y)
        du=(dz[:,None]*p['out'])*(u>0)
        dh=du@p['dense'].T
        grads={'out':emb.T@dz,'bo':np.array([dz.sum()]),'dense':h.T@du,'bd':du.sum(axis=0)}
        for j,(k,(w,v,slices)) in enumerate(zip(('g','l'),states)):
            dp=dh[:,j*72:(j+1)*72].reshape(len(y),6,12)
            dv=np.empty_like(v)
            for i,idx in enumerate(slices):
                dv[:,idx,:]=dp[:,i:i+1,:]/len(idx)
            dv*=v>0
            grads['w'+k]=w.reshape(-1,7).T@dv.reshape(-1,12)
            grads['b'+k]=dv.sum(axis=(0,1))
        return grads

    def step(self,g,l,y,weights,lr=.002):
        gradients=self.gradients(g,l,y,weights)
        self.t+=1
        for k,grad in gradients.items():
            self.m[k]=.9*self.m[k]+.1*grad
            self.v[k]=.999*self.v[k]+.001*grad**2
            self.params[k]-=lr*(self.m[k]/(1-.9**self.t))/(np.sqrt(self.v[k]/(1-.999**self.t))+1e-8)

def bce(z,y,weights):
    return np.mean((np.logaddexp(0,z)-y*z)*weights)
