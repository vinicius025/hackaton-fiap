import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(1, 1, figsize=(18, 11))
ax.set_xlim(0, 18)
ax.set_ylim(0, 11)
ax.axis('off')
fig.patch.set_facecolor('#0d1117')
ax.set_facecolor('#0d1117')

def box(ax, x, y, w, h, label, sublabel="", color="#1f6feb", text_color="white", radius=0.3):
    rect = FancyBboxPatch((x - w/2, y - h/2), w, h,
                          boxstyle=f"round,pad=0.05,rounding_size={radius}",
                          facecolor=color, edgecolor="#58a6ff", linewidth=1.5)
    ax.add_patch(rect)
    ax.text(x, y + (0.15 if sublabel else 0), label,
            ha='center', va='center', fontsize=9, fontweight='bold', color=text_color)
    if sublabel:
        ax.text(x, y - 0.25, sublabel, ha='center', va='center', fontsize=7, color='#8b949e')

def arrow(ax, x1, y1, x2, y2, label="", color="#58a6ff"):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5))
    if label:
        mx, my = (x1+x2)/2, (y1+y2)/2
        ax.text(mx, my + 0.18, label, ha='center', va='bottom', fontsize=6.5, color='#8b949e')

def cloud(ax, x, y, label):
    ellipse = mpatches.Ellipse((x, y), 2.2, 0.9, facecolor='#21262d', edgecolor='#58a6ff', linewidth=1.5, linestyle='--')
    ax.add_patch(ellipse)
    ax.text(x, y, label, ha='center', va='center', fontsize=8, color='white', fontweight='bold')

# Título
ax.text(9, 10.4, "E-Commerce Platform — Arquitetura de Microsserviços", ha='center', va='center',
        fontsize=13, fontweight='bold', color='white')

# ── Camada 1: Cliente ──
cloud(ax, 2, 9.2, "Cliente Web")
cloud(ax, 5, 9.2, "App Mobile")

# ── Camada 2: CDN + Load Balancer ──
box(ax, 2, 9.2, 1.8, 0.7, "", "", color='#0d1117')  # invisível para espaçamento
box(ax, 3.5, 7.8, 2.2, 0.75, "CDN", "CloudFront", color="#1a3a5c")
box(ax, 7, 7.8, 2.4, 0.75, "Load Balancer", "NGINX / L7", color="#1a3a5c")

# ── Camada 3: API Gateway ──
box(ax, 9, 6.5, 2.8, 0.8, "API Gateway", "Auth + Rate Limit + Routing", color="#1f6feb")

# ── Camada 4: Microsserviços ──
box(ax, 3,   5.0, 2.2, 0.8, "Order Service",   "Node.js + REST",   color="#388bfd")
box(ax, 6,   5.0, 2.2, 0.8, "Product Service", "Go + gRPC",        color="#388bfd")
box(ax, 9,   5.0, 2.2, 0.8, "User Service",    "Python + REST",    color="#388bfd")
box(ax, 12,  5.0, 2.2, 0.8, "Payment Service", "Java + REST",      color="#2ea043")
box(ax, 15,  5.0, 2.2, 0.8, "Notif. Service",  "Python + Worker",  color="#388bfd")

# ── Camada 5: Mensageria ──
box(ax, 9, 3.5, 3.0, 0.8, "Message Broker", "RabbitMQ", color="#6e40c9")

# ── Camada 6: Bancos de dados ──
box(ax, 3,  2.0, 2.0, 0.75, "Orders DB",    "PostgreSQL",  color="#b08800")
box(ax, 6,  2.0, 2.0, 0.75, "Products DB",  "PostgreSQL",  color="#b08800")
box(ax, 9,  2.0, 2.0, 0.75, "Users DB",     "PostgreSQL",  color="#b08800")
box(ax, 12, 2.0, 2.0, 0.75, "Payments DB",  "PostgreSQL",  color="#b08800")
box(ax, 15, 2.0, 2.0, 0.75, "Cache",        "Redis",       color="#ad2a2a")

# ── Observabilidade ──
box(ax, 15.5, 6.5, 2.0, 0.75, "Observability", "Prometheus + Grafana", color="#21262d")

# ── Setas ──
# Cliente → CDN
arrow(ax, 2, 8.85, 3.2, 8.18)
arrow(ax, 5, 8.85, 3.8, 8.18)
# CDN → Load Balancer
arrow(ax, 4.6, 7.8, 5.8, 7.8)
# Load Balancer → API Gateway
arrow(ax, 7, 7.42, 8.2, 6.83, "HTTPS")
# API Gateway → Serviços
arrow(ax, 7.8, 6.2, 4.1, 5.4, "REST")
arrow(ax, 8.3, 6.15, 6.0, 5.4, "gRPC")
arrow(ax, 9.0, 6.1, 9.0, 5.4, "REST")
arrow(ax, 9.7, 6.15, 11.9, 5.4, "REST")
# Payment → RabbitMQ
arrow(ax, 12, 4.6, 10.5, 3.9, "event")
# Order → RabbitMQ
arrow(ax, 3,  4.6,  7.5, 3.9, "event")
# RabbitMQ → Notif
arrow(ax, 10.5, 3.5, 14.0, 5.0, "consume")
# Serviços → DBs
arrow(ax, 3,  4.6, 3,  2.38)
arrow(ax, 6,  4.6, 6,  2.38)
arrow(ax, 9,  4.6, 9,  2.38)
arrow(ax, 12, 4.6, 12, 2.38)
# Notif → Cache (Redis)
arrow(ax, 15, 4.6, 15, 2.38)

# Legenda
legend_items = [
    (mpatches.Patch(color='#1f6feb'), 'API Gateway'),
    (mpatches.Patch(color='#388bfd'), 'Microsserviço'),
    (mpatches.Patch(color='#2ea043'), 'Serviço Externo'),
    (mpatches.Patch(color='#6e40c9'), 'Mensageria'),
    (mpatches.Patch(color='#b08800'), 'Banco de Dados'),
    (mpatches.Patch(color='#ad2a2a'), 'Cache'),
]
ax.legend([h for h,_ in legend_items], [l for _,l in legend_items],
          loc='lower left', fontsize=8, framealpha=0.3,
          facecolor='#161b22', edgecolor='#58a6ff', labelcolor='white')

plt.tight_layout()
plt.savefig('diagrama_arquitetura.png', dpi=150, bbox_inches='tight',
            facecolor='#0d1117', edgecolor='none')
print("Diagrama salvo em: diagrama_arquitetura.png")
