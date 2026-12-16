# Alquimia Lab: Documentação do Projeto

**Hub de P&D e formulação de perfumaria · Backend Django + Django REST Framework**

Guia de regras, arquitetura e construção. Não há código aqui, de propósito: a ideia é você decidir *como* implementar.

> Atualizado em 14/12/2026 · Backend em planejamento · Frontend (Vue) em fase futura

## Sumário

1. Visão do produto
2. Regras de negócio, estados e critérios de aceite
3. Modelo de dados
4. Arquitetura e princípios
5. Estrutura de pastas e responsabilidades
6. Como devem ser os arquivos-chave
7. Padrões de código (Clean Code, DDD, SOLID)
8. Variáveis de ambiente
9. Estrutura de rotas
10. Dados mockados
11. Estratégias de testes
12. Roteiro de construção, passo a passo
13. Decisões em aberto e inconsistências dos documentos originais

## 0. Como ler este documento

- Ele consolida os quatro documentos do projeto (visão geral, fluxo operacional, modelo de dados, contratos da API) e a estrutura revisada de pastas, ambiente e testes.
- **⭑** marca o que foi **proposto nesta revisão** para fechar lacunas dos documentos originais. O que não tem ⭑ vem deles.
- Códigos de erro seguem o contrato original (`MAIUSCULAS_COM_UNDERSCORE`). Valores de enumeração (`TOPO`, `DRAFT`, `ADMIN`…) são mantidos exatamente como no contrato.
- IFRA, CAS e demais valores dos mocks são **fictícios, para estudo**.

---

## 1. Visão do produto

### 1.1 Problema e objetivo

Desenvolver uma fragrância exige lidar com matérias-primas de fornecedores diversos, em estados físicos (sólido, líquido, gasoso), unidades (g, ml, gotas, psi) e nomenclaturas diferentes. O Alquimia Lab é um **hub de P&D** que:

1. **Ingere e padroniza** insumos: tudo vira massa em miligramas e o vocabulário olfativo é normalizado.
2. **Formula com segurança**: o perfumista combina insumos respeitando limites dermatológicos (IFRA) e faixas de concentração, com análise automática da pirâmide olfativa.
3. **Testa às cegas**: amostras anônimas são avaliadas por painelistas em janelas de 1h, 4h, 8h e 24h, com monitoramento de reações na pele.
4. **Formaliza produtos**: fórmulas aprovadas viram produtos comerciais.

### 1.2 Macroprocessos

| # | Etapa | Responsável | Entra | Sai |
|---|---|---|---|---|
| 1 | Ingestão e padronização | ADMIN | Dados brutos do fornecedor | Matéria-prima no catálogo, em mg, com vocabulário padrão |
| 2 | Formulação | PERFUMER | Catálogo | Fórmula fechada em 100%, validada, com análise de dominância |
| 3 | Teste cego | TESTER (e o sistema) | Amostra codificada | Avaliações por janela de tempo; alertas de segurança |
| 4 | Formalização | ADMIN | Fórmula + avaliações | Produto comercial |

### 1.3 Perfis

| Perfil | Foco | Pode | Não pode |
|---|---|---|---|
| `ADMIN` (Gerente de Suprimentos e Qualidade) | Governança, entrada de insumos, aprovação comercial | Ingerir matérias-primas, gerir fornecedores e usuários, auditar amostras bloqueadas, ver resumos, arquivar fórmulas, criar e gerir produtos | Criar ou editar fórmulas, avaliar amostras |
| `PERFUMER` (Perfumista) | Criar e refinar fórmulas | Consultar catálogo, criar/editar/versionar fórmulas, enviar para teste, acompanhar resultados das próprias fórmulas | Ingerir insumos, criar produtos, avaliar amostras |
| `TESTER` (Painelista) | Avaliação sensorial imparcial | Consultar amostra pelo código cego, avaliar, ver o próprio histórico | Ver composição, nome da fórmula, catálogo, produtos |

### 1.4 Escopo

**Dentro (MVP backend):** autenticação JWT; fornecedores e ingestão com motor de normalização; catálogo com filtros; fórmulas com versionamento e análise de dominância; amostras cegas e avaliações; gatilho de segurança; resumo de avaliações; produtos; seeds e dados mockados; testes; Docker e execução local.

**Fora (por ora):** frontend; autocadastro de usuários; ingestão por arquivo CSV/XML (o MVP aceita só o payload JSON); notificações por e-mail; consumo de estoque; integração real com bases IFRA; edição/exclusão de matérias-primas.

### 1.5 Glossário

| Termo | Significado |
|---|---|
| IFRA | Normas de segurança que limitam o percentual de cada insumo na fórmula final |
| CAS | Registro químico internacional; identifica a mesma substância em fornecedores diferentes |
| Pirâmide olfativa | Volatilidade: `TOPO` (saída), `CORACAO` (corpo), `FUNDO` (base) |
| Dominância olfativa | Distribuição da pirâmide e família predominante calculadas a partir da fórmula |
| Código cego | Identificador do frasco que não revela a fórmula |
| Janela de avaliação | Momento da avaliação após a aplicação: 1, 4, 8 ou 24 horas |
| Concentração | Categoria da fórmula: `PARFUM`, `EDP`, `EDT`, `COLONIA` |

---

## 2. Regras de negócio, estados e critérios de aceite

Em cada módulo: descrição, regras com critério de aceite e resposta, e estados quando houver. O envelope de resposta, o catálogo de erros e a ordem das validações estão em 2.7.

### 2.1 Identidade e acesso

**Descrição.** O usuário entra com e-mail e senha e recebe tokens JWT mais um resumo (id, nome, papel). O papel define o que ele vê e faz. Cada papel tem um perfil com dados próprios.

| ID | Regra | Critério de aceite | Resposta |
|---|---|---|---|
| RN-12 ⭑ | Login por e-mail e senha | Credenciais válidas devolvem access, refresh e `user` (id, full_name, role) | 200 / 401 `INVALID_CREDENTIALS` |
| RN-13 | Conta desativada não entra e não revela que existe | E-mail inexistente, senha errada e conta inativa dão **a mesma** resposta | 401 `INVALID_CREDENTIALS` |
| RN-14 ⭑ | Renovação de sessão | Refresh válido devolve novo access; inválido ou expirado é recusado | 200 / 401 `TOKEN_INVALID` |
| RN-15 ⭑ | Perfil coerente com o papel | TESTER só tem campos de testador, PERFUMER só os de perfumista, ADMIN só `department`; campo de outro papel é rejeitado | 400 `VALIDATION_ERROR` |
| RN-16 ⭑ | Sem exclusão física de usuários | Usuário é desativado, nunca apagado (há histórico apontando para ele) | n/a |
| RN-17 | Rota protegida exige token e papel permitido | Sem token ou token inválido: 401. Papel sem permissão: 403 | 401 `AUTHENTICATION_REQUIRED` / 403 `PERMISSION_DENIED` |

`GET /users/me/` devolve o usuário e os campos do perfil correspondentes ao papel (testador: tipo de pele, sensibilidade, alergias; perfumista: família de especialidade, registro; admin: setor).

### 2.2 Fornecedores e matérias-primas

**Descrição.** O ADMIN envia os dados brutos de um lote. O sistema guarda uma cópia fiel, aciona o **motor de normalização** (massa em mg + vocabulário padrão) e grava a matéria-prima no catálogo com código interno único, já disponível para perfumistas.

**Conversão para miligramas (RN-01):**

| Estado | Unidades | Cálculo | Exemplo |
|---|---|---|---|
| Sólido | `g`, `kg` | g × 1.000; kg × 1.000.000 | 2 kg → 2.000.000 mg |
| Líquido | `ml`, `L`, `gotas` | volume em ml × densidade × 1.000 (L × 1.000 = ml; 20 gotas = 1 ml) | 500 ml, d = 0,88 → 440.000 mg · 100 gotas, d = 0,90 → 4.500 mg |
| Gasoso | `psi`, `L_comprimido` | quantidade × fator informado no lote × 1.000 ⭑ (ver D2) | 10 L comprimido, fator 0,0012 → 12 mg |

| ID | Regra | Critério de aceite | Resposta |
|---|---|---|---|
| RN-01 | Toda entrada é convertida para `standardized_mass_mg` | Os exemplos acima são reproduzidos exatamente | 201 |
| RN-18 ⭑ | Unidade compatível com o estado físico; quantidade > 0; resultado arredondado ao mg inteiro (meio para cima) | Líquido em `kg`, sólido em `ml` ou quantidade ≤ 0 são recusados | 400 `INVALID_CONVERSION_DATA` |
| RN-01b | Líquido ou gás exige densidade/fator válido (> 0) | Densidade nula, zero ou negativa é recusada | 400 `INVALID_CONVERSION_DATA` |
| RN-02 | CAS obrigatório (⭑ com formato e dígito verificador válidos) | Ausente ou inválido não cadastra | 400 `VALIDATION_ERROR` |
| RN-19 | Limite IFRA entre 0,01 e 100,00, **inclusive** (⭑ ver D3) | 0,01 e 100,00 passam; 0,00 e 100,01 não | 400 `INVALID_IFRA_LIMIT` |
| RN-20 | Vocabulário normalizado para o padrão interno | "Top", "Head Note" e "Saída" viram `TOPO`; termo desconhecido é recusado, não adivinhado | 201 / 400 `VALIDATION_ERROR` (⭑ no desconhecido) |
| RN-21 | Auditoria: o payload bruto é guardado sem alterações | O registro contém exatamente o que o fornecedor enviou | n/a |
| RN-22 ⭑ | Código interno gerado pelo sistema; catálogo imutável no MVP | Cliente não escolhe o código; não há edição nem exclusão de matéria-prima | n/a |
| RN-A1 | Ingerir: só ADMIN. Listar e consultar: ADMIN e PERFUMER. TESTER não vê o catálogo | TESTER recebe 403 na listagem | 403 `PERMISSION_DENIED` |

