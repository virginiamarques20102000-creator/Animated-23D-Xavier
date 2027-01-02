"""gera.py k n — operário: renderiza cada cena assim que todos os desenhos dela existem (e estão em HD)"""
import sys,os,time,subprocess,re
B='/tmp/claude-0/s/651813703852/scratchpad/p3';k,n=sys.argv[1:3]
D=[('fechadura berco velas brasa pergunta responde maos chega',''),('jantar janela','casa_1 janela_1 menina'),('dinheiro tudo','mansao_1'),('espelho','espelho_1 corredor_1'),('implora','ajoelha corredor_1'),('cumpriu acha luz_cai atras','corredor_1'),('topo','topo_1'),('casa','relogio mansao_1'),('carro','carro_1'),('foto','mesa_1')]
while D and not os.path.exists(B+'/PARA_G'):
    for d in D:
        if all(os.path.exists(f'{B}/ok/{a}') for a in d[1].split()):
            if subprocess.run([sys.executable,B+'/exu.py',B+'/f',k,n]+d[0].split()).returncode==0: D.remove(d)
            break
    else: time.sleep(2)
