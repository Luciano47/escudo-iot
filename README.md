# Escudo IoT 2.0 🌐🛡️🪰

Internet das Coisas ainda mais segura — evolução do Escudo IoT (repo 118).

1. **Rede separada** — aparelho IoT só na rede IoT, longe do celular e do computador
2. **Certificado único** por aparelho — reaproveitar certificado de outro = bloqueio; vencido/revogado não entra
3. **Atualização só oficial** — canal oficial + hash conferido + proibido voltar versão
4. **Mosca de comportamento** — rajada de comandos ou desconhecido = quarentena, só o dono libera
5. **Sem internet direta** — câmera/fechadura só falam pelo escudo; saída padrão é bloqueada

```bash
python3 escudo_iot_2.py
python3 testar_100.py        # 100/100
python3 testar_mosca_100.py  # 100/100
```

Educacional/defensivo: é a regra de decisão testável, não controla roteador nem aparelho real.

## Aberto para estudantes e universidades
Licença MIT.