**Resposta do cadastro (201):** id, código interno, nome, CAS, massa padronizada em mg, posição na pirâmide **já normalizada** e limite IFRA.

### 2.3 Fórmulas

**Descrição.** O PERFUMER cria uma fórmula em rascunho, define ingredientes (percentual e função) e vê, em tempo real, o total, a soma de essências ativas e a análise de dominância. Quando fecha em 100% e passa nas validações, envia para teste, e o sistema gera a amostra cega. Para variar sem perder a receita, ele clona a fórmula em uma nova versão.

**Estados da fórmula e transições:**

| De | Para | Quem | Condição | Se não cumprir |
|---|---|---|---|---|
| (nova) | `DRAFT` | PERFUMER | Título e concentração informados | 400 `VALIDATION_ERROR` |
| `DRAFT` | `IN_TESTING` | PERFUMER criador | Soma = 100,00%; essências ativas na faixa; IFRA respeitado | 400 `INCOMPLETE_FORMULA_PERCENTAGE` / 422 `CONCENTRATION_MISMATCH` |
| `IN_TESTING` | `DRAFT` | Sistema | 2 ou mais avaliações `IRRITATION` na amostra (RN-09) | n/a (automático) |
| `IN_TESTING` | `APPROVED` | Sistema, ao criar o produto | Critérios de aprovação atendidos (RN-10) | 403 `APPROVAL_CRITERIA_NOT_MET` |
| `IN_TESTING` | `ARCHIVED` | ADMIN | Fórmula em teste ⭑ | 409 `INVALID_STATUS_TRANSITION` |
| `APPROVED`, `ARCHIVED` | (nenhum) | n/a | Estados finais | 409 `INVALID_STATUS_TRANSITION` ⭑ |

Qualquer outra transição não listada é recusada com 409 `INVALID_STATUS_TRANSITION` ⭑. Clonar não é transição: cria uma fórmula nova.

**Faixas de concentração (RN-05)**, somando só os ingredientes `ACTIVE_SCENT`, limites **inclusivos**:

| Categoria | Mínimo | Máximo |
|---|---|---|
| `PARFUM` | 20,00% | 30,00% |
| `EDP` | 15,00% | 20,00% |
| `EDT` | 5,00% | 15,00% |
| `COLONIA` | 2,00% | 5,00% |

| ID | Regra | Critério de aceite | Resposta |
|---|---|---|---|
| RN-23 | Criar fórmula | Nasce `DRAFT`, versão 1, criador = usuário logado, código gerado, total 0,00 | 201 |
| RN-24 ⭑ | Visibilidade | PERFUMER vê só as próprias; ADMIN vê todas; TESTER nenhuma. Fórmula alheia some (não revela existência) | 404 `NOT_FOUND` / 403 |
| RN-06 | Fórmula `IN_TESTING`, `APPROVED` ou `ARCHIVED` é somente leitura | Alterar ingredientes ou cabeçalho é recusado; ajuste exige nova versão | 403 `FORMULA_LOCKED` |
| RN-25 ⭑ | Composição consistente | Cada percentual > 0 e ≤ 100; soma ≤ 100,00 em rascunho; sem matéria-prima repetida; matéria-prima deve existir | 400 `VALIDATION_ERROR` / 400 `PERCENTAGE_SUM_EXCEEDED` |
| RN-03 | Trava IFRA | Percentual **igual** ao teto passa; acima do teto é recusado. Nada é salvo se houver violação, e a resposta lista todas | 422 `IFRA_LIMIT_EXCEEDED` |
| RN-26 | Dominância calculada, nunca digitada | A cada leitura/gravação: distribuição TOPO/CORACAO/FUNDO e família dominante (regra abaixo) | n/a |
| RN-04 | Fechamento exato em 100,00% para ir a teste | 99,99 e 100,01 recusados; resposta informa quanto falta ou sobra | 400 `INCOMPLETE_FORMULA_PERCENTAGE` |
| RN-05 | Essências ativas dentro da faixa da concentração | 19,99% em `PARFUM` recusado; 20,00% aceito | 422 `CONCENTRATION_MISMATCH` |
| RN-27 | Envio para teste gera a amostra cega | Cria amostra com código cego único, volume do lote e validade (hoje + dias informados); formula vira `IN_TESTING` | 200 |
| RN-28 | Clonar | Nova fórmula `DRAFT`, versão do original + 1, ingredientes copiados, código novo, referência à origem. Permitido a partir de qualquer estado, só pelo criador ⭑ | 201 |
| RN-29 ⭑ | Arquivar | Só ADMIN, só `IN_TESTING`; a amostra vinculada é fechada | 200 / 409 |

**Regra de dominância (⭑ detalhamento, ver D4).** Considera só ingredientes `ACTIVE_SCENT`. Para cada posição da pirâmide, soma os percentuais ativos daquela posição e divide pelo total ativo (resultado em %, 2 casas, somando 100). A família dominante é a de maior soma de percentuais ativos; empate se resolve por critério fixo e documentado.

**Ordem de validação no envio para teste:** papel e dono → estado `DRAFT` → soma = 100,00 → faixa de concentração → IFRA (revalidado) → gera amostra.

**Campos do envio:** volume do lote em ml (> 0) e dias de validade (⭑ constantes: padrão 30, máximo 90).

### 2.4 Amostras cegas e avaliações

**Descrição.** Ao entrar em teste, a fórmula gera uma amostra identificada só por código cego. O TESTER informa o código e registra uma avaliação por janela (1h, 4h, 8h, 24h): notas percebidas, três scores de 1 a 5 (longevidade, projeção, agradabilidade), reação na pele e comentário. O sistema vigia reações para proteger os painelistas.

**Estados da amostra:**

| Estado | Como se chega | Aceita avaliação? |
|---|---|---|
| Aberta | Geração no envio para teste | Sim |
| Expirada | Data de hoje > `expires_at` (calculado pela data, não persistido) | Não |
| Fechada por irritação (`IRRITATION_ALERT`) | 2ª avaliação com `IRRITATION` | Não |
| Fechada manualmente (`MANUAL`) | ADMIN fecha ⭑ | Não |
| Fechada por arquivamento (`FORMULA_ARCHIVED`) ⭑ | Fórmula arquivada | Não |
| Fechada por produto (`PRODUCT_APPROVED`) | Produto criado | Não |

Amostras fechadas não reabrem (⭑).

| ID | Regra | Critério de aceite | Resposta |
|---|---|---|---|
| RN-07 | **Duplo-cego** | Resposta ao TESTER traz só: código cego, aberta?, validade, janelas que ele já concluiu. Nunca id da fórmula, título, ingredientes ou criador | 200 |
| RN-30 | Validação da avaliação | Scores inteiros de 1 a 5; janela em {1, 4, 8, 24}; reação em {`NONE`, `MILD_REDNESS`, `IRRITATION`}; notas em lista | 400 `INVALID_SCORE_RANGE` (scores/janela) / `VALIDATION_ERROR` (demais) |
| RN-08 | Uma avaliação por testador, amostra e janela (máx. 4 por amostra) | Repetir a janela é recusado; outra janela ou outro testador passa | 409 `DUPLICATE_TIME_EVALUATION` |
| RN-31 | Amostra fechada ou vencida não recebe avaliação | No dia de `expires_at` ainda aceita; no dia seguinte, não | 403 `SAMPLE_CLOSED_OR_EXPIRED` |
| RN-09 | **Gatilho de emergência** | Ao salvar a 2ª avaliação `IRRITATION`: amostra fecha (`IRRITATION_ALERT`), fórmula volta a `DRAFT`, alerta fica visível a perfumista e admins. Tudo na mesma transação | 201 na avaliação; as seguintes dão 403 |
| RN-32 ⭑ | Avaliação é imutável e só TESTER avalia | Sem edição/exclusão; PERFUMER e ADMIN recebem 403 ao avaliar | 403 `PERMISSION_DENIED` |
| RN-33 | Resumo agregado | Total de avaliações, médias (longevidade, projeção, agradabilidade), contagem por reação, notas percebidas por tipo de pele ⭑ e `eligible_for_product`; **sem identificar testadores** | 200 |
| RN-A2 | Código inexistente | Consultar ou avaliar código que não existe | 404 `SAMPLE_NOT_FOUND` |

Observações:
- Qualquer testador autenticado que tenha o código pode avaliar a amostra (não há atribuição de amostras a testadores).
- A resposta da avaliação (201) traz id, código cego, janela e mensagem de sucesso.
- O resumo considera a amostra **atual** da fórmula (ver D5).

### 2.5 Produtos comerciais

**Descrição.** O ADMIN revê o resumo das avaliações de uma fórmula em teste e, se ela cumprir os critérios, a formaliza como produto (SKU, nome comercial, volume do frasco, público).

