"""Escudo IoT 2.0 - Internet das Coisas ainda mais segura. Educacional/defensivo.

Melhorias sobre a 1.0:
1. Rede separada: aparelho IoT so na rede IoT, longe de celular/computador.
2. Certificado unico por aparelho: reaproveitar certificado = bloqueio.
3. Atualizacao so oficial: canal oficial, hash conferido, sem voltar versao.
4. Mosca de comportamento: rajada de comandos / critico de madrugada = quarentena.
5. Sem internet direta: camera/fechadura so falam pelo escudo (gateway).

Nao controla roteador nem aparelho real: e a regra de decisao, testavel.
"""
import hashlib
import hmac
import ipaddress

from mosca_seguranca import MoscaSeguranca

TIPOS = {"camera", "lampada", "tomada", "sensor", "fechadura", "termostato", "tv", "geladeira"}
CRITICOS = {"destravar", "ver_camera", "desligar", "abrir_portao"}
COMANDOS = CRITICOS | {"ligar", "ler_sensor", "ajustar", "travar"}
SEM_INTERNET_DIRETA = {"camera", "fechadura"}
CANAIS_OFICIAIS = {"oficial-fabricante", "oficial-loja"}
DOMINIOS_GATEWAY = {"gateway.local", "atualizacao.oficial"}


class EscudoIoT2:
    def __init__(self, rede_iot="192.168.50.0/24", rede_pessoal="192.168.1.0/24",
                 limite_rajada=20):
        self.mosca = MoscaSeguranca()
        self.rede_iot = ipaddress.ip_network(rede_iot)
        self.rede_pessoal = ipaddress.ip_network(rede_pessoal)
        self.limite_rajada = limite_rajada
        self.dispositivos = {}
        self.certificados = {}      # fingerprint -> id do aparelho
        self.revogados = set()
        self.quarentena = set()
        self._contagem = {}         # (id, minuto) -> comandos

    # 1) rede separada -------------------------------------------------
    def _na_rede(self, ip, rede):
        try:
            return ipaddress.ip_address(ip) in rede
        except ValueError:
            return False

    def registrar(self, id_, tipo, ip, certificado, validade_ok=True, versao=1):
        if tipo not in TIPOS:
            return "BLOQUEADO_TIPO"
        if not self._na_rede(ip, self.rede_iot):
            return "BLOQUEADO_FORA_DA_REDE_IOT"      # nada de IoT na rede pessoal
        if not certificado or len(certificado) < 16:
            return "BLOQUEADO_SEM_CERTIFICADO"
        if certificado in self.revogados:
            return "BLOQUEADO_CERTIFICADO_REVOGADO"
        if not validade_ok:
            return "BLOQUEADO_CERTIFICADO_VENCIDO"
        dono = self.certificados.get(certificado)
        if dono is not None and dono != id_:
            return "BLOQUEADO_CERTIFICADO_REAPROVEITADO"  # 2) unico por aparelho
        self.certificados[certificado] = id_
        self.dispositivos[id_] = {"tipo": tipo, "ip": ip,
                                  "cert": certificado, "versao": versao}
        return "REGISTRADO"

    def revogar(self, certificado):
        self.revogados.add(certificado)
        dono = self.certificados.pop(certificado, None)
        if dono:
            self.dispositivos.pop(dono, None)
        return "REVOGADO"

    # 3) atualizacao so oficial ----------------------------------------
    def atualizar(self, id_, canal, hash_recebido, hash_oficial, nova_versao):
        d = self.dispositivos.get(id_)
        if d is None:
            return "BLOQUEADO_DESCONHECIDO"
        if canal not in CANAIS_OFICIAIS:
            return "BLOQUEADO_CANAL_NAO_OFICIAL"
        if not hmac.compare_digest(hash_recebido, hash_oficial):
            return "BLOQUEADO_HASH"
        if nova_versao <= d["versao"]:
            return "BLOQUEADO_VOLTAR_VERSAO"          # downgrade = ataque classico
        d["versao"] = nova_versao
        return "ATUALIZADO"

    # 4) comando + Mosca de comportamento ------------------------------
    def comando(self, id_, comando, autenticado=True, minuto=0, hora=12):
        self.mosca.vigiar(id_, comando)
        if id_ in self.quarentena:
            return "BLOQUEADO_QUARENTENA"
        if id_ not in self.dispositivos:
            self.quarentena.add(id_)
            return "BLOQUEADO_DESCONHECIDO"
        if comando not in COMANDOS:
            self.quarentena.add(id_)
            return "BLOQUEADO_COMANDO"
        chave = (id_, minuto)
        self._contagem[chave] = self._contagem.get(chave, 0) + 1
        if self._contagem[chave] > self.limite_rajada:
            self.quarentena.add(id_)                  # rajada = comportamento estranho
            return "BLOQUEADO_RAJADA"
        if comando in CRITICOS and not autenticado:
            return "BLOQUEADO_SEM_AUTENTICACAO"
        if comando in CRITICOS and (hora < 5 or hora >= 23) and not autenticado:
            return "BLOQUEADO_MADRUGADA"
        return "PERMITIDO"

    def liberar_quarentena(self, id_, dono_confirmou=False):
        if not dono_confirmou:
            return "QUARENTENA_MANTIDA"
        self.quarentena.discard(id_)
        return "LIBERADO"

    # 5) sem internet direta -------------------------------------------
    def saida_internet(self, id_, destino):
        d = self.dispositivos.get(id_)
        if d is None:
            return "BLOQUEADO_DESCONHECIDO"
        if destino in DOMINIOS_GATEWAY:
            return "PERMITIDO_PELO_ESCUDO"
        if d["tipo"] in SEM_INTERNET_DIRETA:
            return "BLOQUEADO_SEM_INTERNET_DIRETA"
        return "BLOQUEADO_PADRAO"                     # deny-by-default pra todos

    def acesso_direto_pessoal(self, ip_origem, id_):
        """Celular/computador da rede pessoal nao fala direto com o aparelho."""
        if id_ not in self.dispositivos:
            return "BLOQUEADO_DESCONHECIDO"
        if self._na_rede(ip_origem, self.rede_pessoal):
            return "BLOQUEADO_SO_PELO_ESCUDO"
        return "BLOQUEADO_PADRAO"


if __name__ == "__main__":
    e = EscudoIoT2()
    cert = hashlib.sha256(b"camera-sala").hexdigest()
    print(e.registrar("cam1", "camera", "192.168.50.10", cert))
    print(e.registrar("cam2", "camera", "192.168.1.10", "a" * 32))     # rede pessoal
    print(e.registrar("clone", "camera", "192.168.50.11", cert))       # cert reaproveitado
    print(e.comando("cam1", "ver_camera", autenticado=True))
    print(e.comando("hacker", "destravar", autenticado=False))
    print(e.saida_internet("cam1", "servidor-do-hacker.example"))
    print(e.saida_internet("cam1", "gateway.local"))
    print("Escudo IoT 2.0 ativo, Mosca sempre ativa")
