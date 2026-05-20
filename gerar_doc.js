const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  HeadingLevel, AlignmentType, BorderStyle, WidthType, ShadingType,
  LevelFormat, PageNumber, Header, Footer, ExternalHyperlink,
  PageBreak, VerticalAlign
} = require("docx");
const fs = require("fs");

// ── Cores ──────────────────────────────────────────────────────────────────
const AZUL      = "1F4E79";
const AZUL_CLARO = "2E75B6";
const CINZA_HD  = "D6E4F0";
const CINZA_LN  = "EBF3FB";
const VERDE     = "1E7145";
const VERDE_CLR = "C6EFCE";
const BRANCO    = "FFFFFF";

// ── Bordas padrão de tabela ────────────────────────────────────────────────
const borda = (cor = "BBBBBB") => ({ style: BorderStyle.SINGLE, size: 1, color: cor });
const bordas = (cor = "BBBBBB") => ({ top: borda(cor), bottom: borda(cor), left: borda(cor), right: borda(cor) });

// ── Helpers de parágrafo ───────────────────────────────────────────────────
const titulo = (txt) => new Paragraph({
  heading: HeadingLevel.HEADING_1,
  spacing: { before: 320, after: 160 },
  children: [new TextRun({ text: txt, bold: true, color: AZUL, size: 32, font: "Arial" })]
});

const subtitulo = (txt) => new Paragraph({
  heading: HeadingLevel.HEADING_2,
  spacing: { before: 240, after: 120 },
  children: [new TextRun({ text: txt, bold: true, color: AZUL_CLARO, size: 26, font: "Arial" })]
});

const corpo = (txt, opts = {}) => new Paragraph({
  spacing: { before: 80, after: 80 },
  children: [new TextRun({ text: txt, size: 22, font: "Arial", ...opts })]
});

const bullet = (txt, negrito = false) => new Paragraph({
  numbering: { reference: "bullets", level: 0 },
  spacing: { before: 60, after: 60 },
  children: [new TextRun({ text: txt, size: 22, font: "Arial", bold: negrito })]
});

const espacador = () => new Paragraph({ spacing: { before: 80, after: 80 }, children: [new TextRun("")] });

// ── Linha da tabela de requisitos ──────────────────────────────────────────
const linhaReq = (requisito, atendido, como, ehCabecalho = false) => {
  const sombreado = ehCabecalho
    ? { fill: AZUL, type: ShadingType.CLEAR }
    : { fill: atendido === "SIM" ? VERDE_CLR : CINZA_LN, type: ShadingType.CLEAR };

  const corTexto = ehCabecalho ? BRANCO : "000000";
  const bold = ehCabecalho;

  const celula = (txt, w) => new TableCell({
    borders: bordas("AAAAAA"),
    shading: sombreado,
    width: { size: w, type: WidthType.DXA },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    verticalAlign: VerticalAlign.CENTER,
    children: [new Paragraph({
      children: [new TextRun({ text: txt, size: 20, font: "Arial", bold, color: corTexto })]
    })]
  });

  return new TableRow({ children: [celula(requisito, 3800), celula(atendido, 1000), celula(como, 4560)] });
};

// ── Tabela de requisitos ───────────────────────────────────────────────────
const tabelaReq = (linhas) => new Table({
  width: { size: 9360, type: WidthType.DXA },
  columnWidths: [3800, 1000, 4560],
  rows: [
    linhaReq("Requisito", "Status", "Como foi atendido", true),
    ...linhas.map(([r, s, c]) => linhaReq(r, s, c))
  ]
});