| ID | Regra | Critério de aceite | Resposta |
|---|---|---|---|
| RN-10 | Elegibilidade | Mínimo de **10 avaliações** na amostra, média de agradabilidade **≥ 4,00** (valor exato, sem arredondar antes de comparar), irritação **< 2** (ver D7). Cada critério falhando aparece em `details` com valor atual × exigido (ex.: 8 de 10 avaliações) | 201 / 403 `APPROVAL_CRITERIA_NOT_MET` |
| RN-11 | Uma fórmula gera no máximo um produto | Segunda tentativa para a mesma fórmula é recusada (prevalece sobre transição inválida) | 409 `FORMULA_ALREADY_PROMOTED` |
| RN-34 | Formalização é atômica | Criar produto, mudar a fórmula para `APPROVED` e fechar a amostra (`PRODUCT_APPROVED`) acontecem juntos ou nenhum acontece. Produto nasce `PRE_PRODUCTION`, com quem aprovou e quando | 201 |
| RN-34b ⭑ | Pré-condições | Fórmula precisa estar `IN_TESTING`; SKU e nome comercial únicos; volume em {30, 50, 100, 200}; público em {`MASCULINO`, `FEMININO`, `UNISSEX`} | 409 `INVALID_STATUS_TRANSITION` / 400 `VALIDATION_ERROR` |
| RN-35 ⭑ | Ciclo do produto | `PRE_PRODUCTION` → `CATALOG_ACTIVE` → `DISCONTINUED`, só avançando, só ADMIN | 200 / 409 |
| RN-A3 | Só ADMIN cria e altera produtos | PERFUMER e TESTER recebem 403. Listar: ADMIN e PERFUMER | 403 `PERMISSION_DENIED` |

### 2.6 Matriz de permissões

| Ação | ADMIN | PERFUMER | TESTER |
|---|---|---|---|
| Login, refresh, `me` | ✅ | ✅ | ✅ |
| Gerir usuários ⭑ | ✅ | ❌ | ❌ |
| Gerir fornecedores ⭑ | ✅ | ❌ | ❌ |
| Ingerir matéria-prima | ✅ | ❌ | ❌ |
| Listar/ver matérias-primas | ✅ | ✅ | ❌ |
| Criar fórmula; editar; enviar a teste | ❌ | ✅ (criador) | ❌ |
| Listar/ver fórmulas | ✅ todas | ✅ próprias ⭑ | ❌ |
| Clonar fórmula | ❌ | ✅ (criador) ⭑ | ❌ |
| Arquivar fórmula ⭑ | ✅ | ❌ | ❌ |
| Consultar amostra pelo código | ✅ completa | ✅ completa (próprias ⭑) | ✅ visão cega |
| Avaliar amostra | ❌ | ❌ | ✅ |
| Fechar amostra; auditar bloqueadas ⭑ | ✅ | ver alertas das próprias ⭑ | ❌ |
| Resumo de avaliações | ✅ | ✅ próprias ⭑ | ❌ |
| Histórico próprio de avaliações ⭑ | ❌ | ❌ | ✅ |
| Criar produto; ativar; descontinuar | ✅ | ❌ | ❌ |
| Listar produtos | ✅ | ✅ | ❌ |

### 2.7 Padrão de respostas

**Sucesso.** 200 para leituras e ações; 201 para criações (incluindo clonar); listas paginadas com envelope de metadados (total de itens, total de páginas, itens por página, página atual) e a lista de resultados. Ações devolvem a representação atualizada do recurso.

**Erro.** Todo erro usa o mesmo envelope: `error_code` (código estável), `message` (texto amigável em português) e `details` (por campo ou por critério, quando aplicável). O front trata tudo num interceptor central.

**Catálogo de erros:**

| Código | HTTP | Quando |
|---|---|---|
| `INVALID_CREDENTIALS` | 401 | E-mail ou senha incorretos, ou conta inativa |
| `AUTHENTICATION_REQUIRED` ⭑ | 401 | Sem token |
| `TOKEN_INVALID` ⭑ | 401 | Token inválido ou expirado |
| `PERMISSION_DENIED` | 403 | Papel sem acesso à ação |
| `FORMULA_LOCKED` | 403 | Edição de fórmula que não está em rascunho |
| `SAMPLE_CLOSED_OR_EXPIRED` | 403 | Avaliar amostra fechada ou vencida |
| `APPROVAL_CRITERIA_NOT_MET` | 403 | Critérios do produto não atingidos |
| `NOT_FOUND` ⭑ | 404 | Recurso inexistente ou invisível ao solicitante |
| `SAMPLE_NOT_FOUND` | 404 | Código cego inexistente |
| `DUPLICATE_TIME_EVALUATION` | 409 | Janela já avaliada pelo testador |
| `FORMULA_ALREADY_PROMOTED` | 409 | Fórmula já virou produto |
| `INVALID_STATUS_TRANSITION` ⭑ | 409 | Transição de estado não permitida |
| `INVALID_CONVERSION_DATA` | 400 | Densidade/unidade/quantidade inválidas na ingestão |
| `INVALID_IFRA_LIMIT` | 400 | Limite IFRA fora do intervalo |
| `INCOMPLETE_FORMULA_PERCENTAGE` | 400 | Soma diferente de 100,00 no envio para teste |
| `PERCENTAGE_SUM_EXCEEDED` ⭑ | 400 | Soma acima de 100,00 no rascunho |
| `INVALID_SCORE_RANGE` | 400 | Nota fora de 1–5 ou janela inválida |
| `VALIDATION_ERROR` ⭑ | 400 | Demais erros de formato, obrigatoriedade e unicidade |
| `IFRA_LIMIT_EXCEEDED` | 422 | Ingrediente acima do teto IFRA |
| `CONCENTRATION_MISMATCH` | 422 | Essências fora da faixa da concentração |
| `INTERNAL_ERROR` ⭑ | 500 | Falha inesperada (sem vazar detalhes) |

**Ordem das validações (⭑):** autenticação (401) → papel (403) → existência e visibilidade (404) → estado do recurso (403/409) → formato dos dados (400) → regras de negócio (422/409/403 de critérios). Papel antes de buscar o objeto garante que quem não tem permissão sempre receba 403.

---

## 3. Modelo de dados

Tipos são lógicos (não dependem do framework). Identificadores são inteiros autoincrementais, como nos exemplos do contrato. Campos com ⭑ são propostas.

### 3.1 Usuário (`User`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | Chave primária |
| email | e-mail | sim | Único (sem diferenciar maiúsculas); é o identificador de login |
| full_name | texto(150) | sim | |
| role | texto(20) | sim | `ADMIN`, `PERFUMER`, `TESTER` |
| is_active | booleano | sim | Padrão verdadeiro; falso bloqueia o login |
| date_joined | data/hora | sim | Automático |

Não existe nome de usuário. Flags técnicas do framework (acesso ao painel administrativo) ficam separadas do papel de negócio.

### 3.2 Perfil (`UserProfile`), 1-para-1 com o usuário

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| user | referência | sim | Único; removido junto com o usuário |
| skin_type | texto(20) | não | Só TESTER: `OLEOSA`, `SECA`, `MISTA`, `NORMAL` |
| olfactory_sensitivity | texto(20) | não | Só TESTER: `BAIXA`, `MEDIA`, `ALTA` |
| known_allergies | lista | sim | Só TESTER; padrão vazia; informativa (ver D12) |
| specialty_family | texto(30) | não | Só PERFUMER |
| crq_license | texto(30) | não | Só PERFUMER (registro fictício) |
| department | texto(50) | não | Só ADMIN (ex.: `SUPRIMENTOS`, `QUALIDADE`) |

### 3.3 Fornecedor (`Supplier`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| name | texto(120) | sim | |
| country | texto(60) | sim | |
| preferred_format | texto(20) | sim | `JSON`, `CSV`, `XML` (informativo no MVP) |
| reliability_score | decimal(3,2) | sim | Padrão 5,00; faixa 0,00 a 5,00 |

### 3.4 Matéria-prima (`RawMaterial`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| internal_code | texto(30) | sim | Único; gerado (ex.: `MP-2026-0041`) |
| name | texto(120) | sim | Nome padronizado |
| cas_number | texto(20) | sim | Indexado; **não** único (mesma substância, fornecedores diferentes) |
| supplier | referência | sim | Fornecedor; não pode ser apagado se houver matéria-prima |
| origin_type | texto(20) | sim | `NATURAL`, `SINTETICO`, `BIOTEC` |
| extraction_method | texto(30) | sim | `DESTILACAO_VAPOR`, `PRENSAGEM_FRIO`, `SOLVENTE`, `CO2_SUPERCRITICO`, `SINTESE` |
| geographical_origin | texto(80) | não | |
| physical_state | texto(15) | sim | `SOLIDO`, `LIQUIDO`, `GASOSO` |
| density | decimal(6,4) | condicional | g/cm³; obrigatória e > 0 para líquido e gás; opcional em sólido (ver D1) |
| standardized_mass_mg | inteiro grande | sim | Massa padronizada em mg (≥ 0) |
| raw_input_metadata | objeto | sim | Payload bruto original, para auditoria |
| ifra_max_percentage | decimal(5,2) | sim | 0,01 a 100,00 |
| pyramid_position | texto(15) | sim | `TOPO`, `CORACAO`, `FUNDO` |
| olfactory_family | texto(25) | sim | `CITRICO`, `AMADEIRADO`, `FLORAL`, `ORIENTAL`, `AROMATICO`, `GOURMAND`, `ALDEIDICO` |
| notes | lista | sim | Descritores padronizados; padrão vazia |
| created_at | data/hora | sim | Automático |

