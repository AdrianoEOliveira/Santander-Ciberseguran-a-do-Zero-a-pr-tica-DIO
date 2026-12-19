# Simulação Educacional de Keylogger em Python

> **Aviso Legal e de Segurança:** Este projeto tem fins **exclusivamente educacionais** (laboratório de estudo sobre captura de eventos de teclado e exfiltração simulada em Python). **Execute apenas em ambiente controlado/isolado** e nunca utilize contra terceiros ou em máquinas de produção sem autorização explícita.

---

## Estrutura do Projeto

- `keylogger.py` — Captura as teclas pressionadas globalmente e registra em um arquivo local (`log.txt`).
- `Keylogger-email.py` — Captura as teclas em memória e envia periodicamente o conteúdo via SMTP (e-mail) a cada 60 segundos.
- `readme.md` — Documentação do projeto.

---

## Pré-requisitos

- **Python 3** instalado.
- Biblioteca **`pynput`** (responsável por escutar eventos do teclado em nível de usuário).

Para instalar a dependência:

```bash
pip install pynput
```

*(As bibliotecas `smtplib`, `email.mime.text` e `threading` utilizadas em `Keylogger-email.py` já fazem parte da biblioteca padrão do Python.)*

---

## Como Rodar

1. **Abra o terminal na pasta do projeto** (`Desafio2/Keylogger`):

   ```bash
   cd Desafio2/Keylogger
   ```

2. **Para testar o registro local em arquivo (`keylogger.py`):**

   ```bash
   python keylogger.py
   ```

   - O script ficará em execução em segundo plano no terminal capturando as teclas digitadas e gravando em `log.txt` na mesma pasta.
   - Para encerrar o teste, pressione **`Ctrl+C`** no terminal (ou feche o processo).

3. **Para testar o envio periódico por e-mail (`Keylogger-email.py`):**

   - Antes de executar em um ambiente de testes próprio, configure no código (ou via variáveis de ambiente, se preferir não expor credenciais no arquivo) os campos:
     - `EMAIL_ORIGEM`
     - `EMAIL_DESTINO`
     - `SENHA_EMAIL` *(no Gmail com verificação em duas etapas, é necessário gerar uma **Senha de App** em vez de usar a senha principal da conta).*
   - Execute:

   ```bash
   python Keylogger-email.py
   ```

   - A cada **60 segundos**, caso exista conteúdo capturado em `log`, o script tentará enviá-lo via `smtp.gmail.com` (porta `587` com STARTTLS).
   - Para encerrar o script completamente, interrompa o terminal/processo (como há um `threading.Timer` ativo em loop, fechar o terminal garante o encerramento das threads).

---

## Explicação dos Códigos

### 1. `keylogger.py` (Registro Local)

O script utiliza `pynput.keyboard.Listener` para interceptar eventos de pressionamento de tecla no sistema operacional e salvá-los no arquivo `log.txt`.

- **`IGNORARE_KEYS`**
  - Conjunto (`set`) com teclas modificadoras e de bloqueio (`shift`, `shift_r`, `ctrl`, `ctrl_l`, `ctrl_r`, `alt`, `alt_r`, `caps_lock`) que devem ser ignoradas para não poluir o registro.

- **`on_press(key)`**
  - Função *callback* chamada automaticamente toda vez que uma tecla é pressionada.
  - **Bloco `try`:** tenta acessar `key.char` (disponível para letras, números e símbolos) e grava o caractere no arquivo `log.txt` em modo *append* (`"a"`, `encoding="utf-8"`).
  - **Bloco `except AttributeError`:** teclas especiais pertencem ao enum `keyboard.Key` e não possuem o atributo `.char`. Nesse caso, o código trata:
    - `space` → espaço (`" "`)
    - `enter` → quebra de linha (`"\n"`)
    - `tab` → `"[TAB]"`
    - `backspace` → `"[BACKSPACE]"`
    - `esc` → `"[ESC]"`
    - Teclas presentes em `IGNORARE_KEYS` → ignoradas (`pass`)
    - Qualquer outra tecla especial → gravada entre colchetes (`f"[{key}]"`).

- **Execução do listener**
  - `with keyboard.Listener(on_press=on_press) as listener: listener.join()` inicia a escuta global do teclado e mantém o programa em execução contínua aguardando eventos.

---

### 2. `Keylogger-email.py` (Exfiltração Simulada por E-mail)

Esta variante mantém o histórico capturado em memória (variável global `log`) e agenda envios periódicos via SMTP usando `threading.Timer`.

- **Configurações e estado global**
  - `log = ""` armazena os caracteres acumulados entre os intervalos de envio.
  - `EMAIL_ORIGEM`, `EMAIL_DESTINO` e `SENHA_EMAIL` definem remetente, destinatário e credencial para autenticação SMTP.

- **`enviar_email()`**
  - Agenda sua própria próxima execução após 60 segundos com `Timer(60, enviar_email).start()`.
  - Verifica `if log:` para evitar o envio de mensagens vazias.
  - Monta o corpo do e-mail com `MIMEText(log)`, assunto `'Dados capturados'`, remetente e destinatário.
  - Conecta em `smtp.gmail.com` na porta `587`, ativa criptografia de transporte com `server.starttls()`, autentica via `server.login(...)`, envia a mensagem com `server.send_message(msg)` e encerra a sessão com `server.quit()`.
  - Se o envio for bem-sucedido, limpa a variável `log = ""`. Caso ocorra erro de rede ou autenticação, captura a exceção em `except Exception as e` sem derrubar a captura de teclas.

