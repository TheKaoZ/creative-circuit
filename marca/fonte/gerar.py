"""Gera a logo da Creative Circuit: símbolo de dois C de trilha de circuito + nome na Fraunces.

O C verde fica por fora e o C creme, menor, por dentro, sem encostar (desenho aprovado em 07/11/2026).
O nome vira desenho (path), então o SVG não depende da fonte instalada.
Precisa de fonttools e uharfbuzz (pip install --target numa pasta do B:) e do fraunces.ttf ao lado.
Uso: python gerar.py [pasta_marca]   (padrão: a pasta acima desta)
Os SVG ficam em <pasta_marca>/fonte e os PNG, feitos pelo Chrome, em <pasta_marca>.
"""
import math
import re
import subprocess
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

# woff2 do site descompactado para .ttf (o HarfBuzz não lê woff2)
FONTE = str(Path(__file__).with_name("fraunces.ttf"))
PESO, OPSZ = 500, 72

# Cores do site (B:/projetos/site-servicos/index.html)
FUNDO = "#0F1614"
CREME = "#F5F3EE"
VERDE = "#3ECF8E"
VERDE_ESCURO = "#1E8A57"   # para fundo claro: o verde do site some no branco (contraste 1,8)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

TRACO = 9      # espessura da trilha
PAD_R = 9      # raio externo do pad (bolinha da ponta)
FURO_R = 4     # raio do furo do pad

# Desenho do amigo (07/11): um C verde grande e um C branco menor dentro, sem encostar.
# As barras terminam retas numa bolinha. O branco é o verde recuado D para dentro.
L, T, B, c, X = 20, 20, 102, 22, 89     # lado esquerdo, topo, base, chanfro, x das bolinhas
D = 20                                   # distância entre o centro do fio verde e o do branco


def forma_c(l, t, b, ch, x):
    return [(x, t), (l + ch, t), (l, t + ch), (l, b - ch), (l + ch, b), (x, b)]


C1 = forma_c(L, T, B, c, X)
C2 = forma_c(L + D, T + D, B - D, c - D * (2 - math.sqrt(2)), X - D)   # chanfro paralelo ao verde


def encurta(p_de, p_para, quanto):
    """Recua p_para em direção a p_de (a trilha termina dentro do anel, sem tampar o furo)."""
    dx, dy = p_para[0] - p_de[0], p_para[1] - p_de[1]
    d = math.hypot(dx, dy)
    return (p_para[0] - dx / d * quanto, p_para[1] - dy / d * quanto)


def anel(cx, cy, cor):
    """Pad com furo de verdade (evenodd), funciona em qualquer fundo."""
    def circ(r):
        return f"M{cx - r},{cy} a{r},{r} 0 1,0 {2 * r},0 a{r},{r} 0 1,0 {-2 * r},0 Z"
    return f'<path d="{circ(PAD_R)} {circ(FURO_R)}" fill="{cor}" fill-rule="evenodd"/>'


def caminho(pontos):
    """Linha da trilha, terminando dentro dos anéis das pontas."""
    pts = [p for i, p in enumerate(pontos) if i == 0 or p != pontos[i - 1]]  # h = 0 repete ponto
    pts[0] = encurta(pts[1], pts[0], 6)
    pts[-1] = encurta(pts[-2], pts[-1], 6)
    return "M" + " L".join(f"{x:.2f},{y:.2f}" for x, y in pts)


def trilha(pontos, cor):
    linha = (f'<path d="{caminho(pontos)}" fill="none" stroke="{cor}" stroke-width="{TRACO}" '
             f'stroke-linejoin="round" stroke-linecap="butt"/>')
    return linha + "".join(anel(x, y, cor) for x, y in (pontos[0], pontos[-1]))


def caixa():
    """Limites visíveis do símbolo (x0, y0, x1, y1)."""
    xs = [p[0] for p in C1 + C2]
    ys = [p[1] for p in C1 + C2]
    return (min(xs) - TRACO / 2, min(ys) - PAD_R, max(xs) + PAD_R, max(ys) + PAD_R)


def simbolo(cor1, cor2, pref=""):
    return trilha(C1, cor1) + trilha(C2, cor2)


def texto_em_path(texto, tamanho):
    """Devolve (svg_do_texto, largura, altura_maiuscula) com a linha de base em y=0."""
    blob = hb.Blob.from_file_path(FONTE)
    face = hb.Face(blob)
    font = hb.Font(face)
    font.set_variations({"wght": PESO, "opsz": OPSZ})
    buf = hb.Buffer()
    buf.add_str(texto)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})

    ft = instancer.instantiateVariableFont(TTFont(FONTE), {"wght": PESO, "opsz": OPSZ})
    escala = tamanho / ft["head"].unitsPerEm
    nomes = ft.getGlyphOrder()
    gs = ft.getGlyphSet()

    partes, x = [], 0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        pen = SVGPathPen(gs)
        tpen = TransformPen(pen, (escala, 0, 0, -escala,
                                  (x + pos.x_offset) * escala, -pos.y_offset * escala))
        gs[nomes[info.codepoint]].draw(tpen)
        if pen.getCommands():
            partes.append(pen.getCommands())
        x += pos.x_advance
    return " ".join(partes), x * escala, ft["OS/2"].sCapHeight * escala


