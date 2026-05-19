import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

fig, ax = plt.subplots(figsize=(16, 20))
ax.set_xlim(0, 16)
ax.set_ylim(0, 20)
ax.axis('off')
fig.patch.set_facecolor('#0d1117')
ax.set_facecolor('#0d1117')


def box(ax, x, y, w, h, title, sub="", color="#1f6feb", fontsize=9):
    r = FancyBboxPatch((x - w/2, y - h/2), w, h,
                       boxstyle="round,pad=0.1,rounding_size=0.25",
                       facecolor=color, edgecolor="#ffffff22", linewidth=1.5, zorder=3)
    ax.add_patch(r)
    dy = 0.18 if sub else 0
    ax.text(x, y + dy, title, ha='center', va='center',
            fontsize=fontsize, fontweight='bold', color='white', zorder=4)
    if sub:
        ax.text(x, y - 0.22, sub, ha='center', va='center',
                fontsize=7, color='#aaaaaa', zorder=4)


def arrow_down(ax, x, y_from, y_to, label="", color='#58a6ff'):
    ax.annotate("", xy=(x, y_to), xytext=(x, y_from),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0), zorder=2)
    if label:
        ax.text(x + 0.25, (y_from + y_to) / 2, label,
                ha='left', va='center', fontsize=7.5, color=color, zorder=4)


def arrow_right(ax, x_from, x_to, y, label="", color='#58a6ff'):
    ax.annotate("", xy=(x_to, y), xytext=(x_from, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0), zorder=2)
    if label:
        ax.text((x_from + x_to) / 2, y + 0.2, label,
                ha='center', va='bottom', fontsize=7.5, color=color, zorder=4)


def arrow_left(ax, x_from, x_to, y, label="", color='#58a6ff'):
    ax.annotate("", xy=(x_to, y), xytext=(x_from, y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.0), zorder=2)
    if label:
        ax.text((x_from + x_to) / 2, y + 0.2, label,
                ha='center', va='bottom', fontsize=7.5, color=color, zorder=4)


def divider(ax, y, label):
    ax.plot([0.5, 15.5], [y, y], color='#21262d', lw=1, zorder=1)
    ax.text(0.3, y + 0.1, label, fontsize=7, color='#484f58', va='bottom')


def badge(ax, x, y, text, color='#1f6feb'):
    ax.text(x, y, text, ha='center', va='center', fontsize=7, color='white',
            fontweight='bold', zorder=5,
            bbox=dict(boxstyle='round,pad=0.25', facecolor=color, edgecolor='none'))


# ─── Título ───────────────────────────────────────────────────────────────────
ax.text(8, 19.4, "FIAP Secure Systems", ha='center', fontsize=16,
        fontweight='bold', color='white')
ax.text(8, 18.95, "Arquitetura da Solução MVP — Análise de Diagramas com IA",
        ha='center', fontsize=10, color='#8b949e')

# ─── Linha do tempo / fluxo ───────────────────────────────────────────────────

# ── BLOCO 1: Cliente ──────────────────────────────────────────────────────────
divider(ax, 18.5, "CLIENTE")
box(ax, 8, 17.9, 5, 0.9, "Cliente / Ferramenta HTTP",
    "Postman  ·  curl  ·  Navegador", color='#21262d')

arrow_down(ax, 8, 17.45, 16.75, "POST /api/v1/diagramas  (multipart/form-data)")

# ── BLOCO 2: API Gateway ──────────────────────────────────────────────────────
divider(ax, 17.1, "API GATEWAY  :8000")
box(ax, 8, 16.4, 9, 1.1, "API Gateway",
    "Valida tipo (PNG/JPG/PDF) e tamanho (max 20MB)  ·  Roteia requisicoes  ·  Limite de Taxa",
    color='#1f6feb', fontsize=10)

arrow_down(ax, 8, 15.85, 15.15, "arquivo validado")

# ── BLOCO 3: Upload Service ───────────────────────────────────────────────────
divider(ax, 15.4, "SERVICO DE UPLOAD  :8001")
box(ax, 8, 14.6, 9, 1.1, "Servico de Upload e Orquestracao",
    "Salva arquivo em /uploads  ·  Cria registro no banco (status: RECEBIDO)  ·  Publica evento na fila",
    color='#388bfd', fontsize=10)

# Upload DB à direita
box(ax, 13.5, 14.6, 3.5, 0.8, "Banco de Upload", "PostgreSQL", color='#b08800')
arrow_right(ax, 9.0, 11.75, 14.6, "persiste analise", color='#b08800')

arrow_down(ax, 8, 14.05, 13.35, "publica em  diagramas.pendentes")

# ── BLOCO 4: RabbitMQ ─────────────────────────────────────────────────────────
divider(ax, 13.6, "MENSAGERIA")
box(ax, 8, 12.85, 9, 1.0, "RabbitMQ — Agente de Mensagens",
    "Fila:  diagramas.pendentes  (upload para processamento)     Fila:  diagramas.analisados  (processamento para relatorios)",
    color='#6e40c9', fontsize=10)

