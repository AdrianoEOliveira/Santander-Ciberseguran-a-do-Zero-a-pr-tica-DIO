# Desafio 1 — Ataques de Força Bruta com Kali Linux e Medusa em Ambiente Controlado

> **Aviso Legal e de Segurança:** Todos os testes documentados neste projeto foram realizados em **ambiente 100% isolado e controlado** (rede interna *Host-Only* no VirtualBox com máquinas virtuais próprias e aplicação DVWA local em Docker), com fins **exclusivamente educacionais**. Nunca execute testes de força bruta contra sistemas ou redes sem autorização explícita.

---

## Entendendo o Desafio

Este projeto documenta a prática do **Desafio 1**, aplicando conceitos de segurança ofensiva e defensiva com **Kali Linux**, **Nmap**, **Medusa** e **smbclient** contra alvos vulneráveis de laboratório (**Metasploitable 2** e **DVWA**).

O objetivo é compreender na prática como ocorrem ataques de **força bruta** (*brute force*) e ***password spraying*** em diferentes serviços (FTP, SMB e formulários Web), validar os acessos obtidos, analisar comportamentos reais (como proteção por token anti-CSRF e falsos positivos) e propor **medidas eficazes de mitigação**.

### Objetivos de Aprendizagem
- Compreender ataques de força bruta e *password spraying* em serviços distintos (**FTP**, **SMB** e **Web**).
- Configurar um laboratório isolado com **VirtualBox (Host-Only)**, **Kali Linux**, **Metasploitable 2** e **DVWA (Docker)**.
- Utilizar **Nmap** e **Medusa** para enumeração e auditoria de credenciais em ambiente controlado.
- Analisar resultados reais de execução, incluindo validações manuais e limitações práticas (como tokens CSRF e falsos positivos no módulo `web-form`).
- Propor estratégias de defesa e hardening para prevenir esse tipo de ataque.

---

## Estrutura do Projeto

```text
Desafio1/
├── README.MD                                      # Documentação completa do desafio (este arquivo)
├── usuarios.txt                                   # Wordlist de usuários utilizada nos testes
├── senhas.txt                                     # Wordlist de senhas utilizada nos testes
└── imgs/                                          # Evidências e capturas de tela em ordem cronológica
    ├── 01-virtualbox-rede-host-only.png           # Configuração da rede Host-Only (192.168.56.1/24)
    ├── 02-virtualbox-dhcp-host-only.png           # Servidor DHCP do VirtualBox (192.168.56.101-254)
    ├── 03-metasploitable-ip-ifconfig.png          # IP do Metasploitable 2 (192.168.56.103)
    ├── 04-kali-ip-addr.png                        # IP do Kali Linux (192.168.56.102)
    ├── 05-nmap-varredura-metasploitable.png       # Varredura de portas e serviços com Nmap
    ├── 06-medusa-brute-force-ftp.png              # Ataque de força bruta no FTP (porta 21)
    ├── 07-validacao-acesso-ftp.png                # Validação manual do acesso FTP com msfadmin
    ├── 08-nmap-enumeracao-smb.png                 # Enumeração de SO e compartilhamentos SMB (139/445)
    ├── 9-medusa-smbnt-wordlist-completa.png       # Teste SMB com as wordlists completas (módulo smbnt)
    ├── 10-medusa-password-spraying-smb.png        # Password spraying no SMB (senha única)
    ├── 11-smbclient-acesso-anonimo-tmp.png        # Acesso anônimo ao compartilhamento //192.168.56.103/tmp
    ├── 12-smbclient-validacao-shares-msfadmin.png # Listagem autenticada de compartilhamentos SMB
    ├── 13-dvwa-compose-porta-host-only.png        # Exposição do DVWA na interface Host-Only (4280:80)
    ├── 14-dvwa-docker-compose-up.png              # Inicialização do DVWA com Docker Compose
    ├── 15-kali-curl-dvwa-headers.png              # Inspeção de headers HTTP do DVWA via curl
    ├── 16-dvwa-devtools-csrf-token.png            # Análise do POST e user_token anti-CSRF no DevTools
    └── 17-medusa-web-form-falso-positivo-csrf.png # Falsos positivos no web-form devido a 302 + CSRF token
```

