# Portfólio de Desafios — Cibersegurança do Zero a prática (DIO)

> **Aviso Legal e Ético:** Todos os laboratórios, scripts, simulações e análises presentes neste repositório foram desenvolvidos em **ambientes 100% isolados e controlados**, com finalidade **exclusivamente educacional** e foco em cibersegurança defensiva. Nunca utilize técnicas ofensivas contra sistemas, redes ou aplicações sem autorização explícita.

---

## Visão Geral do Repositório

Este repositório reúne os **3 desafios práticos** desenvolvidos ao longo da trilha de Cibersegurança, cobrindo desde auditoria de credenciais e simulação controlada de ameaças até a especialização de um agente de IA voltado para **AppSec** e análise de vulnerabilidades:

| Desafio | Tema Principal | Tecnologias e Ferramentas | Documentação |
|---|---|---|---|
| **[Desafio 1](./Desafio1/README.MD)** | Ataques de Força Bruta e *Password Spraying* (FTP, SMB, Web) | Kali Linux, VirtualBox (*Host-Only*), Nmap, Medusa, `smbclient`, Metasploitable 2, DVWA (Docker) | [Ver README](./Desafio1/README.MD) |
| **[Desafio 2](./Desafio2/README.md)** | Simulação de Malwares em Python (Ransomware e Keylogger) | Python 3, `cryptography` (`Fernet`), `pynput`, `smtplib`, `threading` | [Ver README](./Desafio2/README.md) |
| **[Desafio 3](./Desafio3/README.md)** | GuardAI — Especialização do DIO Agent para Análise de Vulnerabilidades | Hermes Agent, DIO Agent, AppSec, SQLite/Flask, OWASP, CWE, MITRE ATT&CK | [Ver README](./Desafio3/README.md) |

---

## Estrutura Geral do Projeto

```text
Desafios/
├── README.md                              # Documentação global de todos os desafios (este arquivo)
├── Desafio1/                              # Força bruta e enumeração com Kali Linux e Medusa
│   ├── README.MD
│   ├── usuarios.txt
│   ├── senhas.txt
│   └── imgs/                              # 17 capturas de tela em ordem cronológica
├── Desafio2/                              # Simulação controlada de Ransomware e Keylogger
│   ├── README.md
│   ├── imgs/                              # Evidências dos testes (ArquivoRoubado, ArrquivoRecuperado, KeyloggerFuncionando)
│   ├── Ransonware/                        # Scripts Fernet (criptografia/descriptografia) + readme.md
│   └── Keylogger/                         # Captura local e envio SMTP + readme.md
└── Desafio3/                              # Especialização de agente AppSec (GuardAI / DIO Agent)
    ├── README.md
    └── dio-agent/
        ├── AGENTS.md
        ├── agent/                         # persona.md e base de conhecimento security-basics.md
        ├── skills/vulnerability-analysis/ # Skill AppSec em 5 etapas (SKILL.md e README.md)
        ├── Tests/                         # app.py / app_fixed.py e app2.py / app2_fixed.py
        └── imgs/                          # 4 evidências de execução no Hermes Agent
```

---

## Resumo dos Desafios

### 1. [Desafio 1 — Ataques de Força Bruta com Kali Linux e Medusa](./Desafio1/README.MD)

- **Proposta do desafio:** configurar um laboratório isolado (Kali Linux e Metasploitable 2 em VirtualBox com rede *Host-Only*, além do DVWA), executar simulações de força bruta em **FTP**, enumeração e *password spraying* em **SMB** e automação em formulário **Web**, documentando wordlists, comandos, validações e mitigações.
- **O que foi implementado e testado:**
  - **Ambiente isolado (`192.168.56.1/24`):** Kali Linux (`192.168.56.102`), Metasploitable 2 (`192.168.56.103`) e DVWA em Docker no host (`192.168.56.1:4280`).
  - **Wordlists:** [usuarios.txt](./Desafio1/usuarios.txt) e [senhas.txt](./Desafio1/senhas.txt).
  - **FTP:** descoberta da porta `21/tcp` (`vsftpd 2.3.4`) com `nmap`, quebra de senha com `medusa -M ftp` e validação manual via `ftp`.
  - **SMB:** enumeração com `nmap --script smb-os-discovery,smb-enum-shares`, validação de acesso anônimo em `//192.168.56.103/tmp`, força bruta e *password spraying* com `medusa -M smbnt` e listagem autenticada com `smbclient -L`.
  - **Web (DVWA):** inspeção de cabeçalhos (`curl -I`) e análise no DevTools do `POST /login.php`, identificando como o redirecionamento `302` e o `user_token` anti-CSRF geram falsos positivos no módulo `web-form` do Medusa.
  - **Mitigações documentadas:** eliminação de credenciais padrão, *rate limiting*/Fail2ban, MFA, *hardening* de FTP/SMB (SFTP, desativação de acesso anônimo e SMBv1) e proteção anti-CSRF.