### 3.5 Fórmula (`Formula`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| code | texto(30) | sim | Único; gerado (ex.: `FRM-0015`) |
| working_title | texto(120) | sim | |
| version | inteiro positivo | sim | Padrão 1; clone = versão do pai + 1 |
| creator | referência | sim | Perfumista; protegido contra exclusão |
| concentration_type | texto(15) | sim | `PARFUM`, `EDP`, `EDT`, `COLONIA` |
| status | texto(20) | sim | `DRAFT` (padrão), `IN_TESTING`, `APPROVED`, `ARCHIVED` |
| parent_formula | referência | não | Fórmula de origem do clone |
| created_at / updated_at | data/hora | sim | Automáticos |

**Campos derivados (não persistidos):** total de percentuais; soma de essências ativas; distribuição da pirâmide; família dominante.

### 3.6 Ingrediente da fórmula (`FormulaIngredient`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| formula | referência | sim | Removido junto com a fórmula |
| raw_material | referência | sim | Protegido contra exclusão |
| percentage | decimal(5,2) | sim | > 0 e ≤ 100; ≤ teto IFRA da matéria-prima; único por (fórmula, matéria-prima) ⭑ |
| role | texto(20) | sim | `ACTIVE_SCENT`, `BASE_SOLVENT`, `FIXATIVE` |

### 3.7 Amostra (`Sample`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| blind_code | texto(20) | sim | Único; imprevisível (ex.: `SMP-8842X`); não deriva de ids |
| formula | referência | sim | Oculta ao TESTER; protegida contra exclusão |
| batch_volume_ml | inteiro positivo | sim | |
| is_open_for_testing | booleano | sim | Padrão verdadeiro |
| closed_reason ⭑ | texto(25) | não | `IRRITATION_ALERT`, `MANUAL`, `FORMULA_ARCHIVED`, `PRODUCT_APPROVED`; vazio enquanto aberta |
| closed_at ⭑ | data/hora | não | |
| created_at | data/hora | sim | Automático |
| expires_at | data | sim | Última data de avaliação (inclusive) |

### 3.8 Avaliação sensorial (`SensoryEvaluation`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| sample | referência | sim | |
| tester | referência | sim | Usuário com papel TESTER; protegido contra exclusão |
| time_elapsed_hours | inteiro pequeno | sim | 1, 4, 8 ou 24; único por (amostra, testador, janela) |
| perceived_notes | lista | sim | Padrão vazia |
| longevity_score / projection_score / pleasantness_score | inteiro pequeno | sim | 1 a 5 cada |
| skin_reaction | texto(20) | sim | `NONE` (padrão), `MILD_REDNESS`, `IRRITATION` |
| comments | texto longo | não | |
| evaluated_at | data/hora | sim | Automático |

### 3.9 Produto (`Product`)

| Campo | Tipo | Obrig. | Regras |
|---|---|---|---|
| id | inteiro | sim | |
| sku | texto(30) | sim | Único |
| commercial_name | texto(120) | sim | Único |
| approved_formula | referência 1-para-1 | sim | Protegida contra exclusão |
| bottle_volume_ml | inteiro positivo | sim | 30, 50, 100 ou 200 |
| target_audience | texto(20) | sim | `MASCULINO`, `FEMININO`, `UNISSEX` |
| launch_status | texto(25) | sim | `PRE_PRODUCTION` (padrão), `CATALOG_ACTIVE`, `DISCONTINUED` |
| approved_by | referência | sim | ADMIN que formalizou |
| approved_at | data/hora | sim | Automático |

### 3.10 Relacionamentos e integridade

| Relação | Cardinalidade | Ao apagar o pai |
|---|---|---|
| Fornecedor → Matéria-prima | 1 para N | Bloqueia |
| Matéria-prima ↔ Fórmula (via ingrediente) | N para N | Bloqueia apagar a matéria-prima; apagar fórmula leva os ingredientes |
| Usuário → Fórmula, Avaliação, Produto | 1 para N | Bloqueia (usuário é desativado, não apagado) |
| Fórmula → Fórmula (clone) | 1 para N | Bloqueia |
| Fórmula → Amostra | 1 para N (várias rodadas) | Bloqueia |
| Amostra → Avaliação | 1 para N | Remove (na prática nunca ocorre: não há rota de exclusão) |
| Fórmula → Produto | 1 para 0..1 | Bloqueia |

**Garantias no banco (além das do código):** unicidade de e-mail, códigos, SKU, nome comercial, (fórmula, matéria-prima) e (amostra, testador, janela); limites numéricos (percentual, scores, IFRA, volume); índices em CAS, (criador, estado), código cego, amostra nas avaliações, famílias/pirâmide para filtros.

---

## 4. Arquitetura e princípios

### 4.1 Camadas e regra de dependência

| Camada | Responsabilidade | Conhece |
|---|---|---|
| Apresentação (HTTP) | Receber, validar formato, autorizar por papel, delegar, serializar a resposta | Aplicação |
| Aplicação (serviços) | Orquestrar um caso de uso: transação, bloqueios, ordem das checagens, chamadas às regras | Domínio |
| Domínio | Entidades, invariantes, regras puras (conversão, dominância, faixas, critérios) | Nada acima |
| Infraestrutura | Banco, cache, configuração, relógio, geração de códigos | Implementa o que o domínio precisa |

A dependência aponta sempre para dentro: o domínio não conhece HTTP, banco específico nem configuração.

### 4.2 Contextos delimitados (cada um vira um app)

| Contexto | App | Responsabilidade | Depende de |
|---|---|---|---|
| Identidade e acesso | `accounts` | Usuários, perfis, autenticação, papéis, escopo por ator | Domínios (leitura), para montar o escopo |
| Matérias-primas | `materials` | Fornecedores, ingestão, normalização, catálogo | `common` |
| Formulação | `formulations` | Fórmulas, ingredientes, dominância, versionamento | `materials`, `common` |
| Teste sensorial | `sensory` | Amostras, avaliações, segurança cutânea, resumo | `formulations`, `common` |
| Catálogo comercial | `products` | Produtos, elegibilidade, ciclo de lançamento | `formulations`, `sensory`, `common` |
| Núcleo compartilhado | `common` | Base de modelos, erros, paginação, utilitários | nada |

**Regras de import:** apps de domínio referenciam usuário só pela configuração do modelo de usuário (nunca importam `accounts`); `accounts` pode importar os domínios; não há ciclos; `common` não importa ninguém.

### 4.3 Princípios transversais

1. **Regras só no backend.** O front nunca é fonte de verdade.
2. **Views finas, serviços gordos, domínio rico.**
3. **Um caso de uso = uma transação** quando altera estado ou valida limite agregado (envio para teste, avaliação com gatilho, formalização).
4. **Bloqueio pessimista** da linha envolvida (fórmula, amostra) para evitar corrida: avaliação duplicada, duas irritações simultâneas, dois produtos da mesma fórmula.
5. **Regras puras isoladas** (sem banco) e testadas à exaustão.
6. **Tempo e códigos injetáveis:** "agora", "hoje" e gerador de códigos entram por parâmetro/serviço, para testar validade e virada de dia.
7. **Sem exclusão física** de entidades de negócio; desativar ou arquivar.
8. **Sem efeitos escondidos:** o gatilho de emergência é chamado explicitamente pelo serviço de avaliação, não por mecanismos implícitos.
9. **Ambiente adaptativo:** SQLite + cache em memória sem infraestrutura; PostgreSQL + Redis por variáveis de ambiente.
10. **Contrato estável:** envelope de erro único, paginação padrão, documentação OpenAPI sempre ativa.

---

## 5. Estrutura de pastas e responsabilidades

```text
<raiz>/
├── Makefile
├── README.md
├── docs/
├── infra/
│   └── compose.dev.yml
├── tests/
│   └── acceptance/
└── apps/
    ├── api/
    │   ├── Dockerfile · manage.py · pyproject.toml · pytest.ini
    │   ├── .env.example · .python-version
    │   ├── config/
    │   ├── common/
    │   ├── accounts/
    │   ├── materials/
    │   ├── formulations/
    │   ├── sensory/
    │   └── products/
    └── web/                  (fase futura)
```

| Pasta ou arquivo | Responsabilidade |
|---|---|
| `Makefile` | Atalhos: instalar, subir/derrubar containers, migrar, seeds, rodar local, testes, lint |
| `infra/compose.dev.yml` | Banco, cache e API com healthchecks encadeados e portas parametrizáveis |
| `tests/acceptance/` | Fluxos completos via HTTP, escritos a partir deste documento |
| `apps/api/Dockerfile` | Imagem da API com ambiente virtual fora da pasta montada |
| `apps/api/pyproject.toml` | Dependências, grupo de desenvolvimento, regras do linter |
| `apps/api/pytest.ini` | Descoberta e marcas dos testes unitários |
| `apps/api/.env.example` | Modelo comentado das variáveis (versionado; o `.env` real não) |
| `config/` | Configurações (único lugar que lê o ambiente), roteamento raiz, health, documentação da API |
| `common/` | Base de modelos com datas, hierarquia de exceções e tradutor para o envelope de erro, paginação, relógio, gerador de códigos |
| `accounts/` | Modelo de usuário e perfil, papéis, autenticação, atores por papel, serviços de conta, comando `seed_users` |
| `materials/` | Fornecedor, matéria-prima, **motor de normalização** (unidades e vocabulário), serviço de ingestão, filtros do catálogo |
| `formulations/` | Fórmula, ingrediente, regras (IFRA, faixas, fechamento), **analisador de dominância**, serviços de rascunho, envio, clone, arquivamento |
| `sensory/` | Amostra, avaliação, regras de janela/validade/emergência, serviços de avaliação, fechamento e resumo |
| `products/` | Produto, política de elegibilidade, serviços de formalização e ciclo de vida |
| `apps/web/` | Vue + Vite + TypeScript (futuro) |

