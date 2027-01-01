"""warm.py: import it in the parent process of a test: the game files are read once and every game (one process each) gets them for free"""
import os,sys,glob,gc
import pdx,world,focusx,focussim,focusdata,jit
_P=os.getpid();_C={};_U=set()
def _wrap(m,name):
    f=getattr(m,name)
    def g(root,*a,**k):
        q=(m.__name__,name,root)+a
        # only a child, and only once: a game may change what it gets
        if not k and q in _C and os.getpid()!=_P and q not in _U:_U.add(q);return _C[q]
        return f(root,*a,**k)
    setattr(m,name,g);return f
def warm(root=world.SP+'md203',mods=()):
    sys.modules['__main__'].Data=world.Data
    for m,n in((world,'data'),(focusdata,'load'),(focussim,'evindex'),(focussim,'mtth'),(focusx,'onact')):
        f=_wrap(m,n);_C[(m.__name__,n,root)]=f(root)
    for d in('scripted_effects','scripted_triggers'):
        for r in (root,)+tuple(mods):
            for f in sorted(glob.glob(r+'/common/'+d+'/*.txt')):
                i=(f,os.path.getmtime(f))
                if i not in pdx.PARSED:pdx.PARSED[i]=pdx.parse(open(f,encoding='utf-8-sig',errors='replace').read())
    # a very short game fills jit.CODE (translated scripts); every child gets them for free
    R=dict(world.World.R);o=sys.stdout
    try:
        world.World.R=dict(world.RULE);world.World.R['fdiopt']={}
        for m in (tuple(mods) or (world.SP+'build/Q0/MD_Auto_Economy',))[:3]:focusx.play('BRA',.05,'wise',mod=m,seed=1,events=True,root=os.path.basename(root))
    finally:world.World.R=R;sys.stdout=o
    gc.collect();gc.freeze()
