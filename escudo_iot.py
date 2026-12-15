"""Escudo IoT - Internet das Coisas segura. Educacional.
Dispositivo so entra com identidade, senha forte, firmware oficial e comando conhecido.
Nada diferente entra na rede da casa/empresa."""
import hashlib, hmac, re
from mosca_seguranca import MoscaSeguranca
TIPOS={"camera","lampada","tomada","sensor","fechadura","termostato","tv","geladeira"}
COMANDOS={"ligar","desligar","ler_sensor","ajustar","travar","destravar","ver_camera"}
CRITICOS={"destravar","ver_camera","desligar"}
PORTAS_OK={443,8443,8883}
PORTAS_BLOQ={23,21,80,3389,5555,1883}
class EscudoIoT:
    def __init__(self):
        self.mosca=MoscaSeguranca(); self.dispositivos={}; self.bloqueados=set()
    def senha_forte(self,s):
        return len(s)>=12 and any(c.isupper() for c in s) and any(c.islower() for c in s) and any(c.isdigit() for c in s) and any(not c.isalnum() for c in s)
    def registrar(self,id_,tipo,senha,firmware_hash,hash_oficial):
        if tipo not in TIPOS: return "BLOQUEADO_TIPO"
        if not self.senha_forte(senha): return "BLOQUEADO_SENHA_FRACA"
        if not hmac.compare_digest(firmware_hash,hash_oficial): return "BLOQUEADO_FIRMWARE"
        self.dispositivos[id_]={"tipo":tipo,"senha_hash":hashlib.sha256(senha.encode()).hexdigest()}
        return "REGISTRADO"
    def comando(self,id_,comando,autenticado=True,ip="local"):
        if ip in self.bloqueados: return "BLOQUEADO_IP"
        self.mosca.vigiar(ip,comando)
        if id_ not in self.dispositivos: self.bloqueados.add(ip); return "BLOQUEADO_DESCONHECIDO"
        if comando not in COMANDOS: self.bloqueados.add(ip); return "BLOQUEADO_COMANDO"
        if comando in CRITICOS and not autenticado: self.bloqueados.add(ip); return "BLOQUEADO_SEM_AUTENTICACAO"
        return "PERMITIDO"
    def porta(self,p):
        if p in PORTAS_BLOQ: return "BLOQUEADA"
        return "PERMITIDA" if p in PORTAS_OK else "BLOQUEADA_PADRAO"
if __name__=="__main__":
    e=EscudoIoT(); print(e.registrar("cam1","camera","SenhaForte123!","abc","abc")); print(e.comando("cam1","ver_camera",True)); print(e.comando("hacker","destravar",False,"1.2.3.4")); print("Escudo IoT ativo, Mosca sempre ativa")