**Arquivos dentro de cada app de domínio:**

| Arquivo | Responsabilidade |
|---|---|
| `constants` | Valores de negócio e mensagens de erro, num só lugar |
| `exceptions` | Exceções do contexto, cada uma com código e status HTTP |
| `models` | Entidades, enumerações, invariantes locais e consultas nomeadas |
| `rules` (ou `analysis`, `eligibility`, `normalization/`) | Regras puras do domínio, sem banco |
| `services` | Casos de uso (pasta própria quando passar de ~300 linhas) |
| `permissions` | Permissões pequenas e componíveis do contexto |
| `serializers` | Entrada, saída e visões por perfil |
| `views` / `urls` | Exposição HTTP e roteamento |
| `admin` | Inspeção no painel administrativo (somente leitura nas entidades de domínio) |
| `management/commands` | Comandos de seed |
| `tests/` | Testes do contexto, espelhando as camadas |

---

## 6. Como devem ser os arquivos-chave

### 6.1 Autenticação
- **Modelo de usuário:** login pelo e-mail normalizado, papel obrigatório, flag de ativo. A criação de usuário exige papel e cria o perfil junto.
- **Serviço de conta:** cria usuário e perfil, valida a coerência perfil × papel (RN-15), desativa usuário. Sem lógica de outros contextos.
- **Login:** delega a verificação de credenciais à biblioteca JWT, acrescenta o resumo do usuário e traduz qualquer falha para `INVALID_CREDENTIALS`, sem distinguir causa.
- **Refresh (e logout opcional):** só tokens; sem regra de negócio.
- **Token:** pode carregar id e papel por conveniência do front, mas o backend **sempre relê o papel do banco** para autorizar.
- **`me`:** serializer por papel; campos de outro papel nunca aparecem.

### 6.2 Autorização
Três camadas, nesta ordem:

1. **Papel (permissões pequenas):** "autenticado com papel válido", "é ADMIN", "é PERFUMER", "é TESTER", "é criador do objeto". Compostas por ação (nenhum `if role` nas views). Usuário sem papel válido recebe 403.
2. **Escopo (visibilidade):** cada papel é representado por um **ator** que sabe quais registros acessa (perfumista: suas fórmulas e amostras; admin: tudo; testador: amostras por código e as próprias avaliações). O que não é visível responde 404.
3. **Estado (serviço):** regras como "só rascunho edita" ou "só amostra aberta recebe avaliação" vivem no serviço/modelo, não nas permissões.

A **cegueira do TESTER** é uma decisão de apresentação com teste próprio: ele usa um serializer dedicado com a lista exata de campos permitidos, nunca um serializer completo com campos "escondidos".

Alternativa se o escopo no app `accounts` ficar pesado: cada contexto expõe sua própria consulta "visível para este papel" e o `accounts` deixa de importar os domínios.

### 6.3 Modelos e consultas
- Representam dados e invariantes **locais** (limites, unicidade, "está expirada?", "está editável?"). Sem I/O externo, sem HTTP.
- Consultas **nomeadas e encadeáveis** (por estado, por dono, por janela, por filtros opcionais que ignoram vazios), em vez de filtros soltos nas views.
- Constraints também no banco; o código nunca é a única defesa.
- Enumerações como constantes tipadas, com os valores exatos do contrato.

### 6.4 Serviços (casos de uso)
- Um serviço por caso de uso, nome no imperativo (ingerir matéria-prima, substituir ingredientes, enviar para teste, registrar avaliação, formalizar produto…).
- Recebem **ids e valores primitivos**, nunca a requisição; devolvem entidades ou objetos de resultado imutáveis.
- Abrem a transação, bloqueiam as linhas, checam na ordem de 2.7, chamam regras puras e só então gravam.
- Lançam exceções de domínio; não conhecem HTTP nem serializers.
- Efeitos colaterais do domínio (gerar amostra, fechar amostra, rebaixar fórmula, aprovar fórmula) são feitos pelo serviço dono do caso de uso.

| Contexto | Serviços previstos |
|---|---|
| accounts | criar usuário com perfil, atualizar perfil, ativar/desativar |
| materials | ingerir matéria-prima; gerenciar fornecedores |
| formulations | criar fórmula, atualizar cabeçalho, substituir ingredientes, enviar para teste, clonar, arquivar, analisar |
| sensory | registrar avaliação (com gatilho de emergência), fechar amostra, resumir avaliações |
| products | formalizar fórmula, ativar, descontinuar, verificar elegibilidade |

### 6.5 Regras puras (domínio)
Funções sem banco e sem relógio global: conversão de unidades, normalização de vocabulário, validação do CAS, faixas de concentração, fechamento em 100%, cálculo de dominância, gatilho de emergência (limiar de irritações), elegibilidade do produto. Recebem dados simples e devolvem resultado ou lançam erro de domínio. São a parte mais testada.

### 6.6 Serializers
- **Leitura**, **escrita** e **entrada de ação** separados; campos controlados pelo sistema (status, criador, datas, códigos, massa padronizada) são somente leitura.
- Validam **formato e faixa** (tipo, obrigatoriedade, 1–5, janela permitida). Regras de estado e de negócio ficam nos serviços.
- Valores decimais saem como texto, sem perda de precisão.
- Visões por perfil: amostra completa × amostra cega.

### 6.7 Views
Quatro passos e nada mais: resolver o ator; validar a entrada; chamar o serviço; serializar a saída. Uma view por recurso, ações de transição como rotas explícitas. Cada rota documentada no esquema OpenAPI (corpos, respostas, erros).

### 6.8 Exceções e tradução de erros
- Hierarquia: exceção de domínio base, com subtipos por natureza (validação → 400, não encontrado → 404, estado/conflito → 409, regra de conteúdo → 422, proibido → 403). Cada subtipo carrega `error_code`, mensagem e `details`.
- Um **tradutor central** converte exceções de domínio, erros de validação do framework, autenticação e imprevistos no envelope único. Erros imprevistos viram `INTERNAL_ERROR` e são registrados em log, sem vazar detalhes.
- Mensagens vêm do arquivo de constantes.

### 6.9 Paginação e filtros
- Envelope único em todas as coleções, tamanho padrão e máximo configuráveis.
- Cada listagem **declara** os filtros que aceita; filtros vazios são ignorados; valor inválido em filtro de enumeração devolve 400 (⭑).
- Ordenação padrão estável (ex.: mais recentes primeiro, com desempate por id).

### 6.10 Constantes de negócio (centralizadas)
Gotas por ml (20); janelas {1, 4, 8, 24}; escala 1–5; limiar de irritação (2); mínimo de avaliações (10); média mínima (4,00); faixas de concentração; intervalo IFRA; validade padrão/máxima da amostra; tabelas de unidades; dicionários de sinônimos; volumes de frasco permitidos. São regras do negócio, **não** variáveis de ambiente.

### 6.11 Comandos de seed
`seed_users` (idempotente: grupos/usuários demo) e `seed_perfumery` (massa de dados): ver seção 10.

### 6.12 Painel administrativo
Útil para inspeção. Para entidades de domínio, **somente leitura** (editar ali burlaria os serviços e as regras). Usuários e fornecedores podem ser editáveis.

---

## 7. Padrões de código

### 7.1 Clean Code
- **Nomes que dizem a intenção**, na linguagem do domínio (amostra cega, dominância, janela). Código em inglês; mensagens ao usuário em português; valores de enumeração exatamente como no contrato.
- **Funções pequenas, um nível de abstração**: se precisa de "e" para descrever, divida.
- **Sem números e textos mágicos:** tudo em constantes nomeadas.
- **Sem parâmetro booleano que muda o comportamento**; prefira dois métodos.
- **Erros são exceções com significado**, não códigos de retorno nem `None` ambíguo.
- **Comentário explica o porquê**, não repete o quê; documentação curta em cada módulo público.
- **Sem duplicação de regra:** cada regra existe em um lugar só (a regra pura), reaproveitada por serializers, serviços e seeds.
- **Sem código morto**, sem `import` cíclico, linter e formatador obrigatórios (`make lint` limpo).
- **Tipagem estática** nas assinaturas públicas; valores monetários/medidas em decimais exatos, nunca ponto flutuante.

### 7.2 SOLID aplicado

| Princípio | No Alquimia Lab |
|---|---|
| **S**ingle Responsibility | Normalização, dominância, elegibilidade e emergência são módulos separados dos serviços; serviço não serializa, view não decide regra |
| **O**pen/Closed | Nova unidade, novo sinônimo ou nova faixa entram por **tabelas de dados** no motor/constantes, sem mexer na lógica; novo critério de produto entra como novo item da política |
| **L**iskov | Os atores (ADMIN, PERFUMER, TESTER) são intercambiáveis para quem pede escopo; nenhum ator quebra o contrato do outro |
| **I**nterface Segregation | Permissões pequenas e componíveis; serializers por intenção; serviços com entradas mínimas |
| **D**ependency Inversion | Serviços dependem de abstrações injetáveis (relógio, gerador de códigos, notificador futuro) e de regras puras, não de detalhes de infraestrutura |

### 7.3 DDD aplicado

