import json
import re
import matplotlib.pyplot as plt
from PIL import Image
import io

html = open('umap_etapa2.html').read()
match = re.search(r'Plotly\.newPlot\(\s*[^,]+,\s*(\[\{.*?\}\]),\s*\{', html, re.DOTALL)
data = json.loads(match.group(1))

# Extract x, y, color for all traces
traces = []
min_x, max_x = float('inf'), float('-inf')
min_y, max_y = float('inf'), float('-inf')

for d in data:
    x = d.get('x', [])
    y = d.get('y', [])
    if len(x) > 0:
        min_x = min(min_x, min(x))
        max_x = max(max_x, max(x))
        min_y = min(min_y, min(y))
        max_y = max(max_y, max(y))
        
    color = d.get('marker', {}).get('color', 'blue')
    traces.append({'name': d.get('name'), 'x': x, 'y': y, 'color': color})

pad_x = (max_x - min_x) * 0.05
pad_y = (max_y - min_y) * 0.05
xlim = (min_x - pad_x, max_x + pad_x)
ylim = (min_y - pad_y, max_y + pad_y)

def create_frame(visible_indices, title):
    fig, ax = plt.subplots(figsize=(6, 4), dpi=100)
    
    # Draw faint gray points for all data to give context
    for i, t in enumerate(traces):
        ax.scatter(t['x'], t['y'], c='lightgray', s=10, alpha=0.3, edgecolors='none')
        
    # Draw visible traces
    for idx in visible_indices:
        t = traces[idx]
        ax.scatter(t['x'], t['y'], c=t['color'], s=15, alpha=0.8, edgecolors='none', label=t['name'])
        
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_title(title, fontsize=12, fontweight='bold', color='#333333')
    ax.set_xticks([])
    ax.set_yticks([])
    
    if len(visible_indices) > 0:
        ax.legend(loc='upper right', fontsize=8)
        
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format='png', facecolor='#fafaf7')
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf)

def make_gif(filename, steps):
    frames = []
    for step in steps:
        frames.append(create_frame(step['indices'], step['title']))
    
    frames[0].save(filename, save_all=True, append_images=frames[1:], duration=1500, loop=0)
    print(f"Created {filename}")

# indices:
# 0 Pyrrhura orcesi
# 1 Pyrrhura melanura
# 2 Pyrrhura_albipectus
# 3 pyrrhura modelo
# 4 Pyrrhura orcesi modelo
# 5 Pyrrhura melanura modelo

# GIF 1: Pyrrhura orcesi -> Pyrrhura orcesi modelo
make_gif('animacion_1.gif', [
    {'indices': [0], 'title': 'Pyrrhura orcesi (Etiquetas)'},
    {'indices': [0, 4], 'title': 'P. orcesi + P. orcesi (Modelo)'}
])

# GIF 2: Pyrrhura melanura -> Pyrrhura melanura modelo
make_gif('animacion_2.gif', [
    {'indices': [1], 'title': 'Pyrrhura melanura (Etiquetas)'},
    {'indices': [1, 5], 'title': 'P. melanura + P. melanura (Modelo)'}
])

# GIF 3: Pyrrhura orcesi, Pyrrhura melanura -> pyrrhura modelo
make_gif('animacion_3.gif', [
    {'indices': [0, 1], 'title': 'P. orcesi y P. melanura (Etiquetas)'},
    {'indices': [0, 1, 3], 'title': 'Etiquetas + Pyrrhura modelo general'}
])

# GIF 4: Pyrrhura albipectus -> Pyrrhura melanura
make_gif('animacion_4.gif', [
    {'indices': [2], 'title': 'Pyrrhura albipectus'},
    {'indices': [2, 1], 'title': 'P. albipectus + P. melanura'}
])

