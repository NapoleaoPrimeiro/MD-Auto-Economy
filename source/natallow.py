"""natallow.py ROOT OUT : which clean decisions each country is allowed to have at all"""
import sys,json;from multiprocessing import Pool;import natwatch
if __name__=='__main__':
    r,o=sys.argv[1:3];T=open('all231.txt').read().replace('\n','').replace(' ','').split(',')
    with Pool(4,maxtasksperchild=12) as p:A=p.map(natwatch.first,[(t,r) for t in T],3)
    json.dump(dict(A),open(o,'w'));print(len(A))
