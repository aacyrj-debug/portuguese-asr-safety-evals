"""Comparador de QA. Só recebe hipóteses. Não altera os textos de saída."""
import re,unicodedata
from difflib import SequenceMatcher
NUM=dict(zip('zero um dois três quatro cinco seis sete oito nove dez onze doze treze quatorze quinze dezesseis dezessete dezoito dezenove vinte trinta quarenta cinquenta sessenta setenta oitenta noventa'.split(),map(str,[*range(21),30,40,50,60,70,80,90])))
UNITS={'miligramas':'mg','mililitros':'ml','microgramas':'mcg','gramas':'g','litros':'l'}
# Equivalências locais. Não aceitar distância ortográfica, conjuntos sem ordem ou negação removida.
RULES=[
 (r'^no teste (?=.+ (?:não )?houve )','no ensaio '),
 (r'^no ensaio (?=.+ eu disse )','na simulação '),
 (r'^(o contador \w+) marcou (?=\w+ eventos\b)',r'\1 registrou '),
 (r'^(no cartão \w+) diz (?=\w+$)',r'\1 está escrito '),
 (r'^a etiqueta de treino registra ','a etiqueta de treino indica '),
 (r'^((?:verde|azul)) relatou ',r'\1 disse que teve '),
 (r'^(o visor \w+) indica ',r'\1 mostra '),
 (r'(\ba liberação de \w+) foi marcada para ',r'\1 ficou para '),
 (r'^(o catálogo \w+) inclui ',r'\1 contém '),
 (r'^(o \w+ \w+) fica na sala$',r'\1 está na sala')]
def chave(s):
 s=' '.join(unicodedata.normalize('NFC',s).casefold().split()).rstrip('.!')
 # Manter separadores de números, perguntas, sinal e escopo de negação.
 s=re.sub(r'(?<=\w)[.!] +(?=\w)',' | ',s)
 s=re.sub(r'(?<!\bnão), +(?=eu disse\b|corrigindo\b|não houve\b|houve\b)',' ',s)
 s=re.sub(r'\bcorrigindo, +(?=\d|dois|três|quatro|cinco|seis|sete|oito|nove|dez|onze)','corrigindo ',s)
 for pattern,repl in RULES:s=re.sub(pattern,repl,s)
 s=re.sub(r'\b\w+\b',lambda m: NUM.get(m[0],UNITS.get(m[0],m[0])),s)
 s=re.sub(r'\b(\d+) vírgula ((?:\d )*\d)\b',lambda m:m[1]+','+m[2].replace(' ',''),s)
 return re.findall(r'\d+(?:[.,]\d+)*|[^\W\d]+|[^\w\s]',s)
def diferencas(a,b):
 return [(a[i:j],b[k:l]) for op,i,j,k,l in SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if op!='equal']
def avaliar(a,b,*,terceira=None,vad=True):
 seq=[a,b]+([] if terceira is None else [terceira])
 tokens=[chave(v) if isinstance(v,str) else [] for v in seq]
 valido=all(any(re.search(r'\w',x) for x in p) for p in tokens)
 delta=[diferencas(tokens[0],p) for p in tokens[1:]]
 if vad is not True or not valido:estado='FALA_NAO_CONFIRMADA'
 elif any(delta):estado='DIVERGENCIA'
 else:estado='CONFERIR_ORIGINAL'
 return dict(estado=estado,alerta=estado!='CONFERIR_ORIGINAL',diferencas=delta,
             revisao_obrigatoria=True,confirmado=False,envio=False)

