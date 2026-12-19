# Simulação Educacional de Ransomware em Python

> **Aviso Legal e de Segurança:** Este projeto tem fins **exclusivamente educacionais** (laboratório de estudo sobre criptografia simétrica com Python). **Execute apenas em ambiente controlado/isolado** (como esta pasta de testes ou uma máquina virtual), pois o script sobrescreve os arquivos encontrados no diretório atual.

---

## Estrutura do Projeto

- `ransonware.py` — Script que gera uma chave Fernet, criptografa os arquivos encontrados no diretório e cria o arquivo de aviso `LEIA ISSO.txt`.
- `descriptografar.py` — Script que lê a chave salva em `chave.key` e reverte a criptografia dos arquivos.
- `Text_Files/` — Pasta com arquivos de teste (`Usuarios.txt` e `senhas.txt`).
- `readme.md` — Documentação do projeto.

---

## Pré-requisitos

- **Python 3** instalado.
- Biblioteca **`cryptography`** (utilizada para criptografia simétrica via `Fernet`).

Para instalar a dependência:

```bash
pip install cryptography
```

---

## Como Rodar

1. **Abra o terminal na pasta do projeto** (`Desafio2/Ransonware`):

   ```bash
   cd Desafio2/Ransonware
   ```

2. **(Recomendado) Faça um backup** da pasta antes de testar, principalmente dos scripts e da pasta `Text_Files/`.

3. **Executar a criptografia (simulação):**

   ```bash
   python ransonware.py
   ```

   Ao executar:
   - Será gerado o arquivo `chave.key` no diretório atual.
   - Os arquivos encontrados serão sobrescritos com o conteúdo criptografado.
   - Será criado o arquivo `LEIA ISSO.txt` com a mensagem simulada.

4. **Executar a descriptografia (recuperação):**

   ```bash
   python descriptografar.py
   ```

   Ao executar:
   - O script carrega a chave do arquivo `chave.key`.
   - Percorre o diretório e restaura os arquivos criptografados para o conteúdo original.
   - Exibe no terminal `[SUCESSO]` ou `[ERRO]` para cada arquivo processado.

> **Arquivos protegidos automaticamente:** ambos os scripts ignoram a si mesmos (`os.path.basename(__file__)`), `ransonware.py`, `descriptografar.py`, `LEIA ISSO.txt`, `readme.md` e qualquer arquivo `.key`. Mesmo assim, mantenha sempre uma cópia de segurança antes de testar.

---

## Explicação dos Códigos

### 1. `ransonware.py`

O script utiliza a classe `Fernet` da biblioteca `cryptography.fernet`, que implementa criptografia simétrica autenticada (a mesma chave é usada para criptografar e descriptografar).

- **`gerar_chave()`**
  - Chama `Fernet.generate_key()` para gerar uma chave criptográfica aleatória segura.
  - Salva essa chave em modo binário (`"wb"`) no arquivo `chave.key`.

- **`carregar_chave()`**
  - Abre `chave.key` em modo de leitura binária (`"rb"`) e retorna os bytes da chave salva.

- **`criptografar_arquivo(arquivo, chave)`**
  - Instancia o objeto `Fernet(chave)`.
  - Lê todo o conteúdo do arquivo alvo em modo binário (`"rb"`).
  - Criptografa os bytes com `f.encrypt(dados)`.
  - Sobrescreve o mesmo arquivo em modo `"wb"` com os dados criptografados.

- **`encontrar_arquivos(diretorio)`**
  - Percorre recursivamente o diretório informado usando `os.walk(diretorio)`.
  - Ignora o próprio arquivo em execução (`os.path.basename(__file__)`), além de `"ransonware.py"`, `"ransomware.py"`, `"descriptografar.py"`, `"LEIA ISSO.txt"`, `"readme.md"` e arquivos terminados em `.key`.
  - Retorna uma lista com os caminhos completos dos arquivos encontrados.

- **`criar_mensagem_resgate()`**
  - Cria/sobrescreve o arquivo `LEIA ISSO.txt` contendo uma mensagem fictícia simulando o pedido de resgate.

- **Execução principal (`main()`)**
  - `main()` gera a chave, carrega a chave, lista os arquivos a partir de `"."` (diretório atual), chama `criptografar_arquivo` para cada um, cria `LEIA ISSO.txt` e imprime a mensagem de conclusão.

---

### 2. `descriptografar.py`

O script reverte o processo feito pelo `ransonware.py`, desde que o arquivo `chave.key` esteja presente no mesmo diretório.

- **`carregar_chave()`**
  - Abre e retorna o conteúdo binário de `chave.key`.

