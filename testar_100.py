"""Prova 100/100 do Escudo IoT 2.0."""
import hashlib

from escudo_iot_2 import EscudoIoT2

ok = total = 0


def prova(cond, nome):
    global ok, total
    total += 1
    if cond:
        ok += 1
    else:
        print("FALHOU:", nome)


def cert(s):
    return hashlib.sha256(s.encode()).hexdigest()


# 1) rede separada (20)
for i in range(10):
    e = EscudoIoT2()
    prova(e.registrar(f"d{i}", "sensor", f"192.168.50.{10+i}", cert(f"d{i}")) == "REGISTRADO",
          f"rede iot ok {i}")
for i in range(10):
    e = EscudoIoT2()
    prova(e.registrar(f"d{i}", "camera", f"192.168.1.{10+i}", cert(f"x{i}"))
          == "BLOQUEADO_FORA_DA_REDE_IOT", f"rede pessoal bloqueia {i}")

# 2) certificado unico (20)
e = EscudoIoT2()
prova(e.registrar("cam1", "camera", "192.168.50.10", cert("cam1")) == "REGISTRADO", "cert ok")
for i in range(9):
    prova(e.registrar(f"clone{i}", "camera", f"192.168.50.{20+i}", cert("cam1"))
          == "BLOQUEADO_CERTIFICADO_REAPROVEITADO", f"clone {i}")
for i in range(5):
    prova(e.registrar(f"s{i}", "sensor", f"192.168.50.{40+i}", "curto")
          == "BLOQUEADO_SEM_CERTIFICADO", f"cert curto {i}")
for i in range(5):
    prova(e.registrar(f"v{i}", "sensor", f"192.168.50.{50+i}", cert(f"v{i}"),
                      validade_ok=False) == "BLOQUEADO_CERTIFICADO_VENCIDO", f"vencido {i}")

# 3) atualizacao so oficial (20)
e = EscudoIoT2()
e.registrar("cam1", "camera", "192.168.50.10", cert("cam1"), versao=3)
for i in range(5):
    prova(e.atualizar("cam1", "site-qualquer", "h", "h", 4) == "BLOQUEADO_CANAL_NAO_OFICIAL",
          f"canal {i}")
for i in range(5):
    prova(e.atualizar("cam1", "oficial-fabricante", "errado", "certo", 4) == "BLOQUEADO_HASH",
          f"hash {i}")
for v in (1, 2, 3, 3, 0):
    prova(e.atualizar("cam1", "oficial-fabricante", "h", "h", v) == "BLOQUEADO_VOLTAR_VERSAO",
          f"downgrade {v}")
prova(e.atualizar("cam1", "oficial-fabricante", "h", "h", 4) == "ATUALIZADO", "atualiza ok")
prova(e.atualizar("cam1", "oficial-loja", "h", "h", 5) == "ATUALIZADO", "atualiza loja ok")
for i in range(3):
    prova(e.atualizar(f"ninguem{i}", "oficial-fabricante", "h", "h", 9)
          == "BLOQUEADO_DESCONHECIDO", f"desconhecido {i}")

# 4) Mosca de comportamento (20)
e = EscudoIoT2(limite_rajada=5)
e.registrar("fec1", "fechadura", "192.168.50.20", cert("fec1"))
for i in range(5):
    prova(e.comando("fec1", "ler_sensor", minuto=1) == "PERMITIDO", f"normal {i}")
prova(e.comando("fec1", "ler_sensor", minuto=1) == "BLOQUEADO_RAJADA", "rajada bloqueia")
prova(e.comando("fec1", "travar", minuto=2) == "BLOQUEADO_QUARENTENA", "quarentena segura")
prova(e.liberar_quarentena("fec1") == "QUARENTENA_MANTIDA", "sem dono nao libera")
prova(e.liberar_quarentena("fec1", dono_confirmou=True) == "LIBERADO", "dono libera")
prova(e.comando("fec1", "travar", minuto=3) == "PERMITIDO", "voltou normal")
for i in range(5):
    prova(e.comando(f"hacker{i}", "destravar", autenticado=False)
          == "BLOQUEADO_DESCONHECIDO", f"hacker {i}")
for i in range(4):
    e2 = EscudoIoT2()
    e2.registrar("f", "fechadura", "192.168.50.20", cert("f"))
    prova(e2.comando("f", "destravar", autenticado=False)
          == "BLOQUEADO_SEM_AUTENTICACAO", f"critico sem auth {i}")

# 5) sem internet direta + acesso pessoal (20)
e = EscudoIoT2()
e.registrar("cam1", "camera", "192.168.50.10", cert("cam1"))
e.registrar("fec1", "fechadura", "192.168.50.20", cert("fec1"))
e.registrar("luz1", "lampada", "192.168.50.30", cert("luz1"))
for i in range(6):
    prova(e.saida_internet("cam1", f"mal{i}.example") == "BLOQUEADO_SEM_INTERNET_DIRETA",
          f"camera direta {i}")
for i in range(4):
    prova(e.saida_internet("fec1", f"mal{i}.example") == "BLOQUEADO_SEM_INTERNET_DIRETA",
          f"fechadura direta {i}")
for i in range(4):
    prova(e.saida_internet("luz1", f"mal{i}.example") == "BLOQUEADO_PADRAO", f"padrao {i}")
prova(e.saida_internet("cam1", "gateway.local") == "PERMITIDO_PELO_ESCUDO", "gateway ok")
prova(e.saida_internet("cam1", "atualizacao.oficial") == "PERMITIDO_PELO_ESCUDO", "update ok")
for i in range(4):
    prova(e.acesso_direto_pessoal(f"192.168.1.{10+i}", "cam1") == "BLOQUEADO_SO_PELO_ESCUDO",
          f"pessoal direto {i}")
e.revogar(cert("cam1"))
prova(e.registrar("cam1", "camera", "192.168.50.10", cert("cam1"))
      == "BLOQUEADO_CERTIFICADO_REVOGADO", "revogado nao volta")

print(f"{ok}/{total}")
assert total == 100 and ok == 100, "TESTE NAO FECHOU 100/100"
print("ESCUDO IOT 2.0 APROVADO 100/100")
