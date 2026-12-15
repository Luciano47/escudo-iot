from escudo_iot import EscudoIoT
ok=0
def t(c):
    global ok; ok+=1 if c else 0
e=EscudoIoT()
for i,tipo in enumerate(["camera","lampada","tomada","sensor","fechadura"]*4):
    t(e.registrar(f"d{i}",tipo,"SenhaForte123!","abc","abc")=="REGISTRADO")
for i in range(20): t(e.registrar(f"x{i}","desconhecido","SenhaForte123!","abc","abc")=="BLOQUEADO_TIPO")
for i in range(20): t(e.registrar(f"y{i}","camera","1234","abc","abc")=="BLOQUEADO_SENHA_FRACA")
for i in range(10): t(e.registrar(f"z{i}","camera","SenhaForte123!","falso","abc")=="BLOQUEADO_FIRMWARE")
for c in ["ligar","desligar","ler_sensor","ajustar","travar"]*2: t(e.comando("d0",c,True)=="PERMITIDO")
for i in range(10): t(e.comando("hacker","destravar",False,f"10.0.0.{i}")=="BLOQUEADO_DESCONHECIDO")
for i in range(5): t(e.comando("d0","comando_hacker",True,f"11.0.0.{i}")=="BLOQUEADO_COMANDO")
t(e.porta(443)=="PERMITIDA"); t(e.porta(8883)=="PERMITIDA"); t(e.porta(23)=="BLOQUEADA"); t(e.porta(1883)=="BLOQUEADA"); t(e.porta(9999)=="BLOQUEADA_PADRAO")
print(f"{ok}/100"); assert ok==100