---

## Wordlists Utilizadas

Para manter os testes rápidos e didáticos no laboratório, foram criadas duas wordlists simples:

- **[usuarios.txt](./usuarios.txt)**
  ```text
  admin
  msfadmin
  ftp
  ```

- **[senhas.txt](./senhas.txt)**
  ```text
  123456
  admin
  password
  msfadmin
  12345
  ```

---

## Etapa 1 — Configuração do Ambiente de Laboratório

O laboratório foi montado utilizando **Oracle VirtualBox** em modo **Rede Exclusiva de Hospedeiro (*Host-Only*)**, isolando as máquinas da internet e mantendo a comunicação restrita ao host e às VMs:

| Máquina / Serviço | Papel no Laboratório | Endereço IP |
|---|---|---|
| **Host (Windows + Docker)** | Hospedeiro e execução do DVWA (`4280:80`) | `192.168.56.1` |
| **Kali Linux** | Máquina atacante / auditora | `192.168.56.102` |
| **Metasploitable 2** | Alvo vulnerável (FTP, SMB e outros serviços) | `192.168.56.103` |

### Evidências de Rede e Conectividade

![Configuração da placa Host-Only no VirtualBox](./imgs/01-virtualbox-rede-host-only.png)
![Configuração do servidor DHCP Host-Only no VirtualBox](./imgs/02-virtualbox-dhcp-host-only.png)
![Verificação do IP do Metasploitable 2 com ifconfig](./imgs/03-metasploitable-ip-ifconfig.png)
![Verificação do IP do Kali Linux com ip addr](./imgs/04-kali-ip-addr.png)

### Reconhecimento Inicial com Nmap

A partir do Kali Linux, foi feita a varredura de portas e detecção de versões no Metasploitable 2:

```bash
nmap -n -sV 192.168.56.103
```

O Nmap identificou serviços ativos como `21/tcp` (`vsftpd 2.3.4`), `22/tcp` (`OpenSSH 4.7p1`), `80/tcp` (`Apache httpd 2.2.8`), `139/tcp` e `445/tcp` (`Samba smbd 3.X - 4.X`), `2121/tcp` (`ProFTPD 1.3.1`), `3306/tcp` (`MySQL`), entre outros.

![Varredura Nmap no Metasploitable 2](./imgs/05-nmap-varredura-metasploitable.png)

---

## Etapa 2 — Cenário 1: Força Bruta em FTP

Com a porta `21/tcp` identificada, foi executado o Medusa utilizando o módulo `ftp` para testar a wordlist `senhas.txt` contra o usuário `msfadmin`:

```bash
medusa -h 192.168.56.103 -u msfadmin -P wordlists/senhas.txt -M ftp -f
```

- `-h`: IP do alvo.
- `-u`: usuário único testado.
- `-P`: arquivo de wordlist de senhas.
- `-M ftp`: módulo de protocolo FTP.
- `-f`: interrompe a execução ao encontrar a primeira credencial válida.

**Resultado:** o Medusa encontrou `User: msfadmin Password: msfadmin [SUCCESS]`.

![Ataque de força bruta no FTP com Medusa](./imgs/06-medusa-brute-force-ftp.png)

Em seguida, o acesso foi validado manualmente pelo cliente `ftp`:

```bash
ftp 192.168.56.103
```

Com login `msfadmin` e senha `msfadmin`, o servidor respondeu `230 Login successful.`, confirmando a vulnerabilidade.

![Validação manual de login no serviço FTP](./imgs/07-validacao-acesso-ftp.png)

---

## Etapa 3 — Cenário 2: Enumeração, Força Bruta e *Password Spraying* em SMB

### 3.1 Enumeração de Sistema e Compartilhamentos

Utilizando scripts NSE do Nmap nas portas `139` e `445`:

