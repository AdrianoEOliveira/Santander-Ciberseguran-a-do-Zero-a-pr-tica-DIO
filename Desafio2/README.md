# Desafio 2 — Simulação Educacional de Malwares em Python (Ransomware e Keylogger)

> **Aviso Legal e de Segurança:** Todo o conteúdo deste repositório tem finalidade **100% educacional**, desenvolvido em ambiente isolado e controlado para estudo de cibersegurança defensiva. Nunca execute scripts de criptografia ou captura de teclado fora de pastas/máquinas de teste dedicadas e sem autorização explícita.

---


## Sobre o Desafio

Este projeto documenta a prática do **Desafio 2 – Simulando um Malware de Captura de Dados Simples em Python e Aprendendo a se Proteger**, cujo objetivo é compreender na prática como funcionam dois tipos clássicos de ameaças digitais — **Ransomware** e **Keylogger** — utilizando Python em um ambiente seguro, para então analisar **como detectar, mitigar e se defender** desses ataques no mundo real.

### Objetivos de Aprendizagem
- Compreender o funcionamento prático de **Ransomware** (criptografia simétrica de arquivos e nota de resgate) e **Keylogger** (captura de entrada e exfiltração).
- Identificar como malwares exploram permissões do sistema, redes sem segmentação e falhas humanas (*phishing* e engenharia social).
- Implementar e testar cenários controlados em Python usando arquivos fictícios de teste.
- Refletir sobre estratégias de **defesa em profundidade**: antivírus/EDR, firewall, *sandboxing*, backups, menor privilégio e conscientização do usuário.
- Estruturar e documentar os experimentos para portfólio técnico no GitHub.

---

## Estrutura do Projeto

```text
Desafio2/
├── README.md                      # Documentação global do desafio (este arquivo)
├── imgs/                          # Capturas de tela dos testes realizados
│   ├── ArquivoRoubado.png         # Arquivos de teste criptografados pelo ransonware.py
│   ├── ArrquivoRecuperado.png     # Arquivos restaurados pelo descriptografar.py
│   └── KeyloggerFuncionando.png   # Captura em tempo real registrada no log.txt
├── Ransonware/
│   ├── ransonware.py              # Script de criptografia simétrica (Fernet) + nota de resgate
│   ├── descriptografar.py         # Script de recuperação dos arquivos usando chave.key
│   ├── readme.md                  # Documentação detalhada e defesa específica do módulo Ransomware
│   ├── LEIA ISSO.txt              # Mensagem simulada gerada durante o teste
│   ├── chave.key                  # Chave simétrica gerada no teste (ambiente controlado)
│   └── Text_Files/
│       ├── Usuarios.txt           # Arquivo fictício de teste
│       └── senhas.txt             # Arquivo fictício de teste
└── Keylogger/
    ├── keylogger.py               # Captura de teclas com registro local em log.txt
    ├── Keylogger-email.py         # Captura em memória com envio periódico via SMTP (60s)
    ├── log.txt                    # Registro gerado durante o teste local
    ├── test.txt                   # Arquivo auxiliar usado durante o teste de digitação
    └── readme.md                  # Documentação detalhada e defesa específica do módulo Keylogger
```

---

## Pré-requisitos

- **Python 3** instalado.
- Dependências externas utilizadas nos dois módulos:

```bash
pip install cryptography pynput
```

*(Os módulos `os`, `smtplib`, `email.mime.text` e `threading` fazem parte da biblioteca padrão do Python.)*

---

## Resumo dos Módulos Implementados

### 1. Ransomware Simulado (`Ransonware/`)
- **Como funciona:** utiliza `cryptography.fernet` (`Fernet`) para gerar uma chave simétrica (`chave.key`), percorrer recursivamente a pasta com `os.walk(".")`, criptografar os arquivos alvo em `Text_Files/` e gerar o aviso `LEIA ISSO.txt`.
- **Proteção no laboratório:** a função `encontrar_arquivos` ignora o próprio script (`os.path.basename(__file__)`), `ransonware.py`, `ransomware.py`, `descriptografar.py`, `LEIA ISSO.txt`, `readme.md` e arquivos `.key`, evitando que os scripts ou a documentação sejam criptografados acidentalmente.
- **Recuperação:** `descriptografar.py` carrega `chave.key` e executa `f.decrypt(...)` sobre os arquivos criptografados, registrando `[SUCESSO]` ou `[ERRO]` para cada item.
- **Documentação completa e guia de execução:** acesse [Ransonware/readme.md](./Ransonware/readme.md).

```bash
cd Ransonware
python ransonware.py
python descriptografar.py
```

---

### 2. Keylogger Simulado (`Keylogger/`)
- **Captura local (`keylogger.py`):** utiliza `pynput.keyboard.Listener` para escutar pressionamentos de tecla em nível de usuário (`on_press`), filtrando modificadores (`IGNORARE_KEYS`), formatando teclas especiais (`space`, `enter`, `tab`, `backspace`, `esc`) e gravando o resultado em `log.txt`.
- **Envio por e-mail (`Keylogger-email.py`):** acumula as teclas em memória na variável `log` e utiliza `threading.Timer` para disparar `enviar_email()` a cada 60 segundos via `smtplib.SMTP('smtp.gmail.com', 587)` com `starttls()`.
- **Documentação completa e guia de execução:** acesse [Keylogger/readme.md](./Keylogger/readme.md).