- **Evidências:** 17 capturas organizadas em [Desafio1/imgs/](./Desafio1/imgs/) e detalhadas em [Desafio1/README.MD](./Desafio1/README.MD).

---

### 2. [Desafio 2 — Simulação Educacional de Malwares em Python (Ransomware e Keylogger)](./Desafio2/README.md)

- **Proposta do desafio:** implementar e documentar simulações em Python de **Ransomware** (criptografia, descriptografia e nota de resgate) e **Keylogger** (captura em `.txt` e envio por e-mail), acompanhadas de uma reflexão sobre defesa e prevenção contra malwares.
- **O que foi implementado e testado:**
  - **Ransomware simulado ([Desafio2/Ransonware/](./Desafio2/Ransonware/)):**
    - [ransonware.py](./Desafio2/Ransonware/ransonware.py): gera chave simétrica `Fernet` (`chave.key`), criptografa os arquivos fictícios de `Text_Files/` (`Usuarios.txt` e `senhas.txt`) ignorando scripts/documentação protegidos e cria `LEIA ISSO.txt`.
    - [descriptografar.py](./Desafio2/Ransonware/descriptografar.py): carrega `chave.key` e restaura os arquivos criptografados.
    - Documentação específica em [Desafio2/Ransonware/readme.md](./Desafio2/Ransonware/readme.md).
  - **Keylogger simulado ([Desafio2/Keylogger/](./Desafio2/Keylogger/)):**
    - [keylogger.py](./Desafio2/Keylogger/keylogger.py): escuta eventos do teclado com `pynput.keyboard.Listener` e registra em `log.txt`.
    - [Keylogger-email.py](./Desafio2/Keylogger/Keylogger-email.py): mantém os registros em memória e realiza envio periódico via `smtplib` (porta `587` com STARTTLS) a cada 60 segundos usando `threading.Timer`.
    - Documentação específica em [Desafio2/Keylogger/readme.md](./Desafio2/Keylogger/readme.md).
  - **Defesa e prevenção documentadas:** defesa em profundidade com backups 3-2-1 imutáveis, EDR/antivírus (detecção comportamental de criptografia em massa e *hooks* globais de teclado), firewall/*egress filtering*, *sandboxing*, menor privilégio, MFA e conscientização.
- **Evidências:** capturas de tela em [Desafio2/imgs/](./Desafio2/imgs/) e guia consolidado em [Desafio2/README.md](./Desafio2/README.md).

---

### 3. [Desafio 3 — GuardAI: Agente Inteligente para Cibersegurança e Análise de Vulnerabilidades](./Desafio3/README.md)

- **Proposta do desafio:** evoluir o repositório base [dio-agent](https://github.com/digitalinnovationone/dio-agent) no **Hermes Agent** para transformá-lo em um mentor de cibersegurança especializado em AppSec — avaliando contexto, impacto, probabilidade e severidade sem entregar comandos prontos sem diagnóstico prévio.
- **Arquivos criados e ajustados em [Desafio3/dio-agent/](./Desafio3/dio-agent/):**
  - **Skill [`vulnerability-analysis`](./Desafio3/dio-agent/skills/vulnerability-analysis/SKILL.md)** (e resumo em [`README.md`](./Desafio3/dio-agent/skills/vulnerability-analysis/README.md)): roteiro defensivo em 5 etapas (*entender o cenário*, *coletar informações*, *explicar o risco*, *apresentar melhorias* e *ensinar prevenção*).
  - **Base de conhecimento [`security-basics.md`](./Desafio3/dio-agent/agent/knowledge/security-basics.md):** fundamentos de AppSec, Tríade CID (Confidencialidade, Integridade e Disponibilidade), superfície de ataque, OWASP Top 10, CWE, MITRE ATT&CK e ética defensiva.
  - **Configuração e integração:** atualização de [`AGENTS.md`](./Desafio3/dio-agent/AGENTS.md), [`agent/persona.md`](./Desafio3/dio-agent/agent/persona.md) e [`dio-agent/README.md`](./Desafio3/dio-agent/README.md) para acionar a nova skill e consultar a base de conhecimento.
- **Testes e validações em [`Desafio3/dio-agent/Tests/`](./Desafio3/dio-agent/Tests/):**
  - **`app.py` → `app_fixed.py`:** identificação de **SQL Injection** (CWE-89 / MITRE ATT&CK T1190) em função de login SQLite e correção validada com **consultas parametrizadas** (`?`) e fechamento seguro de conexão (`try/finally`).
  - **`app2.py` → `app2_fixed.py`:** auditoria e *hardening* completos de aplicação web **Flask**, corrigindo SQL Injection, armazenamento de senhas em texto claro (para `generate_password_hash`/`check_password_hash`), `SECRET_KEY` fixa (para variável de ambiente), cookies de sessão (`HttpOnly`, `SameSite="Lax"`), XSS, proteção CSRF com `hmac.compare_digest` e tratamento seguro de erros.
- **Evidências:** capturas comparando respostas antes/depois da skill e fluxo interativo em [Desafio3/dio-agent/imgs/](./Desafio3/dio-agent/imgs/) e detalhamento em [Desafio3/README.md](./Desafio3/README.md).

---

## Como Navegar e Reproduzir

1. **Desafio 1 (Redes, Enumeração e Força Bruta):** consulte [Desafio1/README.MD](./Desafio1/README.MD) para configuração da rede *Host-Only* no VirtualBox, subida do DVWA em Docker e comandos do Nmap/Medusa/`smbclient`.
2. **Desafio 2 (Scripts Python em Ambiente Isolado):** instale `cryptography` e `pynput` em uma pasta ou VM de testes e siga os passos de [Desafio2/README.md](./Desafio2/README.md).
3. **Desafio 3 (Agente AppSec no Hermes):** abra o terminal dentro de `Desafio3/dio-agent/` antes de iniciar o `hermes` (para que os arquivos do projeto sejam carregados corretamente) e siga o passo a passo em [Desafio3/README.md](./Desafio3/README.md).

---

## Recursos Úteis e Referências

### Desafio 1 — Força Bruta com Medusa e Kali Linux
- [Kali Linux – Site Oficial](https://www.kali.org/)
- [Medusa – Documentação](http://www.foofus.net/jmk/medusa/medusa.html)
- [Nmap – Manual Oficial](https://nmap.org/book/)
- [DVWA – Damn Vulnerable Web Application](http://www.dvwa.co.uk/)

### Desafio 2 — Simulação de Malwares em Python
- [Python – Documentação Oficial](https://docs.python.org/3/)
- [Cryptography (Fernet)](https://cryptography.io/)
- [pynput – Biblioteca de Captura de Teclado](https://pypi.org/project/pynput/)
- [smtplib – Envio de E-mails com Python](https://docs.python.org/3/library/smtplib.html)

### Desafio 3 — GuardAI e DIO Agent
- [Repositório Base – DIO Agent](https://github.com/digitalinnovationone/dio-agent)

### Materiais de Apoio sobre GitHub e Markdown
- [GitHub Quick Start (DIO)](https://github.com/digitalinnovationone/github-quickstart)
- [GitBook: Formação GitHub Certification](https://aline-antunes.gitbook.io/formacao-fundamentos-github)
- [Documentação do GitHub](https://docs.github.com/)
- [GitHub Markdown](https://docs.github.com/pt/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