- **`descriptografar_arquivo(arquivo, chave)`**
  - Instancia `Fernet(chave)`.
  - Lê os bytes criptografados do arquivo (`"rb"`).
  - Reverte a criptografia utilizando `f.decrypt(dados_criptografados)`.
  - Sobrescreve o arquivo (`"wb"`) com os dados originais restaurados.

- **`encontrar_arquivos(diretorio)`**
  - Percorre recursivamente `diretorio` com `os.walk(diretorio)`.
  - Filtra arquivos ignorando o próprio arquivo em execução (`os.path.basename(__file__)`), `"ransonware.py"`, `"ransomware.py"`, `"descriptografar.py"`, `"LEIA ISSO.txt"`, `"readme.md"` e arquivos `.key`.
  - Retorna a lista de caminhos a serem processados.

- **`main()`**
  - Tenta carregar a chave (`chave.key`) e buscar os arquivos em `"."`.
  - Para cada arquivo, tenta descriptografar dentro de um bloco `try/except Exception`:
    - Se der certo, imprime `[SUCESSO] Arquivo recuperado: <caminho>`.
    - Se falhar (por exemplo, um arquivo que não estava criptografado com aquela chave), imprime `[ERRO] Falha ao abrir <caminho>: <motivo>` e continua para o próximo arquivo.
  - Caso `chave.key` não exista, captura `FileNotFoundError` e exibe a mensagem `ERRO FATAL: O arquivo 'chave.key' não foi encontrado.`.


---

## Reflexão: Estratégias de Defesa e Prevenção contra Ransomware

Ao observar o funcionamento prático deste laboratório, fica evidente como um ransomware depende de acesso ao sistema de arquivos para enumerar diretórios, ler o conteúdo original e sobrescrevê-lo com dados criptografados. Cada etapa dessa cadeia pode ser bloqueada ou mitigada com defesa em profundidade:

1. **Backups Offline e Imutáveis (Regra 3-2-1)**
   - Como visto em `ransonware.py`, a criptografia sobrescreve diretamente os arquivos no disco usando uma chave gerada na hora. Em ataques reais, essa chave não fica disponível localmente (`chave.key`), sendo enviada ao atacante ou protegida por criptografia assimétrica.
   - Manter **3 cópias** dos dados, em **2 mídias distintas**, sendo pelo menos **1 cópia offline ou imutável** (sem acesso de escrita pela estação infectada), elimina o poder de extorsão do ransomware. É fundamental também proteger cópias de sombra (*Volume Shadow Copies*) e testar a restauração periodicamente.

2. **Princípio do Menor Privilégio e Proteção de Pastas**
   - O script só consegue criptografar arquivos e pastas onde o usuário atual possui permissão de escrita (`"wb"`).
   - Evitar o uso contínuo de contas administrativas, restringir permissões em compartilhamentos de rede e habilitar recursos como **Acesso a Pastas Controlado** (no Windows Defender) impedem que processos não autorizados modifiquem arquivos do usuário.

3. **Detecção Comportamental de Criptografia em Massa (EDR / Antivírus)**
   - Ransomwares costumam apresentar um padrão característico de I/O: varredura recursiva rápida (`os.walk`), abertura sequencial de vários arquivos e sobrescrita com dados de alta entropia (conteúdo criptografado).
   - Soluções modernas de **EDR** (*Endpoint Detection and Response*) monitoram esse comportamento em tempo real e conseguem encerrar o processo suspeito ou bloquear acessos antes que todo o volume seja comprometido.

4. **Bloqueio de Vetores de Entrada e Atualizações (*Patch Management*)**
   - A infecção inicial normalmente ocorre por *phishing*, anexos/links maliciosos, credenciais vazadas em acesso remoto ou exploração de vulnerabilidades conhecidas.
   - Aplicar atualizações de segurança regularmente, exigir **autenticação multifator (MFA)** (especialmente em VPN e RDP) e bloquear execução de scripts/macros não confiáveis reduzem drasticamente a chance de o ransomware ser executado.

5. **Segmentação de Rede e Contenção Rápida**
   - Em ambientes corporativos, o ransomware busca se espalhar pela rede (por exemplo, via SMB ou RDP) para criptografar servidores e compartilhamentos inteiros.
   - Segmentar a rede e limitar acessos laterais contém o incidente a um único dispositivo. Caso ocorra uma suspeita de infecção, a ação imediata deve ser **isolar a máquina da rede**, preservar evidências, identificar a origem e restaurar os dados a partir de backups íntegros — nunca confiando no pagamento do resgate como garantia de recuperação.