| Conceito | No projeto |
|---|---|
| Linguagem ubíqua | Termos dos documentos usados no código e nas conversas: ingestão, padronização, dominância, amostra cega, janela, formalização |
| Contextos delimitados | Os cinco apps da seção 4.2 |
| Camada anticorrupção | O motor de normalização protege o catálogo da bagunça dos fornecedores: nada bruto entra no domínio |
| Agregados e raízes | **Fórmula** (+ ingredientes), **Amostra** (+ avaliações), **Matéria-prima**, **Produto**, **Usuário** (+ perfil). Alterações passam pela raiz |
| Invariantes | Soma ≤ 100 em rascunho e = 100 em teste; percentual ≤ IFRA; uma avaliação por janela; uma fórmula, um produto |
| Objetos de valor | Massa em mg, percentual, código cego, número CAS, resultado da dominância (imutáveis, comparáveis por valor) |
| Serviços de domínio | Normalização, dominância, política de elegibilidade |
| Serviços de aplicação | Os serviços de caso de uso da seção 6.4 |
| Eventos de domínio | "Fórmula enviada para teste", "Amostra fechada por irritação", "Produto formalizado": no MVP são chamadas explícitas dentro da transação; ficam prontos para virar assíncronos no futuro |
| Repositórios | Consultas nomeadas nos modelos |

---

## 8. Variáveis de ambiente

**Regras:** só `config/settings` lê o ambiente (domínio nunca lê); `.env.example` é versionado e comentado, `.env` não; variáveis ausentes caem em padrões seguros para desenvolvimento; segredos reais nunca vão ao repositório (se quiser versioná-los, criptografe, por exemplo com SOPS e age).

| Variável | Exemplo | Obrig. | Quem usa | Para quê |
|---|---|---|---|---|
| `DJANGO_SECRET_KEY` | `dev-only-troque-em-producao` | Sim em produção | settings, compose | Assinatura de tokens e sessões |
| `DJANGO_DEBUG` | `1` | Não | settings | `0` em produção |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,api,testserver` | Não | settings | Hosts aceitos |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Não | settings | Origens do front |
| `TIME_ZONE` | `America/Sao_Paulo` | Não | settings | Define "hoje" (validade) |
| `POSTGRES_HOST` | `localhost` (ou `postgres` no compose) | Não | settings, compose | Presente: usa PostgreSQL. Ausente: SQLite |
| `POSTGRES_PORT` | `5432` | Não | settings, compose | |
| `POSTGRES_DB` | `alquimia` | Não | settings, compose | |
| `POSTGRES_USER` | `alquimia` | Não | settings, compose | |
| `POSTGRES_PASSWORD` | `alquimia-dev` | Não | settings, compose | Só dev |
| `SQLITE_PATH` | `./db.sqlite3` | Não | settings | Arquivo do SQLite local |
| `REDIS_URL` | `redis://localhost:6379/0` | Não | settings | Presente: cache Redis. Ausente: memória local |
| `JWT_ACCESS_MINUTES` | `60` | Não | settings (JWT) | Vida do access token |
| `JWT_REFRESH_DAYS` | `1` | Não | settings (JWT) | Vida do refresh token |
| `DEFAULT_PAGE_SIZE` | `20` | Não | settings → paginação | Itens por página |
| `MAX_PAGE_SIZE` | `100` | Não | settings → paginação | Teto de itens por página |
| `SEED_DEMO_PASSWORD` | `alquimia-demo` | Não | `seed_users`, `seed_perfumery` | Senha dos usuários demo |
| `SEED_BATCH_SIZE` | `500` | Não | `seed_perfumery` | Tamanho do lote de gravação |
| `SEED_RANDOM_SEED` | `42` | Não | `seed_perfumery` | Torna a massa de dados reproduzível |
| `API_HOST_PORT` | `8000` | Não | compose, Makefile | Porta da API no host |
| `POSTGRES_HOST_PORT` | `5432` | Não | compose | Porta do banco no host |
| `REDIS_HOST_PORT` | `6379` | Não | compose | Porta do Redis no host |
| `VITE_API_URL` (futuro) | `http://localhost:8000` | Não | `apps/web` | URL base da API no front |

Testes usam SQLite em memória por padrão, ou PostgreSQL quando `POSTGRES_HOST` estiver definido (necessário para os testes de concorrência).

---

## 9. Estrutura de rotas

Todas começam com `/api/`. ⭑ = rota proposta (fora do contrato original). Listas são paginadas.

### 9.1 Autenticação, usuários e utilidades

| Rota | Acesso | Função | Sucesso | Erros principais |
|---|---|---|---|---|
| `POST auth/login/` | Público | Login por e-mail | 200 | 401 `INVALID_CREDENTIALS` |
| `POST auth/refresh/` ⭑ | Público (com refresh) | Novo access token | 200 | 401 `TOKEN_INVALID` |
| `POST auth/logout/` ⭑ (opcional) | Autenticado | Invalida o refresh | 204 | 401 |
| `GET users/me/` | Autenticado | Usuário + perfil | 200 | 401 |
| `GET users/` · `POST users/` ⭑ | ADMIN | Listar e criar usuários | 200 / 201 | 400, 403 |
| `GET users/{id}/` · `PATCH users/{id}/` ⭑ | ADMIN | Ver e atualizar (inclui ativar/desativar) | 200 | 400, 403, 404 |
| `GET health/` | Público | Verificação de saúde | 200 | n/a |
| `GET schema/` · `GET docs/` | Público | OpenAPI e Swagger | 200 | n/a |

### 9.2 Fornecedores e matérias-primas

| Rota | Acesso | Função | Sucesso | Erros principais |
|---|---|---|---|---|
| `GET suppliers/` · `POST suppliers/` ⭑ | ADMIN | Listar e criar fornecedores | 200 / 201 | 400, 403 |
| `GET suppliers/{id}/` · `PATCH suppliers/{id}/` ⭑ | ADMIN | Ver e atualizar | 200 | 400, 403, 404 |
| `POST materials/ingest/` | ADMIN | Ingerir e padronizar | 201 | 400 `INVALID_CONVERSION_DATA`, `INVALID_IFRA_LIMIT`, `VALIDATION_ERROR`; 403 |
| `GET materials/` | ADMIN, PERFUMER | Catálogo com filtros | 200 | 403 |
| `GET materials/{id}/` ⭑ | ADMIN, PERFUMER | Detalhe | 200 | 403, 404 |

Filtros do catálogo: `family`, `pyramid`, `state`, `search` (nome, CAS ou código interno).

### 9.3 Fórmulas

| Rota | Acesso | Função | Sucesso | Erros principais |
|---|---|---|---|---|
| `POST formulas/` | PERFUMER | Criar rascunho | 201 | 400, 403 |
| `GET formulas/` ⭑ | ADMIN (todas), PERFUMER (próprias) | Listar; filtros `status`, `concentration_type`, `search` | 200 | 403 |
| `GET formulas/{id}/` ⭑ | ADMIN, PERFUMER (dona) | Detalhe com ingredientes e análise | 200 | 403, 404 |
| `PATCH formulas/{id}/` ⭑ | PERFUMER (criador) | Alterar título e concentração (só rascunho) | 200 | 400, 403 `FORMULA_LOCKED`, 404 |
| `PUT formulas/{id}/ingredients/` | PERFUMER (criador) | Substituir lista de ingredientes | 200 | 400, 403 `FORMULA_LOCKED`, 422 `IFRA_LIMIT_EXCEEDED` |
| `POST formulas/{id}/submit-for-testing/` | PERFUMER (criador) | Validar, mudar para teste, gerar amostra | 200 | 400 `INCOMPLETE_FORMULA_PERCENTAGE`, 422 `CONCENTRATION_MISMATCH`, 409 |
| `POST formulas/{id}/clone/` | PERFUMER (criador) | Nova versão em rascunho | 201 | 403, 404 |
| `POST formulas/{id}/archive/` ⭑ | ADMIN | Arquivar fórmula em teste | 200 | 403, 404, 409 |
| `GET formulas/{id}/evaluations-summary/` | ADMIN, PERFUMER (dona) | Consolidado das avaliações | 200 | 403, 404 |

Respostas de referência: **ingredientes** devolve id, código, total, soma das essências ativas e análise (família dominante + distribuição da pirâmide); **envio para teste** devolve o novo status e a amostra gerada (id, código cego, validade); **resumo** devolve código da fórmula, total de avaliações, médias, contagem por reação, elegibilidade e (⭑) o checklist de critérios.

### 9.4 Amostras e avaliações

| Rota | Acesso | Função | Sucesso | Erros principais |
|---|---|---|---|---|
| `GET samples/{blind_code}/` | TESTER (visão cega), PERFUMER, ADMIN (completa) | Consultar por código cego | 200 | 404 `SAMPLE_NOT_FOUND` |
| `POST samples/{blind_code}/evaluate/` | TESTER | Registrar avaliação de uma janela | 201 | 400 `INVALID_SCORE_RANGE`, 403 `SAMPLE_CLOSED_OR_EXPIRED`, 409 `DUPLICATE_TIME_EVALUATION` |
| `GET samples/` ⭑ | ADMIN (todas), PERFUMER (próprias) | Listar; filtros `is_open`, `closed_reason` (auditoria de bloqueadas) | 200 | 403 |
| `POST samples/{blind_code}/close/` ⭑ | ADMIN | Fechar manualmente | 200 | 403, 404, 409 |
| `GET evaluations/mine/` ⭑ | TESTER | Histórico próprio; filtro por código | 200 | 403 |

### 9.5 Produtos

