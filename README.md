# Escudo IoT 🌐🛡️
Internet das Coisas segura: câmera, lâmpada, tomada, sensor, fechadura.
- Dispositivo só entra com tipo conhecido, senha forte e firmware oficial
- Comando desconhecido/desconhecido na rede: bloqueado
- Crítico (destravar, ver câmera) só autenticado
- Portas só 443/8443/8883, Telnet e MQTT sem TLS bloqueados
- Mosca de Segurança sempre ativa 🪰
```bash
python3 escudo_iot.py
python3 testar_100.py
python3 testar_mosca_100.py
```
100/100 + Mosca 100/100. Educacional.
## Aberto para estudantes e universidades
Licença MIT.