```bash
nmap -n -Pn -sV -p 139,445 --script smb-os-discovery,smb-enum-shares 192.168.56.103
```

O retorno confirmou **Samba 3.0.20-Debian** (`metasploitable.localdomain`) e identificou compartilhamentos como `ADMIN$` e `IPC$`.

![Enumeração SMB com Nmap](./imgs/08-nmap-enumeracao-smb.png)

### 3.2 Força Bruta e *Password Spraying* no SMB

Inicialmente, foi executado o teste cruzando ambas as listas (`usuarios.txt` × `senhas.txt`) com o módulo `smbnt`:

```bash
medusa -h 192.168.56.103 -U ~/desafio-medusa/wordlists/usuarios.txt -P ~/desafio-medusa/wordlists/senhas.txt -M smbnt -f
```

Em seguida, aplicou-se a técnica de ***password spraying***, em que uma única senha comum é testada contra vários usuários (reduzindo o risco de bloqueio de conta por múltiplas falhas seguidas):

```bash
medusa -h 192.168.56.103 -U wordlists/usuarios.txt -P wordlists/senha_unica.txt -M smbnt -f
```

Em ambos os casos, o Medusa identificou:
`ACCOUNT FOUND: [smbnt] Host: 192.168.56.103 User: msfadmin Password: msfadmin [SUCCESS (ADMIN$ - Access Allowed)]`.

![Ataque SMB com wordlists completas no Medusa](./imgs/9-medusa-smbnt-wordlist-completa.png)
![Password spraying no SMB com Medusa](./imgs/10-medusa-password-spraying-smb.png)

### 3.3 Validação de Acesso Anônimo e Compartilhamentos via `smbclient`

Com o `smbclient`, validou-se primeiro que o compartilhamento `/tmp` permitia login anônimo sem senha (`-N`):

```bash
smbclient //192.168.56.103/tmp -N
```

![Acesso anônimo ao compartilhamento tmp via smbclient](./imgs/11-smbclient-acesso-anonimo-tmp.png)

Depois, utilizando a credencial descoberta, foi possível listar todos os compartilhamentos disponíveis (`print$`, `tmp`, `opt`, `IPC$`, `ADMIN$` e `msfadmin`):

```bash
smbclient -L //192.168.56.103 -U msfadmin
```

![Listagem autenticada de compartilhamentos SMB](./imgs/12-smbclient-validacao-shares-msfadmin.png)

---

## Etapa 4 — Cenário 3: Automação em Formulário Web (DVWA) e Análise de Proteção CSRF

### 4.1 Subindo o DVWA na Rede *Host-Only*

O **DVWA (Damn Vulnerable Web Application)** foi configurado no `compose.yml` para escutar em `192.168.56.1:4280:80` e iniciado no host via Docker (`docker compose up -d`), permitindo acesso direto a partir do Kali Linux.

![Configuração de porta Host-Only no compose.yml do DVWA](./imgs/13-dvwa-compose-porta-host-only.png)
![Containers do DVWA iniciados via Docker Compose](./imgs/14-dvwa-docker-compose-up.png)

Ao consultar o servidor a partir do Kali com `curl -I http://192.168.56.1:4280`, observou-se o redirecionamento `HTTP/1.1 302 Found` para `login.php`, além dos cookies `security=impossible` e `PHPSESSID`:

![Verificação de headers do DVWA com curl](./imgs/15-kali-curl-dvwa-headers.png)

### 4.2 Inspeção do Formulário de Login e Token Anti-CSRF

Ao inspecionar o envio do formulário de login (`POST /login.php`) no DevTools do navegador (aba *Network*), verificou-se que a aplicação envia `username`, `password`, `Login` e um campo dinâmico `user_token`. Quando o token não corresponde à sessão, o DVWA bloqueia a tentativa com a mensagem **`CSRF token is incorrect`**:

![Inspeção do formulário de login e token CSRF no DevTools](./imgs/16-dvwa-devtools-csrf-token.png)

