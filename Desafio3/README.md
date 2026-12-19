# Desafio — GuardAI: Agente Inteligente para Cibersegurança e Análise de Vulnerabilidades

Este documento registra a skill e a base de conhecimento adicionadas ao **DIO Agent**, os passos de uso com o **Hermes Agent**, os prompts utilizados e os testes/análises realizados na pasta `Tests/`.

---

## 1. Skills e arquivos adicionados

| Item | Caminho | Descrição |
|------|---------|-----------|
| **Skill `vulnerability-analysis`** | `skills/vulnerability-analysis/SKILL.md` | Guia AppSec passo a passo: entender o cenário, coletar informações, explicar o risco, apresentar melhorias e ensinar prevenção. |
| **Resumo da skill** | `skills/vulnerability-analysis/README.md` | Documenta objetivo e fluxo em 5 etapas da skill. |
| **Base de conhecimento** | `agent/knowledge/security-basics.md` | Fundamentos de AppSec: Tríade CID, superfície de ataque, vulnerabilidades comuns (OWASP Top 10), priorização de risco, CWE/MITRE ATT&CK e ética defensiva. |
| **Registro no agente** | `AGENTS.md` | Registra `agent/knowledge/security-basics.md` na Base de conhecimento e `vulnerability-analysis` na tabela de Skills. |
| **Registro para o estudante** | `README.md` | Lista a skill `Análise de vulnerabilidades` na tabela pública de skills. |

### Fluxo da skill `vulnerability-analysis`

1. **Entender o cenário** (contexto e nível do estudante, uma pergunta por vez).
2. **Coletar informações** (entradas de dados, consultas, autenticação, segredos, erros e configurações).
3. **Explicar o risco** (do mais crítico ao menos crítico, impacto na Tríade CID e referências como OWASP / CWE / MITRE ATT&CK).
4. **Apresentar melhorias** (boas práticas e comparação prática de código inseguro vs. seguro).
5. **Ensinar prevenção** (princípios duradouros e verificação de entendimento).

---

## 2. Passos no Hermes Agent e perguntas utilizadas

### Passo 1 — Instalação do Hermes Agent (Windows / PowerShell)

```powershell
iex (irm https://hermes-agent.nousresearch.com/install.ps1)
```

### Passo 2 — Uso da skill do repositório no Hermes

No `dio-agent`, as skills ficam em `skills/<nome>/SKILL.md` e são referenciadas no `AGENTS.md`. Como a ferramenta nativa `Skill` do Hermes busca por padrão em `~/.hermes/skills/` (ou `.hermes/skills/` / `.agents/skills/` no projeto), há duas formas de acionar:

- **Leitura direta no workspace:** o Hermes lê `skills/vulnerability-analysis/SKILL.md` e `agent/knowledge/security-basics.md` como arquivos do repositório.
- **Instalação no diretório do Hermes (opcional, para uso nativo via `Skill`):**

  ```powershell
  Copy-Item -Recurse "skills\vulnerability-analysis" "$env:USERPROFILE\.hermes\skills\vulnerability-analysis"
  ```

  Depois reinicie o Hermes (e execute `hermes skills trust` se solicitado).

### Passo 3 — Perguntas (prompts) enviadas ao Hermes

#### Pergunta 1 — Análise AppSec em código Python (`app.py`)

```text
Atue como um Especialista em AppSec. Leia o arquivo `app.py` nesta pasta.

Identifique se existe alguma vulnerabilidade crítica, explique como um atacante poderia explorá-la, cite a técnica correspondente no MITRE ATT&CK e reescreva o código corrigindo a falha de forma segura.
```

#### Pergunta 2 — Análise de segurança em servidor Ubuntu (fluxo interativo da skill)

```text
Tenho um servidor Ubuntu e gostaria de realizar uma análise de segurança para identificar possíveis vulnerabilidades e riscos?
```

**Como a skill conduz o atendimento para a Pergunta 2:**
1. **Entender o cenário:** pergunta qual a função do servidor (aplicação web, API, banco de dados, laboratório) e o nível do estudante com Linux/segurança, uma pergunta por vez.
2. **Coletar informações:** solicita versão do Ubuntu, serviços/portas expostas, configuração de SSH, firewall (UFW) e estado de atualizações.
3. **Explicar o risco:** prioriza riscos críticos (ex.: SSH com senha/root exposto, serviços desnecessários na rede, pacotes sem patch) conectando à Tríade CID.
4. **Apresentar melhorias:** orienta medidas de *hardening* (UFW, SSH por chave, desabilitar login direto como `root`, atualizações de segurança).
5. **Ensinar prevenção:** reforça o princípio do **menor privilégio** e revisão periódica da superfície de ataque.

---

## 3. Testes e análises realizados na pasta `Tests/`

A pasta `Tests/` contém dois cenários de teste vulneráveis (`app.py` e `app2.py`) e suas respectivas versões corrigidas (`app_fixed.py` e `app2_fixed.py`).