arrow_down(ax, 8, 12.35, 11.65, "consome  diagramas.pendentes")

# ── BLOCO 5: Processing Service ───────────────────────────────────────────────
divider(ax, 12.1, "SERVICO DE PROCESSAMENTO  (trabalhador assincrono)")
box(ax, 8, 11.2, 9, 1.0, "Servico de Processamento",
    "Atualiza status para EM PROCESSAMENTO  ·  Le arquivo  ·  Chama IA  ·  Publica resultado",
    color='#388bfd', fontsize=10)

# File Storage à esquerda
box(ax, 2.2, 11.2, 3.0, 0.8, "Armazenamento", "Volume Docker /uploads", color='#21262d')
arrow_left(ax, 4.5, 3.7, 11.2, "le arquivo", color='#484f58')

arrow_down(ax, 8, 10.7, 10.05, "envia imagem em base64")

# ── BLOCO 6: OpenAI ───────────────────────────────────────────────────────────
divider(ax, 10.3, "INTELIGENCIA ARTIFICIAL")
box(ax, 8, 9.5, 9, 1.1, "OpenAI GPT-4o Vision",
    "Analisa diagrama  ·  Identifica componentes, riscos e recomendacoes  ·  Retorna JSON estruturado",
    color='#2ea043', fontsize=10)

arrow_down(ax, 8, 8.95, 8.25, "retorna JSON com analise completa", color='#3fb950')

# Volta ao processing → publica
box(ax, 8, 7.7, 9, 1.0, "Servico de Processamento",
    "Valida resposta da IA  ·  Atualiza status para ANALISADO  ·  Publica em  diagramas.analisados",
    color='#388bfd', fontsize=10)

arrow_down(ax, 8, 7.2, 6.5, "publica em  diagramas.analisados")

# ── BLOCO 7: Reports Service ──────────────────────────────────────────────────
divider(ax, 6.75, "SERVICO DE RELATORIOS  :8003")
box(ax, 8, 5.95, 9, 1.1, "Servico de Relatorios",
    "Consome  diagramas.analisados  ·  Persiste relatorio no banco  ·  Disponibiliza via GET /relatorio",
    color='#388bfd', fontsize=10)

# Reports DB à direita
box(ax, 13.5, 5.95, 3.5, 0.8, "Banco de Relatorios", "PostgreSQL", color='#b08800')
arrow_right(ax, 9.0, 11.75, 5.95, "persiste relatorio", color='#b08800')

arrow_down(ax, 8, 5.4, 4.75, "GET /api/v1/diagramas/{id}/relatorio")

# ── BLOCO 8: Resposta ao cliente ─────────────────────────────────────────────
divider(ax, 5.05, "RESPOSTA")
box(ax, 8, 4.2, 9, 1.0, "Relatorio Tecnico (JSON)",
    "componentes  ·  riscos (ALTO/MEDIO/BAIXO)  ·  recomendacoes  ·  resumo",
    color='#21262d', fontsize=10)

# ── Status Flow ───────────────────────────────────────────────────────────────
divider(ax, 3.3, "CICLO DE STATUS")
ax.text(8, 2.75, "RECEBIDO", ha='center', fontsize=10, fontweight='bold', color='#58a6ff')
ax.text(9.7, 2.75, "->", ha='center', fontsize=12, color='#484f58')
ax.text(11.5, 2.75, "EM PROCESSAMENTO", ha='center', fontsize=10, fontweight='bold', color='#e3b341')
ax.text(13.6, 2.75, "->", ha='center', fontsize=12, color='#484f58')
ax.text(14.8, 2.75, "ANALISADO", ha='center', fontsize=10, fontweight='bold', color='#2ea043')
ax.text(6.1, 2.75, "->", ha='center', fontsize=12, color='#484f58')
ax.text(4.5, 2.75, "ERRO", ha='center', fontsize=10, fontweight='bold', color='#f85149')
ax.text(8, 2.3, "(qualquer etapa pode transicionar para ERRO em caso de falha)",
        ha='center', fontsize=7.5, color='#484f58')

# ── Legenda ───────────────────────────────────────────────────────────────────
divider(ax, 1.8, "LEGENDA")
items = [
    ('#1f6feb', 'API Gateway'),
    ('#388bfd', 'Microsservico'),
    ('#6e40c9', 'Mensageria (RabbitMQ)'),
    ('#2ea043', 'IA (OpenAI GPT-4o)'),
    ('#b08800', 'Banco de Dados (PostgreSQL)'),
    ('#21262d', 'Infraestrutura'),
]
patches = [mpatches.Patch(color=c, label=l) for c, l in items]
ax.legend(handles=patches, loc='lower center', ncol=3, fontsize=8,
          facecolor='#161b22', edgecolor='#30363d', labelcolor='white',
          framealpha=0.95, bbox_to_anchor=(0.5, 0.0))

plt.tight_layout(pad=0.5)
plt.savefig('diagrama_solucao.png', dpi=150, bbox_inches='tight',
            facecolor='#0d1117', edgecolor='none')
print("Salvo: diagrama_solucao.png")