### 4.3 Testes com Medusa (`web-form`) e Lições Aprendidas

Durante a tentativa de automatizar o ataque contra `/login.php` com o módulo `web-form`:

```bash
medusa -h 192.168.56.1 -n 4280 -U usuarios.txt -P senhas.txt -M web-form -m FORM:"/login.php" -m FORM-DATA:"post?username=&password=&Login=Login" -m DENY-SIGNAL:"Login failed" -t 6
```

Mesmo com o comando correto, o Medusa marcou todas as combinações como `[SUCCESS]` (**falso positivo**). Isso ocorreu porque o `POST /login.php` no DVWA responde com **redirecionamento `302`** e exige um **`user_token` válido** por sessão. Como a resposta HTTP imediata não continha o texto literal `"Login failed"`, o parâmetro `DENY-SIGNAL` não disparou.

Essa observação prática demonstra por que **tokens anti-CSRF por requisição** e validações de sessão dificultam ataques automatizados simples de força bruta em formulários web.

![Falso positivo no módulo web-form devido a redirecionamento e token CSRF](./imgs/17-medusa-web-form-falso-positivo-csrf.png)

---

## Medidas de Mitigação e Defesa

Com base nos cenários testados, as principais recomendações para proteger ambientes reais contra ataques de força bruta e *password spraying* são:

1. **Políticas de Senhas Fortes e Eliminação de Credenciais Padrão**
   - Alterar imediatamente credenciais padrão de fábrica/laboratório (como `msfadmin`/`msfadmin` ou `admin`/`admin`).
   - Adotar senhas longas e únicas (ou *passphrases*), evitando palavras comuns presentes em wordlists públicas.

2. **Bloqueio de Tentativas, *Rate Limiting* e Ferramentas como Fail2ban**
   - Limitar a taxa de requisições e tentativas de login por IP e por conta, aplicando atrasos progressivos (*exponential backoff*) ou bloqueio temporário.
   - Utilizar mecanismos como **Fail2ban** para banir automaticamente IPs com múltiplas falhas de autenticação em serviços como FTP, SSH e aplicações Web.

3. **Autenticação Multifator (MFA)**
   - Exigir **MFA** (aplicativo autenticador ou chaves físicas FIDO2/WebAuthn) impede que o invasor obtenha acesso mesmo que descubra a senha em um ataque de *brute force* ou *password spraying*.

4. **Hardening de Serviços (FTP, SMB e Web)**
   - **FTP:** substituir FTP em texto claro por **SFTP/FTPS** e restringir usuários autorizados.
   - **SMB:** desabilitar acesso anônimo em compartilhamentos (`guest ok = no`), remover compartilhamentos desnecessários, desativar SMBv1 e restringir portas `139`/`445` por firewall/segmentação de rede.
   - **Aplicações Web:** manter **tokens anti-CSRF** válidos em formulários de autenticação, usar **CAPTCHA** após falhas consecutivas e aplicar cabeçalhos/cookies seguros (`HttpOnly`, `SameSite`).

5. **Monitoramento, Auditoria e Logs**
   - Centralizar logs de autenticação (SIEM / alertas) para detectar rapidamente picos de falhas (`331`/`530` no FTP, falhas NTLM no SMB ou múltiplas requisições `POST` em páginas de login).

---

## Recursos Úteis e Referências

- [Kali Linux – Site Oficial](https://www.kali.org/)
- [Medusa – Documentação Oficial](http://www.foofus.net/jmk/medusa/medusa.html)
- [Nmap – Manual Oficial](https://nmap.org/book/)
- [DVWA – Damn Vulnerable Web Application](http://www.dvwa.co.uk/)
- [GitHub Quick Start (DIO)](https://github.com/digitalinnovationone/github-quickstart)
- [GitBook: Formação GitHub Certification](https://aline-antunes.gitbook.io/formacao-fundamentos-github)
- [Documentação do GitHub](https://docs.github.com/)
- [GitHub Markdown](https://docs.github.com/pt/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
