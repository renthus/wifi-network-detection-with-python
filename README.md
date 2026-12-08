# Wi-Fi Network Detection & Security Auditor

<p>
   <img src="http://img.shields.io/static/v1?label=STATUS&message=CONCLU%C3%8DDO&color=GREEN&style=for-the-badge"/>
</p>

### Tópicos

- [Descrição do projeto](#descrição-do-projeto)

- [Funcionalidades](#funcionalidades)

- [Tecnologias utilizadas](#tecnologias-utilizadas)

- [Acesso ao projeto](#acesso-ao-projeto)

- [Abrir e executar o projeto](#abrir-e-executar-o-projeto)

- [Desenvolvedores](#desenvolvedores)

## Descrição do projeto

<p align="justify">
Ferramenta multiplataforma em Python (sem dependências externas) para detecção e auditoria de segurança de redes Wi-Fi próximas em Linux (<code>nmcli</code>) e Windows (<code>netsh</code>). Classifica automaticamente o nível de risco de cada rede detectada — destacando redes abertas, WEP ou WPA legado — e permite exportar relatórios estruturados em JSON ou CSV.
</p>

## Funcionalidades

:heavy_check_mark: `Detecção multiplataforma:` suporte nativo a Linux (`nmcli`) e Windows (`netsh`).

:heavy_check_mark: `Auditoria de segurança:` classifica redes em `LOW (WPA3)`, `OK (WPA2)`, `MEDIUM (Legacy WPA)` e `HIGH (Open/WEP)`.

:heavy_check_mark: `Filtro de redes vulneráveis:` flag `--only-insecure` para listar apenas redes com risco alto ou médio.

:heavy_check_mark: `Exportação de relatórios:` salva resultados em `--json` ou `--csv` para análise e documentação.

:heavy_check_mark: `Modo demonstração:` flag `--demo` para testar a ferramenta mesmo em ambientes sem placa Wi-Fi.

## Tecnologias utilizadas
<p>
<img align="center" alt="Renato-Python" height="30" width="40" src="https://raw.githubusercontent.com/devicons/devicon/master/icons/python/python-original.svg">
<img align="center" alt="Renato-Linux" height="30" width="40" src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/linux/linux-original.svg">
<img align="center" alt="Renato-Git" height="30" width="40" src="https://cdn.jsdelivr.net/gh/devicons/devicon/icons/git/git-original.svg">
</p>

## Acesso ao projeto

Você pode [acessar o código fonte do projeto](https://github.com/renthus/wifi-network-detection-with-python).

## Abrir e executar o projeto

```bash
git clone https://github.com/renthus/wifi-network-detection-with-python.git
cd wifi-network-detection-with-python
python3 main.py                  # varredura real (Linux/Windows)
python3 main.py --only-insecure  # filtra apenas redes abertas/WEP/WPA legado
python3 main.py --demo           # executa com dados de exemplo
python3 main.py --demo --json report.json --csv report.csv
```

## Desenvolvedores
| [<img src="https://avatars.githubusercontent.com/u/49447595?v=4" width=115><br><sub>Renato Maldonado</sub>](https://github.com/renthus)
| :---: |