```bash
cd Keylogger
python keylogger.py
# ou (após configurar credenciais de teste)
python Keylogger-email.py
```

---

## Evidências dos Testes (`imgs/`)

As capturas de tela registradas durante a execução controlada dos experimentos estão organizadas na pasta [`imgs/`](./imgs/):

### 1. Ransomware — Arquivos Criptografados (`ArquivoRoubado.png`)
Execução de `python ransonware.py`, exibindo os arquivos fictícios `Usuarios.txt` e `senhas.txt` criptografados com `Fernet`:

![Arquivos criptografados pelo ransomware simulado](./imgs/ArquivoRoubado.png)

### 2. Ransomware — Arquivos Recuperados (`ArrquivoRecuperado.png`)
Execução de `python .\descriptografar.py`, restaurando o conteúdo original de `Usuarios.txt` e `senhas.txt` com `chave.key`:

![Arquivos restaurados após descriptografia](./imgs/ArrquivoRecuperado.png)

### 3. Keylogger — Captura em Execução (`KeyloggerFuncionando.png`)
Execução de `python .\keylogger.py`, mostrando o registro em tempo real das teclas digitadas em `test.txt` dentro de `log.txt` (incluindo teclas especiais como `[TAB]`, `[BACKSPACE]` e setas):

![Keylogger capturando digitação em tempo real no log.txt](./imgs/KeyloggerFuncionando.png)

---

## Reflexão: Estratégias de Defesa e Prevenção contra Malwares

Analisar ambos os experimentos em conjunto mostra que, embora tenham objetivos diferentes (sequestro de disponibilidade no **Ransomware** e violação de confidencialidade no **Keylogger**), ambos dependem de etapas semelhantes: **entrada no sistema**, **execução com privilégios suficientes**, **ação sobre arquivos/eventos do sistema** e **comunicação ou impacto persistente**.

A proteção eficaz exige **defesa em profundidade**:

### 1. Antivírus e EDR (Detecção Comportamental)
- Assinaturas estáticas não bastam contra scripts modificados ou variantes desconhecidas.
- Soluções modernas de **EDR** (*Endpoint Detection and Response*) monitoram comportamentos suspeitos em tempo real:
  - **Contra Ransomware:** detectam varredura recursiva rápida de diretórios (`os.walk`), leitura seguida de sobrescrita em massa e aumento súbito de entropia nos arquivos.
  - **Contra Keylogger:** identificam processos não confiáveis registrando *hooks* globais de teclado no sistema operacional (como `SetWindowsHookEx` no Windows).

### 2. Firewall, Segmentação de Rede e *Egress Filtering*
- **Segmentação e bloqueio de movimento lateral:** restringir portas como **SMB** e **RDP** impede que um ransomware em uma estação comprometida se propague para servidores e outros dispositivos da rede.
- **Filtragem de saída (*Egress Filtering*):** bloquear conexões SMTP diretas (`25`, `465`, `587`) a partir de estações comuns e monitorar conexões periódicas anômalas (*beaconing*, como envios a cada 60 segundos) dificulta a exfiltração de dados por keyloggers.

### 3. *Sandboxing*, Menor Privilégio e *Allowlisting*
- **Sandboxing:** executar arquivos desconhecidos, anexos suspeitos ou scripts de teste em ambientes isolados (máquinas virtuais, containers ou *sandboxes* de análise) evita qualquer impacto ao sistema hospedeiro.
- **Menor privilégio e controle de aplicações:** usuários não devem operar no dia a dia com privilégios administrativos. Políticas como **AppLocker**, **WDAC** e **Acesso a Pastas Controlado** impedem que processos não autorizados executem scripts ou sobrescrevam pastas críticas.

### 4. Backups 3-2-1, MFA e Gerenciadores de Senhas
- **Contra Ransomware (Backups 3-2-1):** manter **3 cópias** dos dados em **2 mídias distintas**, com pelo menos **1 cópia offline ou imutável** (inacessível pela máquina infectada), elimina o poder de extorsão e garante recuperação sem depender da chave do atacante.
- **Contra Keylogger (MFA e *Autofill*):** a exigência de **autenticação multifator (MFA)** (especialmente chaves FIDO2/WebAuthn ou *passkeys*) e o uso de preenchimento automático em gerenciadores de senhas reduzem drasticamente o impacto da captura de digitação.

### 5. Conscientização do Usuário e Resposta a Incidentes
- **Fator humano:** grande parte das infecções começa por *phishing*, engenharia social, downloads não verificados ou macros maliciosas. Treinamento contínuo, filtragem de e-mail/DNS e atualizações frequentes (*patch management*) fecham os principais vetores de entrada.
- **Resposta a incidentes e higiene de segredos:** ao detectar suspeita de infecção, deve-se **isolar o host da rede**, preservar evidências para análise, **revogar sessões e rotacionar credenciais** a partir de um dispositivo limpo e restaurar a partir de backups validados. Em desenvolvimento, nunca versionar senhas ou chaves em texto claro no código-fonte.

---