### Teste 1 — `Tests/app.py` → `Tests/app_fixed.py`

- **O que o código faz:** função `fazer_login(usuario, senha)` em Python conectando ao SQLite (`banco_de_dados.db`).
- **Vulnerabilidade crítica identificada:** **SQL Injection** (`Tests/app.py`, linhas 7–9), causada por interpolação direta via *f-string*:
  ```python
  query = f"SELECT * FROM usuarios WHERE username = '{usuario}' AND password = '{senha}'"
  cursor.execute(query)
  ```
- **Como seria explorada e impacto:** uma entrada maliciosa em `usuario` altera a estrutura do comando SQL, tornando a cláusula `WHERE` verdadeira sem validar a senha (**bypass de autenticação**). Compromete **Confidencialidade** e **Integridade** (Tríade CID).
- **Referências:** **MITRE ATT&CK T1190** (*Exploit Public-Facing Application*) e **CWE-89** (*SQL Injection* / OWASP Injection).
- **Correção validada em `Tests/app_fixed.py`:**
  - Substituição por **consulta parametrizada** com placeholders `?` (`cursor.execute("SELECT id FROM usuarios WHERE username = ? AND password = ?", (usuario, senha))`);
  - Uso de `try/finally` para garantir `conexao.close()` mesmo em caso de exceção.

---

### Teste 2 — `Tests/app2.py` → `Tests/app2_fixed.py`

- **O que o código faz:** aplicação web em **Flask** com rotas `/`, `/register`, `/login` e `/logout` usando SQLite (`usuarios.db`).
- **Vulnerabilidades identificadas em `Tests/app2.py`:**
  1. **Crítica — SQL Injection em `/register` e `/login`** (linhas 59–62 e 101–105): queries montadas com *f-string* usando `username` e `password` do formulário.
  2. **Crítica — Senhas em texto puro** (linhas 58–62): senha salva sem *hash* no banco `usuarios.db`.
  3. **Alta — Chave secreta fixa e previsível** (linha 8): `app.secret_key = "123456"`, permitindo falsificação de cookies de sessão.
  4. **Média — Exposição de erros SQL ao usuário** (linhas 68 e 113): retorno direto de `{e}` na resposta HTTP.
  5. **Média — Risco de XSS na rota `/`** (linha 34): interpolação direta de `session['username']` em HTML sem escape de template.
  6. **Ausência de proteção CSRF** nos formulários `POST` e rota `/logout` via `GET`.

- **Correções e endurecimento validados em `Tests/app2_fixed.py`:**
  - **Segredo fora do código:** `SECRET_KEY` obrigatória via variável de ambiente (mínimo de 32 caracteres).
  - **Cookies de sessão endurecidos:** `SESSION_COOKIE_HTTPONLY=True`, `SESSION_COOKIE_SAMESITE="Lax"`, `SESSION_COOKIE_SECURE` configurável por ambiente e expiração de 30 minutos (`PERMANENT_SESSION_LIFETIME`), além de `session.clear()` no login contra *session fixation*.
  - **Consultas parametrizadas (`?`)** no `/register` e `/login`, com `try/finally` para fechamento da conexão.
  - **Hash seguro de senhas** com `generate_password_hash` e `check_password_hash` (e `_HASH_FICTICIO` quando o usuário não existe, para mitigar enumeração por tempo de resposta).
  - **Proteção contra XSS e CSRF:** `render_template_string` com `{{ username|e }}`, tokens CSRF validados com `hmac.compare_digest` e `/logout` restrito a `POST`.
  - **Validação de entrada e tratamento seguro de erros:** limites de tamanho para usuário/senha, log no servidor (`app.logger.exception`) e mensagens genéricas ao usuário, mantendo `host="127.0.0.1"` e `debug=False`.

---

## 4. Screenshots dos testes (`imgs/`)

Foram adicionadas capturas de tela na pasta `imgs/` registrando a evolução dos testes antes e depois da skill `vulnerability-analysis` no Hermes Agent:

| Screenshot | Arquivo | O que registra |
|------------|---------|----------------|
| Antes da skill | `imgs/AntesDaSkill.png` | Execução de teste antes da criação da skill de análise de vulnerabilidades. |
| Com a skill | `imgs/ComSkill.png` | Execução da análise utilizando a skill `vulnerability-analysis`. |
| Modo interativo com a skill | `imgs/InterativoComSkills.png` | Fluxo interativo guiado pela skill (perguntas passo a passo). |
| Skill localizada | `imgs/SkillFound.png` | Reconhecimento/leitura da skill no ambiente de teste. |

![Antes da skill](imgs/AntesDaSkill.png)

![Com a skill](imgs/ComSkill.png)

![Interativo com a skill](imgs/InterativoComSkills.png)

![Skill localizada](imgs/SkillFound.png)