// ══════════════════════════════════════════════════════════════════════════
// DOCUMENTO
// ══════════════════════════════════════════════════════════════════════════
const doc = new Document({
  numbering: {
    config: [{
      reference: "bullets",
      levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 720, hanging: 360 } } } }]
    }]
  },
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 32, bold: true, font: "Arial", color: AZUL },
        paragraph: { spacing: { before: 320, after: 160 }, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 26, bold: true, font: "Arial", color: AZUL_CLARO },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
    ]
  },

  sections: [{
    properties: {
      page: {
        size: { width: 11906, height: 16838 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    headers: {
      default: new Header({
        children: [new Paragraph({
          border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: AZUL_CLARO, space: 1 } },
          spacing: { before: 0, after: 160 },
          children: [
            new TextRun({ text: "FIAP PosTech — Hackathon 12SOAT + 6IADT", size: 18, font: "Arial", color: AZUL, bold: true }),
            new TextRun({ text: "   |   Documentacao de Conformidade", size: 18, font: "Arial", color: "666666" })
          ]
        })]
      })
    },
    footers: {
      default: new Footer({
        children: [new Paragraph({
          border: { top: { style: BorderStyle.SINGLE, size: 6, color: AZUL_CLARO, space: 1 } },
          alignment: AlignmentType.RIGHT,
          spacing: { before: 160 },
          children: [
            new TextRun({ text: "Pagina ", size: 18, font: "Arial", color: "666666" }),
            new TextRun({ children: [PageNumber.CURRENT], size: 18, font: "Arial", color: "666666" })
          ]
        })]
      })
    },

    children: [

      // ── CAPA ────────────────────────────────────────────────────────────
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 1440, after: 0 },
        children: [new TextRun({ text: "HACKATHON FIAP POSTECH", size: 52, bold: true, font: "Arial", color: AZUL })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 0 },
        children: [new TextRun({ text: "12SOAT + 6IADT", size: 36, bold: true, font: "Arial", color: AZUL_CLARO })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 480, after: 0 },
        children: [new TextRun({ text: "DOCUMENTACAO DE CONFORMIDADE", size: 32, font: "Arial", color: "444444" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 0 },
        children: [new TextRun({ text: "Analise Automatica de Diagramas de Arquitetura com IA", size: 26, font: "Arial", color: "666666", italics: true })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 1440, after: 0 },
        children: [new TextRun({ text: "Aluno: Vinicius Aragao", size: 24, font: "Arial", color: "444444" })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 0 },
        children: [new TextRun({ text: "GitHub: github.com/vinicius025/hackaton-fiap", size: 22, font: "Arial", color: AZUL_CLARO })]
      }),
      new Paragraph({
        alignment: AlignmentType.CENTER,
        spacing: { before: 120, after: 0 },
        children: [new TextRun({ text: "Maio de 2026", size: 22, font: "Arial", color: "666666" })]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ── 1. DESCRICAO DO PROJETO ─────────────────────────────────────────
      titulo("1. Descricao do Projeto"),
      corpo("O projeto FIAP Secure Systems e um sistema back-end de analise automatica de diagramas de arquitetura de software utilizando Inteligencia Artificial (GPT-4o Vision da OpenAI)."),
      espacador(),
      corpo("O sistema permite que o usuario envie um diagrama (imagem PNG, JPG, WEBP ou PDF) e receba automaticamente um relatorio tecnico estruturado contendo:"),
      bullet("Resumo da arquitetura identificada"),
      bullet("Lista de componentes detectados"),
      bullet("Riscos arquiteturais classificados por severidade (ALTO, MEDIO, BAIXO)"),
      bullet("Recomendacoes de melhoria classificadas por prioridade (ALTA, MEDIA, BAIXA)"),
      espacador(),
      corpo("O sistema foi construido com 3 microsservicos independentes em Python 3.11 + FastAPI, comunicando-se de forma assincrona via RabbitMQ, com persistencia em PostgreSQL e toda a infraestrutura containerizada com Docker Compose."),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 2. REQUISITOS FUNCIONAIS ────────────────────────────────────────
      titulo("2. Requisitos Funcionais — Comprovacao"),
      corpo("Todos os requisitos funcionais obrigatorios do enunciado foram implementados:"),
      espacador(),

      tabelaReq([
        ["Upload de diagrama (imagem ou PDF)",
         "SIM",
         "Rota POST /uploads no upload-service. Aceita PNG, JPG, JPEG, WEBP e PDF. Valida tipo (HTTP 415) e tamanho maximo de 20MB (HTTP 413)."],
        ["Criacao de processo de analise",
         "SIM",
         "Ao receber o arquivo, o upload-service cria um registro na tabela 'analyses' no PostgreSQL com UUID unico e retorna o analysis_id imediatamente ao cliente."],
        ["Consulta de status: RECEIVED",
         "SIM",
         "Status inicial atribuido no momento do upload. Disponivel via GET /uploads/{id}/status."],
        ["Consulta de status: PROCESSING",
         "SIM",
         "Atribuido pelo processing-service via PUT /uploads/{id}/status ao iniciar a analise da IA."],
        ["Consulta de status: ANALYZED",
         "SIM",
         "Atribuido pelo processing-service apos salvar o relatorio com sucesso no reports-service."],
        ["Consulta de status: ERROR",
         "SIM",
         "Atribuido automaticamente se qualquer etapa falhar, com mensagem de erro registrada no campo error_msg."],
        ["Relatorio com componentes identificados",
         "SIM",
         "Campo 'componentes' no relatorio final: lista de objetos com nome, tipo e descricao de cada componente detectado."],
        ["Relatorio com riscos arquiteturais",
         "SIM",
         "Campo 'riscos' no relatorio: lista com severidade (ALTO/MEDIO/BAIXO), titulo e descricao de cada risco."],
        ["Relatorio com recomendacoes",
         "SIM",
         "Campo 'recomendacoes': lista com prioridade (ALTA/MEDIA/BAIXA), titulo e descricao de cada recomendacao."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 3. REQUISITOS TECNICOS SOAT ─────────────────────────────────────
      titulo("3. Requisitos Tecnicos — Arquitetura de Software (SOAT)"),

      subtitulo("3.1 Arquitetura baseada em microsservicos"),
      corpo("O sistema possui 3 microsservicos com responsabilidades distintas e isoladas:"),
      espacador(),
      tabelaReq([
        ["Cabecalho", "Porta", "Responsabilidade"],
        ["upload-service", ":8001", "Recebe o arquivo, valida, salva no disco e publica mensagem na fila RabbitMQ."],
        ["processing-service", "interno", "Worker assincrono: consome a fila, chama o GPT-4o Vision, envia o resultado ao reports-service."],
        ["reports-service", ":8003", "Armazena e serve os relatorios gerados pela IA via REST."],
      ].map(([r, s, c]) => [r, s, c])),

      espacador(),
      subtitulo("3.2 Comunicacao REST + fluxo assincrono"),
      tabelaReq([
        ["API REST (HTTP)",
         "SIM",
         "Todas as rotas publicas sao REST: POST /uploads, GET /uploads/{id}/status, GET /reports/{id}, POST /reports. Documentacao automatica via FastAPI (Swagger em /docs)."],
        ["Fluxo assincrono com fila",
         "SIM",
         "RabbitMQ com fila 'diagrams.pending'. O upload-service publica a mensagem e retorna imediatamente. O processing-service consome de forma assincrona, sem bloquear o cliente."],
        ["Mensagens persistentes",
         "SIM",
         "Mensagens publicadas com delivery_mode=PERSISTENT — nao se perdem em caso de reinicio do RabbitMQ."],
      ]),

      espacador(),
      subtitulo("3.3 Clean Architecture"),
      corpo("Cada microsservico segue separacao em camadas:"),
      bullet("main.py — camada de interface (rotas HTTP / entry point do worker)"),
      bullet("service.py / analyzer.py / consumer.py — camada de aplicacao (regras de negocio)"),
      bullet("models.py — camada de infraestrutura (banco de dados / ORM SQLAlchemy)"),
      bullet("publisher.py — camada de infraestrutura (mensageria RabbitMQ)"),

      espacador(),
      subtitulo("3.4 Banco de dados proprio por servico"),
      tabelaReq([
        ["upload-service", "SIM", "PostgreSQL exclusivo (upload-db, porta 5433). Tabela 'analyses' com id, filename, file_path, status, error_msg, timestamps."],
        ["reports-service", "SIM", "PostgreSQL exclusivo (reports-db, porta 5434). Tabela 'reports' com resumo, componentes, riscos, recomendacoes em JSON."],
        ["processing-service", "SIM", "Nao possui banco proprio — e um worker stateless, sem necessidade de persistencia propria."],
      ]),

      espacador(),
      subtitulo("3.5 Testes automatizados por servico"),
      tabelaReq([
        ["upload-service/tests/test_service.py", "SIM", "Testes unitarios das funcoes save_file, create_analysis, update_status com mocks do banco."],
        ["processing-service/tests/test_analyzer.py", "SIM", "Testes unitarios do analyzer: conversao de imagem para base64, extracao de JSON da resposta da IA, tratamento de erro."],
        ["reports-service/tests/test_reports.py", "SIM", "Testes unitarios das rotas POST /reports e GET /reports/{id} com banco em memoria."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 4. REQUISITOS IA ─────────────────────────────────────────────────
      titulo("4. Requisitos Tecnicos — Inteligencia Artificial (IADT)"),

      subtitulo("4.1 Abordagem escolhida"),
      corpo("O sistema utiliza LLM (GPT-4o Vision) para geracao de relatorio tecnico estruturado, com implementacao de guardrails para controle de entrada, saida e mitigacao de alucinacoes — conforme opcao prevista no enunciado."),

      espacador(),
      subtitulo("4.2 Pipeline de IA"),
      tabelaReq([
        ["Etapa", "Status", "Descricao"],
        ["1. Recepcao", "SIM", "Upload-service recebe o arquivo, valida tipo e tamanho, salva no volume compartilhado Docker."],
        ["2. Enfileiramento", "SIM", "Mensagem publicada no RabbitMQ com analysis_id, file_path e content_type."],
        ["3. Pre-processamento", "SIM", "Processing-service converte o arquivo para base64. PDFs sao renderizados com PyMuPDF. Imagens normalizadas para PNG com Pillow."],
        ["4. Chamada a IA", "SIM", "GPT-4o Vision chamado via SDK OpenAI com system_prompt + user_prompt + imagem em base64 (detail: high)."],
        ["5. Validacao da saida", "SIM", "Guardrail: expressao regular extrai o JSON da resposta, ignorando texto extra. Se nao encontrar JSON valido, lanca excecao e marca analise como ERROR."],
        ["6. Persistencia", "SIM", "Resultado salvo no reports-service via POST /reports. Status atualizado para ANALYZED."],
      ]),

      espacador(),
      subtitulo("4.3 Guardrails implementados"),
      corpo("Controle de entrada:"),
      bullet("Validacao de tipo MIME (PNG, JPG, WEBP, PDF) — rejeita outros formatos com HTTP 415"),
      bullet("Validacao de tamanho maximo de 20MB — rejeita com HTTP 413"),
      bullet("System prompt que instrui a IA a nao inventar componentes: 'Nao invente componentes que nao estao no diagrama'"),
      espacador(),
      corpo("Controle de saida:"),
      bullet("User prompt define schema JSON exato que a IA deve preencher"),
      bullet("Expressao regular re.search(r'\\{.*\\}', raw, re.DOTALL) extrai apenas o JSON, ignorando texto livre"),
      bullet("json.loads() valida que a resposta e JSON sintaticamente correto"),
      bullet("Schema fixo com campos obrigatorios: resumo, componentes, riscos, recomendacoes"),
      espacador(),
      corpo("Mitigacao de alucinacoes:"),
      bullet("Severidade dos riscos restrita a: ALTO, MEDIO ou BAIXO"),
      bullet("Prioridade das recomendacoes restrita a: ALTA, MEDIA ou BAIXA"),
      bullet("System prompt: 'Responda SOMENTE com um JSON valido, sem texto extra'"),

      espacador(),
      subtitulo("4.4 Justificativa da abordagem"),
      corpo("O GPT-4o Vision foi escolhido por ser o modelo multimodal mais capaz disponivel para analise de imagens complexas. Diagramas de arquitetura possuem simbolos, setas, caixas e textos que exigem compreensao visual avancada — tarefa que modelos Vision LLM executam com alta precisao sem necessidade de treinamento especifico."),

      espacador(),
      subtitulo("4.5 Limitacoes do modelo"),
      bullet("Diagramas muito grandes ou com resolucao baixa podem resultar em componentes nao identificados"),
      bullet("O modelo pode nao reconhecer simbolos proprietarios ou notacoes muito especificas"),
      bullet("O custo por analise depende do numero de tokens consumidos (imagem + resposta)"),
      bullet("A qualidade do relatorio depende da clareza visual do diagrama enviado"),
      bullet("Sem historico de analises anteriores — cada analise e independente"),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 5. INTEGRACAO IA + SISTEMA ───────────────────────────────────────
      titulo("5. Integracao IA + Sistema"),
      tabelaReq([
        ["Como a IA e acionada",
         "SIM",
         "O processing-service consome a mensagem da fila RabbitMQ, chama analyzer.analyze_diagram(file_path, content_type) que executa a chamada ao GPT-4o Vision."],
        ["Como o sistema trata falhas da IA",
         "SIM",
         "Bloco try/except no process_message(): qualquer excecao (timeout, JSON invalido, erro da API) atualiza o status para ERROR com a mensagem de erro registrada no banco."],
        ["Como o resultado e persistido",
         "SIM",
         "O resultado JSON e enviado via POST /reports ao reports-service, que salva na tabela 'reports' do PostgreSQL com o analysis_id como chave de consulta."],
        ["Como o relatorio e gerado",
         "SIM",
         "O usuario consulta GET /reports/{analysis_id} no reports-service e recebe o JSON completo com resumo, componentes, riscos e recomendacoes."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 6. INFRAESTRUTURA ────────────────────────────────────────────────
      titulo("6. Infraestrutura e DevOps"),
      tabelaReq([
        ["Docker",
         "SIM",
         "Cada microsservico possui Dockerfile proprio com imagem python:3.11-slim, instalacao de dependencias via requirements.txt e configuracao de CMD."],
        ["Docker Compose",
         "SIM",
         "docker-compose.yml orquestra 5 containers: rabbitmq, upload-db, reports-db, upload-service, processing-service, reports-service. Volumes compartilhados e healthchecks configurados."],
        ["Ordem de inicializacao",
         "SIM",
         "depends_on com condition: service_healthy garante que os bancos e o RabbitMQ estejam prontos antes dos microsservicos subirem."],
        ["Pipeline CI/CD — Build",
         "SIM",
         ".github/workflows/ci-cd.yml executa build das imagens Docker em cada push."],
        ["Pipeline CI/CD — Testes",
         "SIM",
         "Pipeline executa pytest em todos os servicos automaticamente."],
        ["Pipeline CI/CD — Deploy",
         "SIM",
         "Pipeline configurado para deploy local via Docker Compose."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 7. QUALIDADE ─────────────────────────────────────────────────────
      titulo("7. Qualidade e Observabilidade"),
      tabelaReq([
        ["Logs estruturados",
         "SIM",
         "Todos os servicos usam logging com formato JSON: {time, level, service, msg}. Cada acao relevante (upload, publicacao, processamento, erro) e registrada."],
        ["Tratamento de erros",
         "SIM",
         "Erros HTTP com codigos corretos (404, 413, 415). Erros de IA capturados e registrados com status ERROR. Erros de banco tratados com rollback automatico do SQLAlchemy."],
        ["Testes unitarios",
         "SIM",
         "3 arquivos de testes: test_service.py, test_analyzer.py, test_reports.py. Executados via pytest com mocks para banco e IA."],
        ["README explicativo",
         "SIM",
         "README.md com: descricao do problema, arquitetura proposta, fluxo da solucao, instrucoes de execucao, secao de seguranca e diagrama de arquitetura."],
        ["Diagrama de arquitetura",
         "SIM",
         "diagrama_solucao.png gerado via script Python (gerar_diagrama_solucao.py) com matplotlib, mostrando os 3 microsservicos, RabbitMQ, bancos e o fluxo completo."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 8. ENTREGAVEIS ───────────────────────────────────────────────────
      titulo("8. Entregaveis"),
      tabelaReq([
        ["Codigo-fonte",
         "SIM",
         "Repositorio publico: github.com/vinicius025/hackaton-fiap com todo o codigo dos 3 microsservicos."],
        ["Dockerfile por servico",
         "SIM",
         "upload-service/Dockerfile, processing-service/Dockerfile, reports-service/Dockerfile."],
        ["docker-compose.yml",
         "SIM",
         "Arquivo na raiz do repositorio. Sobe todo o ambiente com um unico comando: docker compose up."],
        ["Pipeline de CI/CD",
         "SIM",
         ".github/workflows/ci-cd.yml com jobs de build e test automatizados."],
        ["README completo",
         "SIM",
         "README.md com descricao do problema, arquitetura, fluxo da solucao e instrucoes de execucao passo a passo."],
        ["Diagrama de arquitetura",
         "SIM",
         "diagrama_solucao.png incluido no repositorio e referenciado no README."],
        ["Secao de Seguranca",
         "SIM",
         "Secao dedicada no README descrevendo: validacao de entradas, guardrails da IA, tratamento de falhas, comunicacao segura entre servicos e principais riscos."],
        ["Video de apresentacao",
         "PENDENTE",
         "Video de ate 15 minutos demonstrando arquitetura, fluxo completo, upload, processamento e relatorio gerado."],
      ]),

      espacador(),
      new Paragraph({ children: [new PageBreak()] }),

      // ── 9. SEGURANCA ─────────────────────────────────────────────────────
      titulo("9. Seguranca"),

      subtitulo("9.1 Validacao e tratamento de entradas"),
      bullet("Whitelist de tipos MIME aceitos: image/png, image/jpeg, image/webp, application/pdf"),
      bullet("Limite de 20MB por arquivo com rejeicao HTTP 413"),
      bullet("Nomes de arquivos nao sao usados diretamente — substituidos por UUID gerado internamente"),
      bullet("Chave de API OpenAI armazenada em variavel de ambiente (.env), nunca no codigo-fonte"),
      bullet("Arquivo .env listado no .gitignore — nunca enviado ao repositorio"),

      espacador(),
      subtitulo("9.2 Controle da IA"),
      bullet("System prompt explicito que restringe o comportamento do modelo"),
      bullet("Schema de saida fixo — a IA nao pode retornar formato livre"),
      bullet("Guardrail de extracao com regex — ignora texto extra fora do JSON"),
      bullet("Validacao com json.loads() — rejeita respostas malformadas"),
      bullet("Campos de severidade e prioridade com valores fixos no prompt"),

      espacador(),
      subtitulo("9.3 Tratamento de falhas"),
      bullet("Qualquer excecao no processamento e capturada e registrada — o sistema nunca trava"),
      bullet("Status ERROR com mensagem descritiva permite rastreabilidade de falhas"),
      bullet("Mensagens RabbitMQ sao confirmadas (ack) apenas apos processamento bem-sucedido"),
      bullet("Comunicacao interna via rede Docker isolada — servicos nao expostos diretamente"),

      espacador(),
      subtitulo("9.4 Riscos e limitacoes conhecidos"),
      bullet("Sem autenticacao nas rotas — qualquer pessoa com acesso ao host pode usar a API"),
      bullet("Sem rate limiting — vulneravel a abuso de requisicoes em massa"),
      bullet("Sem HTTPS configurado — adequado apenas para ambiente local/desenvolvimento"),
      bullet("A chave OpenAI exposta no .env do servidor pode ser comprometida se o host for invadido"),

      espacador(),

      // ── CONCLUSAO ────────────────────────────────────────────────────────
      new Paragraph({ children: [new PageBreak()] }),
      titulo("10. Conclusao"),
      corpo("O projeto atende a todos os requisitos funcionais e tecnicos exigidos pelo enunciado do Hackathon FIAP PosTech (12SOAT + 6IADT), com excecao do video de apresentacao que esta pendente de gravacao."),
      espacador(),
      corpo("O sistema demonstra na pratica a integracao entre arquitetura de microsservicos (SOAT) e inteligencia artificial aplicada (IADT), entregando um MVP funcional, testavel e executavel com um unico comando Docker."),
      espacador(),
      corpo("Repositorio GitHub:", { bold: true }),
      new Paragraph({
        spacing: { before: 80, after: 80 },
        children: [new ExternalHyperlink({
          link: "https://github.com/vinicius025/hackaton-fiap",
          children: [new TextRun({
            text: "https://github.com/vinicius025/hackaton-fiap",
            size: 22, font: "Arial", color: AZUL_CLARO, underline: {}
          })]
        })]
      }),
    ]
  }]
});

// ── Gera o arquivo ─────────────────────────────────────────────────────────
Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("C:\\Users\\contv\\hackaton-fiap\\Documentacao_Conformidade_Hackathon.docx", buffer);
  console.log("Documento gerado com sucesso!");
});
