# Fundamentos de Segurança e Análise de Vulnerabilidades

Base de conhecimento para o DIO Agent apoiar estudantes na compreensão de segurança de aplicações (AppSec), identificação de riscos e adoção de boas práticas de código seguro.

## O que é segurança de aplicações (AppSec)

Segurança de aplicações é o conjunto de práticas usadas para proteger softwares contra falhas que possam expor dados, alterar informações sem permissão ou tirar um sistema do ar. Para quem está aprendendo a programar, pensar em segurança desde os primeiros projetos evita vícios difíceis de corrigir depois.

## A Tríade CID (CIA Triad)

Toda análise de impacto em segurança responde a uma pergunta simples: **o que essa falha compromete?** A resposta geralmente cai em um ou mais dos três pilares abaixo:

- **Confidencialidade:** garantir que só pessoas autorizadas vejam a informação (ex.: impedir que terceiros leiam senhas ou dados de outros usuários).
- **Integridade:** garantir que os dados não sejam alterados ou apagados sem permissão (ex.: impedir que alguém mude o saldo de uma conta ou altere registros no banco).
- **Disponibilidade:** garantir que o sistema continue funcionando quando os usuários precisarem (ex.: evitar que requisições maliciosas travem o servidor ou derrubem o banco).

## Conceitos essenciais

- **Superfície de ataque:** todos os pontos por onde alguém de fora consegue interagir com a aplicação (formulários, parâmetros de URL, cabeçalhos HTTP, uploads de arquivos, endpoints de API).
- **Vulnerabilidade:** uma fraqueza no código, na configuração ou na arquitetura que abre margem para uso indevido.
- **Ameaça:** qualquer agente ou evento capaz de explorar uma vulnerabilidade.
- **Risco:** a combinação entre a **probabilidade** de uma falha ser explorada e o **impacto** que ela causaria ao sistema ou aos usuários.

## Vulnerabilidades mais comuns

Ao revisar código de estudantes, APIs e projetos web, estas são as falhas que aparecem com mais frequência (alinhadas ao **OWASP Top 10**):

| Vulnerabilidade | Como acontece no código | Risco principal | Como prevenir |
|-----------------|-------------------------|-----------------|---------------|
| **Injeção (ex.: SQL Injection)** | Concatenar entrada do usuário direto em comandos SQL ou comandos de sistema | Leitura, alteração ou exclusão de dados do banco; bypass de login | Usar consultas parametrizadas (*prepared statements*) ou ORM corretamente |
| **Autenticação e sessão frágeis** | Guardar senhas em texto puro, usar chave secreta previsível/fixa ou não invalidar sessões | Roubo de contas e falsificação de sessão | Aplicar *hash* forte com *salt* (ex.: bcrypt, Argon2) e usar segredos aleatórios em variáveis de ambiente |
| **Exposição de segredos e erros** | Subir senhas ou chaves de API para o Git; exibir erros internos (stack trace, erro SQL) na resposta | Vazamento de credenciais e descoberta da estrutura interna do sistema | Guardar segredos em variáveis de ambiente (`.env` no `.gitignore`) e mostrar mensagens genéricas ao usuário |
| **XSS (Cross-Site Scripting)** | Exibir texto vindo do usuário direto no HTML sem escapar caracteres especiais | Execução de scripts maliciosos no navegador de outros usuários | Escapar saídas no template e usar políticas como CSP (*Content Security Policy*) |
| **Quebra de controle de acesso** | Confiar só em validação no front-end ou não checar se o usuário logado é dono do recurso | Acesso ou edição de dados de outros usuários (ex.: IDOR) | Validar autorização sempre no servidor, a cada requisição |
| **Configuração insegura** | Deixar `debug=True` em produção, permissões amplas demais ou dependências desatualizadas | Exposição de ferramentas internas e falhas já conhecidas | Usar configurações seguras por padrão, menor privilégio e manter dependências atualizadas |

## Como priorizar o que corrigir primeiro

Nem toda falha tem o mesmo peso. Ao analisar um projeto, ajude o estudante a priorizar:

1. **Crítico / Alto:** falhas que permitem acesso não autorizado, execução de comandos/SQL, vazamento de senhas ou chaves reais.
2. **Médio:** falhas que dependem de condições específicas ou aumentam a superfície de ataque (ex.: exibição de erros técnicos detalhados, ausência de limites de tentativas de login).
3. **Baixo / Melhoria:** boas práticas preventivas e endurecimento (*hardening*) que reduzem riscos futuros.

## Frameworks de referência (para aprofundamento)

Quando o estudante já domina o básico e quer vocabulário de mercado, vale apresentar de forma breve:

- **OWASP Top 10:** lista de referência mundial com os riscos mais críticos em aplicações web.
- **CWE (*Common Weakness Enumeration*):** catálogo padronizado de tipos de fraquezas em software.
- **MITRE ATT&CK:** base de conhecimento que descreve táticas e técnicas usadas em ataques reais (útil para conectar uma falha de código ao comportamento de um atacante).

## Princípios de prevenção para levar para todo projeto

- **Nunca confie na entrada do usuário:** valide tipo, formato e tamanho sempre no back-end.
- **Menor privilégio:** dê ao código, ao banco e aos usuários apenas as permissões mínimas necessárias.
- **Defesa em profundidade:** não dependa de uma única trava; combine validação de entrada, consultas parametrizadas, hash de senhas e verificação de acesso.
- **Segredos fora do código:** chaves, tokens e senhas pertencem a variáveis de ambiente ou cofres de segredos, nunca ao código-fonte.

## Ética e uso responsável

Todo conteúdo de segurança no DIO Agent tem propósito **educacional e defensivo**: capacitar o estudante a entender riscos, proteger os próprios projetos e praticar em laboratórios ou ambientes autorizados. Nunca incentive ou oriente testes ou explorações contra sistemas de terceiros sem autorização explícita.