- **`on_press(key)`**
  - Funciona de forma semelhante ao `keylogger.py`, porém concatena diretamente na string global `log` em vez de abrir e escrever em arquivo a cada tecla.
  - Trata `space`, `enter`, `tab`, `backspace` e `esc`, e ignora as demais teclas especiais (`else: pass`).

- **Inicialização**
  - Chama `enviar_email()` uma vez para iniciar o ciclo do temporizador de 60 segundos.
  - Inicia `keyboard.Listener(on_press=on_press)` e mantém a thread principal bloqueada em `listener.join()`.

---

## Reflexão: Estratégias de Defesa, Detecção e Prevenção contra Keyloggers

Este laboratório evidencia dois pilares centrais de um ataque de *keylogging*: a **captura silenciosa de entrada** (por meio de *hooks* de teclado no sistema operacional) e a **persistência ou exfiltração dos dados** (em disco local ou pela rede). Para proteger um ambiente contra esse tipo de ameaça, recomenda-se aplicar defesa em profundidade combinando prevenção, detecção e resposta:

### 1. Prevenção e Redução da Superfície de Ataque

- **Autenticação Multifator (MFA), *Passkeys* e Gerenciadores de Senhas**
  - Mesmo que um keylogger capture usuário e senha digitados, a exigência de **MFA** (especialmente chaves físicas FIDO2/WebAuthn ou *passkeys*) impede que credenciais capturadas garantam acesso por si sós.
  - O uso de **preenchimento automático** (*autofill*) em gerenciadores de senhas evita a digitação manual de senhas longas, reduzindo a janela de exposição à captura de teclas.
- **Menor Privilégio e Controle de Aplicações (*Allowlisting*)**
  - Restringir privilégios administrativos no uso diário e aplicar políticas como **AppLocker** ou **WDAC** (*Windows Defender Application Control*) impede que scripts não assinados ou executáveis desconhecidos sejam rodados por usuários comuns ou instalados em diretórios do sistema.
- **Prevenção no Vetor de Entrada e Gestão de Atualizações**
  - A maioria dos keyloggers entra por meio de *phishing*, anexos maliciosos, falsos instaladores ou extensões comprometidas.
  - Manter sistema operacional, navegador e dependências atualizados, aplicar filtragem de e-mail/DNS e bloquear macros/scripts de fontes externas evita que o código malicioso seja executado.
- **Proteção de Credenciais em Ambientes de Desenvolvimento**
  - Em projetos reais, segredos (como senhas SMTP ou tokens de API) jamais devem ficar em texto claro no código-fonte (`SENHA_EMAIL`). O padrão seguro é utilizar variáveis de ambiente ou cofres de segredos (*Secret Managers*), além de revisar repositórios para evitar vazamento acidental de credenciais.

### 2. Detecção e Sinais de Comprometimento (IoCs)

Defensores e equipes de SOC monitoram sinais característicos para identificar keyloggers antes que dados sensíveis continuem vazando:

- **Monitoramento de *Hooks* Globais (Antivírus / EDR / Sysmon)**
  - Bibliotecas como `pynput` utilizam APIs do sistema para interceptar eventos globais de teclado (como `SetWindowsHookEx` no Windows ou acesso a dispositivos de entrada no Linux/macOS).
  - Soluções de **EDR** e regras de telemetria (como **Sysmon**) detectam processos incomuns — por exemplo, interpretadores `python.exe` em segundo plano — registrando *hooks* de entrada ou acessando janelas de outros aplicativos.
- **Análise de Escrita em Disco e Mecanismos de Persistência**
  - Criação recorrente de arquivos de log ocultos ou em pastas temporárias (`AppData`, `Temp`, diretório atual) e entradas suspeitas de inicialização automática (chaves `Run` no Registro do Windows, Tarefas Agendadas ou serviços desconhecidos).
- **Monitoramento de Rede e *Egress Filtering* (Firewall de Saída)**
  - Conforme ilustrado em `Keylogger-email.py`, a exfiltração costuma gerar conexões periódicas de saída (neste exemplo, tráfego SMTP na porta `587` em intervalos fixos de 60 segundos).
  - Regras de firewall de saída (*egress filtering*) que bloqueiam conexões SMTP diretas (`25`, `465`, `587`) a partir de estações de trabalho — permitindo apenas servidores de correio autorizados — e alertas de *beaconing* (conexões periódicas) ajudam a conter e identificar o vazamento.

### 3. Resposta a Incidentes em Caso de Suspeita

Caso seja identificado um keylogger em uma máquina:

1. **Isolar o dispositivo da rede** imediatamente para interromper a exfiltração de novos dados.
2. **Preservar evidências antes de apagar** (listar processos ativos, conexões de rede e entradas de inicialização para identificar como o arquivo entrou e para onde enviava dados).
3. **Revogar sessões e rotacionar senhas** usadas na máquina afetada — utilizando **outro dispositivo limpo** — priorizando e-mail, bancos, VPNs e painéis administrativos.
4. **Remover persistências e validar a integridade do sistema** (varredura completa com antivírus/EDR ou reinstalação limpa do sistema em casos críticos).