def logo_horizontal(cor_nome, cor1, cor2, fundo=None):
    """Símbolo à esquerda, nome à direita, maiúsculas centradas na altura do símbolo."""
    x0, y0, x1, y1 = caixa()
    tam = 54
    d, larg, cap = texto_em_path("Creative Circuit", tam)
    base = (y0 + y1) / 2 + cap / 2
    x_texto = x1 + 26
    m = 11                                   # margem igual nos quatro lados
    vx, vy = x0 - m, y0 - m
    w, h = math.ceil(x_texto + larg + m - vx), math.ceil(y1 - y0 + 2 * m)
    fundo_svg = f'<rect x="{vx}" y="{vy}" width="{w}" height="{h}" fill="{fundo}"/>' if fundo else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx} {vy} {w} {h}" width="{w * 4}" height="{h * 4}">'
            f'{fundo_svg}{simbolo(cor1, cor2, "h")}'
            f'<path transform="translate({x_texto:.2f},{base:.2f})" d="{d}" fill="{cor_nome}"/></svg>')


def icone(cor1, cor2, fundo=None, folga=1.65, px=1080, cantos=0):
    """Só o símbolo num quadrado. Com folga 1.65 ele cabe inteiro no círculo da foto de perfil."""
    x0, y0, x1, y1 = caixa()
    lado = max(x1 - x0, y1 - y0) * folga
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    vx, vy = cx - lado / 2, cy - lado / 2
    fundo_svg = (f'<rect x="{vx:.2f}" y="{vy:.2f}" width="{lado:.2f}" height="{lado:.2f}" rx="{lado * cantos:.2f}" fill="{fundo}"/>'
                 if fundo else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vx:.2f} {vy:.2f} {lado:.2f} {lado:.2f}" '
            f'width="{px}" height="{px}">{fundo_svg}{simbolo(cor1, cor2)}</svg>')


def capa(px_w=1920, px_h=1080, larg=0.55, meio_y=0.42):
    """Capa 16:9 (WhatsApp Business): fundo da marca e a logo no meio, com folga para o corte do app."""
    logo = logo_horizontal(CREME, VERDE, CREME)
    _, _, w, h = map(float, re.search(r'viewBox="([^"]+)"', logo).group(1).split())
    lw = px_w * larg
    lh = lw * h / w
    x, y = (px_w - lw) / 2, px_h * meio_y - lh / 2
    dentro = re.sub(r'width="\d+" height="\d+"', f'x="{x:.1f}" y="{y:.1f}" width="{lw:.1f}" height="{lh:.1f}"',
                    logo, count=1)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {px_w} {px_h}" width="{px_w}" height="{px_h}">'
            f'<rect width="{px_w}" height="{px_h}" fill="{FUNDO}"/>{dentro}</svg>')


def png(svg_path, png_path):
    """Fotografa o SVG no Chrome sem fundo (o transparente continua transparente)."""
    w, h = re.search(r'width="(\d+)" height="(\d+)"', svg_path.read_text(encoding="utf-8")).groups()
    html = svg_path.with_suffix(".html")
    html.write_text(f'<html><body style="margin:0;background:transparent">'
                    f'<img src="{svg_path.name}" style="display:block"></body></html>', encoding="utf-8")
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", f"--window-size={w},{h}",
                    f"--screenshot={png_path}", html.resolve().as_uri()], capture_output=True)
    html.unlink()


if __name__ == "__main__":
    marca = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    fonte = marca / "fonte"
    fonte.mkdir(parents=True, exist_ok=True)
    pecas = {
        "foto-de-perfil": icone(VERDE, CREME, FUNDO),                       # WhatsApp, Instagram
        "logo-para-fundo-escuro": logo_horizontal(CREME, VERDE, CREME),      # sem fundo
        "logo-para-fundo-claro": logo_horizontal(FUNDO, VERDE_ESCURO, FUNDO),
        "simbolo": icone(VERDE, CREME, folga=1.08, px=1024),                 # só o CC, sem fundo
        "favicon": icone(VERDE, CREME, FUNDO, folga=1.3, px=512, cantos=0.2),  # ícone da aba do site
        "capa-whatsapp": capa(),                                             # capa do WhatsApp Business
    }
    for nome, svg in pecas.items():
        (fonte / f"{nome}.svg").write_text(svg, encoding="utf-8")
        png(fonte / f"{nome}.svg", marca / f"{nome}.png")
        print(nome, "ok")