| Rota | Acesso | Função | Sucesso | Erros principais |
|---|---|---|---|---|
| `POST products/` | ADMIN | Formalizar fórmula | 201 | 400, 403 `APPROVAL_CRITERIA_NOT_MET`, 409 `FORMULA_ALREADY_PROMOTED` |
| `GET products/` | ADMIN, PERFUMER | Listar; filtros `launch_status`, `target_audience`, `search` | 200 | 403 |
| `GET products/{id}/` ⭑ | ADMIN, PERFUMER | Detalhe | 200 | 403, 404 |
| `POST products/{id}/activate/` ⭑ | ADMIN | `PRE_PRODUCTION` → `CATALOG_ACTIVE` | 200 | 403, 409 |
| `POST products/{id}/discontinue/` ⭑ | ADMIN | `CATALOG_ACTIVE` → `DISCONTINUED` | 200 | 403, 409 |

---

## 10. Dados mockados

### 10.1 Estratégia

Dois comandos, ambos **idempotentes e reproduzíveis**:

| Comando | Conteúdo | Uso |
|---|---|---|
| `seed_users` | Usuários e perfis demo (tabela 10.2) | Sempre; base para qualquer teste manual |
| `seed_perfumery` | Fornecedores, catálogo, cenários nomeados (10.5) e massa de volume (10.6) | Demonstração, testes manuais e carga leve |

Cuidados com a massa de dados:
- Gerar registros por **geradores** (um de cada vez) e gravar em **lotes** (padrão 500), mantendo o consumo de memória baixo (meta: abaixo de 60 MB, em máquina de 4 GB de RAM).
- Gravação em lote **não passa pelos serviços**. Por isso o seed deve reaplicar as mesmas regras puras (conversão para mg, códigos válidos, CAS com dígito verificador) e **gerar só estados coerentes**: nunca duas irritações numa amostra aberta, nunca avaliação duplicada na janela, fórmula em teste sempre com soma 100,00%.
- Datas relativas a "hoje", para amostras nunca nascerem vencidas por acidente.
- Mesma semente aleatória gera os mesmos dados.

### 10.2 Usuários demo (senha `SEED_DEMO_PASSWORD`, só para desenvolvimento)

| E-mail | Nome | Papel | Perfil |
|---|---|---|---|
| `admin@alquimia.com` | Roberto Almeida | ADMIN | setor `QUALIDADE` |
| `perfumista@alquimia.com` | Clara Mendes | PERFUMER | especialidade `FLORAL` |
| `perfumista2@alquimia.com` | Davi Nogueira | PERFUMER | especialidade `AMADEIRADO` |
| `tester1@alquimia.com` | Ana Beatriz | TESTER | pele `OLEOSA`, sensibilidade `MEDIA` |
| `tester2@alquimia.com` | Caio Ferreira | TESTER | pele `SECA`, sensibilidade `ALTA` |
| `tester3@alquimia.com` | Marina Lopes | TESTER | pele `MISTA`, sensibilidade `BAIXA`, alergia a `ALDEIDICO` |
| `inativo@alquimia.com` | Usuário Inativo | TESTER | conta desativada (testa RN-13) |

### 10.3 Fornecedores demo

| id | Nome | País | Formato | Confiabilidade |
|---|---|---|---|---|
| 1 | Grasse Aromatics | França | JSON | 4,80 |
| 2 | Brasil Verde Essências | Brasil | CSV | 4,20 |
| 3 | Orient Molecules | Índia | XML | 3,90 |

### 10.4 Matérias-primas demo (valores fictícios)

| Nome | CAS | Estado e quantidade | Densidade | Massa (mg) | IFRA máx. | Pirâmide | Família |
|---|---|---|---|---|---|---|---|
| Bergamota Calábria | 8007-75-8 | líquido, 500 ml | 0,8800 | 440.000 | 0,40 | `TOPO` | `CITRICO` |
| Limoneno | 138-86-3 | líquido, 1 L | 0,8400 | 840.000 | 5,00 | `TOPO` | `CITRICO` |
| Lavanda | 8000-28-0 | líquido, 250 ml | 0,8900 | 222.500 | 20,00 | `CORACAO` | `AROMATICO` |
| Rosa (óleo) | 8007-01-0 | líquido, 100 ml | 0,8600 | 86.000 | 6,00 | `CORACAO` | `FLORAL` |
| Hedione | 24851-98-7 | líquido, 2 L | 0,9980 | 1.996.000 | 30,00 | `CORACAO` | `FLORAL` |
| Patchouli | 8014-09-3 | líquido, 300 ml | 0,9600 | 288.000 | 10,00 | `FUNDO` | `AMADEIRADO` |
| Iso E Super | 54464-57-2 | líquido, 1 L | 0,9600 | 960.000 | 25,00 | `FUNDO` | `AMADEIRADO` |
| Vanilina | 121-33-5 | sólido, 2 kg | n/a | 2.000.000 | 10,00 | `FUNDO` | `GOURMAND` |
| Ambroxan | 6790-58-5 | sólido, 500 g | n/a | 500.000 | 15,00 | `FUNDO` | `ORIENTAL` |
| Etanol 96% (solvente) | 64-17-5 | líquido, 20 L | 0,8100 | 16.200.000 | 100,00 | `TOPO` | `AROMATICO` |

O solvente tem classificação neutra, irrelevante: sua função `BASE_SOLVENT` não entra na dominância (ver D4). Os números de CAS acima têm dígito verificador válido.

### 10.5 Cenários nomeados (para testes manuais, de aceitação e demonstração)

| Cenário | Estado | Descrição | O que valida |
|---|---|---|---|
| `F-PARCIAL` | `DRAFT` | Soma de 65,00% | Rascunho parcial; envio recusado com `INCOMPLETE_FORMULA_PERCENTAGE` |
| `F-COMPLETA-EDP` | `DRAFT` | Ver composição abaixo | Caminho feliz até teste |
| `F-DILUIDA` | `DRAFT` | 100,00%, mas só 12,00% de essências ativas em `EDP` | `CONCENTRATION_MISMATCH` |
| `F-TESTE-9` | `IN_TESTING` | 9 avaliações, agradabilidade média 4,3 | A 10ª libera a formalização |
| `F-TESTE-NOTA-BAIXA` | `IN_TESTING` | 12 avaliações, média 3,6 | `APPROVAL_CRITERIA_NOT_MET` |
| `F-TESTE-1-IRRITACAO` | `IN_TESTING` | 1 avaliação `IRRITATION` | A 2ª dispara a emergência |
| `F-TESTE-VENCIDA` | `IN_TESTING` | Amostra com `expires_at` ontem | `SAMPLE_CLOSED_OR_EXPIRED` |
| `F-APROVADA` | `APPROVED` | Com produto `CATALOG_ACTIVE` | Imutabilidade e `FORMULA_ALREADY_PROMOTED` |
| `F-ARQUIVADA` | `ARCHIVED` | Amostra fechada por arquivamento | Estados finais |
| `F-CLONE-V2` | `DRAFT` | Versão 2 de `F-COMPLETA-EDP`, com referência ao pai | Versionamento |

**Composição de `F-COMPLETA-EDP`** (e resultado esperado, bom para testar a análise):

| Ingrediente | % | Função |
|---|---|---|
| Bergamota | 0,40 | `ACTIVE_SCENT` (exatamente no teto IFRA) |
| Limoneno | 2,00 | `ACTIVE_SCENT` |
| Lavanda | 3,00 | `ACTIVE_SCENT` |
| Hedione | 5,00 | `ACTIVE_SCENT` |
| Patchouli | 3,00 | `ACTIVE_SCENT` |
| Iso E Super | 4,00 | `ACTIVE_SCENT` |
| Ambroxan | 0,60 | `FIXATIVE` |
| Etanol 96% | 82,00 | `BASE_SOLVENT` |

Resultado esperado: total 100,00%; essências ativas 17,40% (dentro da faixa `EDP`); pirâmide `TOPO` 13,79% · `CORACAO` 45,98% · `FUNDO` 40,23%; família dominante `AMADEIRADO` (7,00 de 17,40 ativos).

### 10.6 Massa de volume (padrão configurável)

| Entidade | Quantidade padrão | Observação |
|---|---|---|
| Fornecedores | 20 | |
| Matérias-primas | 5.000 | CAS gerados com dígito verificador válido |
| Testadores | 200 | |
| Fórmulas | 10.000 | ~8 ingredientes cada; distribuição realista entre estados |
| Amostras | 6.000 | Só de fórmulas em teste, aprovadas ou arquivadas |
| Avaliações | 60.000 | Até 4 por testador por amostra, sem repetir janela |

---

## 11. Estratégias de testes

### 11.1 Camadas

| Camada | O que testa | Banco? |
|---|---|---|
| **Regras puras** | Conversão, vocabulário, CAS, faixas, dominância, elegibilidade, emergência | Não |
| **Modelos e consultas** | Constraints, consultas nomeadas, métodos de estado | Sim |
| **Serviços** | Casos de uso: sucesso, cada erro, atomicidade, ordem das checagens | Sim |
| **Serializers** | Formato, faixas, campos somente leitura, **visão cega** | Mínimo |
| **Permissões e atores** | Matriz papel × ação; escopo por ator | Sim |
| **API (contrato)** | Status, envelope de erro, paginação, filtros, esquema OpenAPI | Sim |
| **Aceitação (fluxos)** | Ciclo completo: ingestão → fórmula → teste cego → produto | Sim |
| **Concorrência** | Corridas reais em PostgreSQL | Sim (PostgreSQL) |
| **Seeds e carga leve** | Comandos rodam, estados coerentes, memória sob controle | Sim |

### 11.2 Casos de borda obrigatórios por regra

