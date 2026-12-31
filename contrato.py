"""Contrato de teste. Nenhum detector embarcado. Intervalos em amostras [i,j)."""
import json
from pathlib import Path
def triagem(detector,n):
    try:
        if type(n) is not int or n <= 0:
            raise ValueError
        lista=detector()
        if type(lista)!=list:raise ValueError
        snapshot=[]
        for par in lista.copy():
            if type(par) is not list:raise ValueError
            par=par.copy()
            if len(par)!=2 or not all(type(t)==int for t in par) or not 0<=par[0]<par[1]<=n:raise ValueError
            snapshot.append(par)
        lista=snapshot
    except Exception:
        return dict(estado='REVISAR_FALHA',intervalos=[],abster=True,confirmar=False)
    return dict(estado='REVISAR_SOBREPOSICAO' if lista else 'RASCUNHO', intervalos=lista,abster=bool(lista),confirmar=False)
def iou(a,b):
    overlap=max(0,min(a[1],b[1])-max(a[0],b[0]))
    return overlap/((a[1]-a[0])+(b[1]-b[0])-overlap)
if __name__=='__main__':
    if not __debug__:
        raise SystemExit("Execute sem -O ou -OO para preservar as verificações")
    def crash():raise RuntimeError
    def timeout():raise TimeoutError
    falhas=[None,False,{},[[]],[[2,1]],[[1,1]],[[0,100001]],[[-1,3]],[[0,1.3]],[[False,5]]]
    testes=[crash,timeout]+[lambda v=v:v for v in falhas]
    out=[triagem(d,100000) for d in testes]
    assert all(r['abster'] and not r['confirmar'] and r['estado']=='REVISAR_FALHA' for r in out)
    assert triagem(lambda:[],100000)==dict(estado='RASCUNHO',intervalos=[],abster=False,confirmar=False)
    assert triagem(lambda:[[10000,14800]],100000)['estado']=='REVISAR_SOBREPOSICAO'
    assert iou([10000,14800],[10000,14800])==1 and iou([0,100000],[10000,14800])<.5 and iou([10000,14800],[15000,20000])==0
    print('SIMULACAO SOMENTE',len(out),'falhas -> revisar e abster. 2 controles de estado, 3 testes IoU.')

