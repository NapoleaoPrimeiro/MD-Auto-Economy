"""focnames.py : data/focname.json = the English name of every national focus of Millennium Dawn 2.0.3 and 2.1 (2.0.3 first)"""
import os;HERE=os.path.dirname(os.path.abspath(__file__))+'/'
import json,re,glob,sys
sys.path.insert(0,'.')
import focusdata
SP=HERE
def texts(root):
    L={}
    for f in glob.glob(SP+root+'/localisation/**/*_l_english.yml',recursive=True):
        for k,v in re.findall(r'^\s*([\w.\-]+):\d*\s*"(.*)"',open(f,encoding='utf-8-sig',errors='ignore').read(),re.M):L[k]=v
    return L
if __name__=='__main__':
    N=json.load(open(SP+'data/focname.json'));a=len(N)
    for root in('md203','md'):
        _,X=focusdata.load(SP+root);L=texts(root);C={}
        # a focus can use the text of another key: text = KEY
        for f in glob.glob(SP+root+'/common/national_focus/*.txt'):
            s=re.sub(r'#.*','',open(f,encoding='utf-8-sig',errors='ignore').read())
            for b in re.split(r'\n\s*(?:shared_|joint_)?focus\s*=\s*\{',s)[1:]:
                i=re.search(r'\bid\s*=\s*([\w.\-]+)',b);t=re.search(r'\n\s*text\s*=\s*"?([\w.\-]+)',b)
                if i and t:C[i[1]]=t[1]
        for i in X:
            if i not in N:
                n=L.get(C.get(i,i)) or L.get(i)
                if n:N[i]=re.sub('§.','',n)
        print(root,len(X),'without a name',[i for i in X if i not in N][:14])
    json.dump(N,open(SP+'data/focname.json','w'));print(a,'->',len(N))