| Regra | Casos |
|---|---|
| RN-01 / RN-18 | Cada unidade (`g`, `kg`, `ml`, `L`, `gotas`, gás); densidade ausente, zero e negativa; unidade incompatível com o estado; quantidade 0; arredondamento no meio |
| RN-19 | IFRA 0,00 · 0,01 · 100,00 · 100,01 |
| RN-02 | CAS bem formado, com dígito errado, mal formatado, ausente |
| RN-20 | Cada sinônimo mapeado; termo desconhecido |
| RN-03 | Percentual igual ao teto (passa); teto + 0,01 (falha); várias violações listadas juntas; nada gravado em caso de falha |
| RN-25 | Soma 100,00 em rascunho (passa); 100,01 (falha); matéria-prima repetida; percentual 0 |
| RN-04 | 99,99 · 100,00 · 100,01 |
| RN-05 | Limite inferior e superior de **cada** categoria; um centésimo fora de cada |
| RN-06 | Edição em `IN_TESTING`, `APPROVED`, `ARCHIVED`; por quem não é criador |
| RN-07 | Varredura da resposta do TESTER: nenhum campo proibido em qualquer nível |
| RN-08 | Mesma janela duas vezes; janelas diferentes; testadores diferentes na mesma janela; janela 2h |
| RN-30 | Scores 0, 1, 5, 6; reação inválida |
| RN-31 | Véspera, dia exato e dia seguinte de `expires_at` (relógio injetado) |
| RN-09 | 1 irritação (nada); 2ª (fecha, rebaixa, alerta); 2 `MILD_REDNESS` (nada); duas simultâneas; avaliação seguinte recusada |
| RN-10 | 9 e 10 avaliações; média 3,99 e 4,00; irritação 0, 1 e 2 |
| RN-11 | Segundo produto para a mesma fórmula; duas formalizações simultâneas |
| RN-34 | Falha no meio (ex.: SKU duplicado): nada muda (fórmula continua `IN_TESTING`, amostra aberta) |

### 11.3 Estratégias específicas
- **Parametrização** de tabelas (unidades, faixas, janelas, matriz de permissões) para cobrir tudo sem repetir teste.
- **Teste da matriz de permissões** gerado a partir da tabela 2.6: cada linha vira casos por papel, esperando 403, 404 ou sucesso.
- **Contrato negativo da cegueira:** garantir a **ausência** de campos, não só a presença dos permitidos.
- **Relógio injetável** para validade, "hoje" e mês; nunca depender do dia da execução.
- **Atomicidade:** forçar falha no meio do caso de uso e verificar que nada persiste.
- **Concorrência:** execuções paralelas contra PostgreSQL; o SQLite não reproduz bloqueio de linha, então esses testes são marcados e pulados sem PostgreSQL.
- **Envelope de erro em toda parte:** teste que erros de validação, autenticação, permissão, 404 e 500 seguem o mesmo formato.
- **Migrações:** verificar que não há migração pendente.
- **Portões de qualidade:** linter limpo e tipagem checada antes de merge.

### 11.4 Organização
- Testes de cada contexto ao lado dele, espelhando as camadas; aceitação na pasta raiz de testes.
- Nome do teste descreve regra e resultado (ex.: "envio com soma 99,99 é recusado").
- Construtores de dados de teste (fábricas) com padrões sensatos; cada teste monta seu cenário, sem depender de dados deixados por outro.
- Marcas por tema (auth, materiais, fórmulas, sensorial, produtos, concorrência, aceitação) para rodar por partes.
- Meta: regras de negócio com cobertura total; o resto, boa cobertura sem perseguir número.

---

## 12. Roteiro de construção, passo a passo

Cada passo termina em algo verificável. Faça commits pequenos.

| # | Passo | Entregas | Pronto quando |
|---|---|---|---|
| 1 | **Fundação** | Estrutura de pastas, ambiente adaptativo (SQLite/PostgreSQL, memória/Redis), Makefile, compose, linter, pytest, `health`, OpenAPI | Sobe local e em container; health responde |
| 2 | **Núcleo comum** | Constantes, hierarquia de exceções, tradutor para o envelope de erro, paginação padrão, base de modelos com datas, relógio e gerador de códigos | 404 e 500 saem no envelope; paginação testada |
| 3 | **Usuário e perfil** | Modelo com e-mail e papel, perfil, regras de coerência, `seed_users` | Usuários por papel criados; unicidade e coerência testadas |
| 4 | **Autenticação** | Login por e-mail, refresh, `users/me/`, respostas 401 padronizadas | Fluxo de sessão completo, incluindo conta inativa |
| 5 | **Autorização** | Matriz de permissões, permissões pequenas, atores com escopo | Teste parametrizado da matriz passa nas rotas existentes |
| 6 | **Fornecedor e matéria-prima: modelos** | Modelos, enumerações, constraints, migrações, admin somente leitura | Cria e consulta pelo shell/admin |
| 7 | **Motor de normalização** | Unidades, vocabulário, CAS, arredondamento, tudo puro | Tabela de casos de borda (11.2) 100% verde, sem banco |
| 8 | **Ingestão e catálogo** | Serviço de ingestão, rota de ingestão, listagem com filtros e paginação, imutabilidade | RN-01 a RN-22 cobertas; TESTER barrado |
| 9 | **Fórmula em rascunho** | Modelos, criar, cabeçalho, substituição de ingredientes (IFRA, soma ≤ 100, sem repetição), bloqueio por estado, visibilidade | Rascunho editável só pelo criador; IFRA coberto |
| 10 | **Análise de dominância** | Analisador puro + totais derivados nas respostas | Resultado de `F-COMPLETA-EDP` bate com 10.5 |
| 11 | **Envio para teste, clone e arquivo** | Validações 100% e faixas, geração de amostra cega, clonagem, arquivamento, transições | Fluxo `DRAFT → IN_TESTING` completo e atômico |
| 12 | **Amostra e avaliação** | Modelos, visão cega, validação, unicidade por janela, expiração | Duplicata dá 409; vencida dá 403; resposta cega sem campos proibidos |
| 13 | **Gatilho de emergência** | Fechamento, rebaixamento, alerta, auditoria de bloqueadas, concorrência | Duas irritações, mesmo simultâneas, fecham uma vez só |
| 14 | **Resumo e produto** | Resumo agregado, elegibilidade com checklist, formalização atômica, ciclo do produto | Bordas de RN-10/11/34 cobertas |
| 15 | **Administração e complementos** | Usuários, fornecedores, listagens de fórmulas/amostras, histórico do testador | Matriz 2.6 inteira implementada |
| 16 | **Seeds de volume** | `seed_perfumery` com geradores e lotes, cenários nomeados | Carga padrão roda sob o limite de memória; estados coerentes |
| 17 | **Qualidade final** | OpenAPI revisado, aceitação ponta a ponta, linter, README com decisões D1–D12 | Um desconhecido sobe e testa só pelo README |
| 18 | **Frontend (Vue)** | Login, rotas por papel, telas por perfil, interceptor para o envelope de erro | Fluxo completo usando a API real |

---

## 13. Decisões em aberto e inconsistências dos documentos originais

Ao cruzar os quatro documentos apareceram pontos que precisam de uma escolha sua. Registre a decisão no README.

| # | Questão | Recomendação |
|---|---|---|
| D1 | `density` é obrigatória no modelo, mas só faz sentido para líquido e gás | Opcional para sólido; obrigatória e > 0 para os demais |
| D2 | "Fator de conversão" do gás não está definido (psi não é volume) | Usar o mesmo campo de densidade como fator e a mesma fórmula do líquido; documentar a unidade |
| D3 | IFRA "estritamente entre 0,01 e 100,00" (fluxo) × "intervalo 0,01 a 100,00" (contrato) | Inclusivo nas duas pontas (o contrato prevalece) |
| D4 | Base da dominância não definida; o exemplo do contrato é incoerente (TOPO 2,22 bate com "só ativos", mas CORACAO e FUNDO somam mais do que os ingredientes do payload permitem). Solvente exige pirâmide/família não nulas | Calcular só sobre `ACTIVE_SCENT`; corrigir os exemplos; classificação do solvente neutra e ignorada |
| D5 | Uma fórmula pode ter várias amostras (rebaixada e reenviada), mas o resumo fala em "a amostra" | Contar só a amostra mais recente; reenvio sempre gera amostra nova; amostras fechadas permanecem fechadas |
| D6 | Perfumista vê fórmulas de outros? Pode clonar a de outro? | Vê e clona só as próprias; ADMIN vê todas |
| D7 | RN-10 diz "zero alertas" e "irritação < 2" ao mesmo tempo | Seguir o limiar formal (< 2), que é o mesmo do gatilho de emergência |
| D8 | "Sinalizar alerta crítico" não define mecanismo | Registrar motivo e data de fechamento na amostra e expor em listagem filtrável; notificação ativa fica para evolução |
| D9 | `standardized_mass_mg` é "quantidade disponível", mas nada a consome | Sem baixa de estoque no MVP; evolução futura |
| D10 | Geração dos códigos (`MP-AAAA-NNNN`, `FRM-NNNN`, `SMP-NNNNX`) não definida | Sequenciais para matéria-prima e fórmula; **aleatório** para o código cego (não pode deduzir a fórmula); tolerar colisão com nova tentativa |
| D11 | Idiomas misturados (valores em português como `TOPO`, status em inglês) | Manter os valores do contrato; código em inglês; mensagens em português |
| D12 | `known_allergies` do testador não participa de nenhuma regra | Dado informativo no MVP; cruzar com famílias olfativas é evolução |
| D13 | Exemplo de validade no contrato (`2026-01-13`) já passou | Mocks sempre com datas relativas a "hoje" |
