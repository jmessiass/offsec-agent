#!/usr/bin/env python3
"""
Conversor de Relatório Markdown para PDF
========================================
Gera PDFs profissionais a partir de relatórios de pentest em Markdown.

Uso:
    python md-to-pdf.py <arquivo.md> [--output <arquivo.pdf>]

Requisitos:
    pip install markdown weasyprint pygments
    
    # Para melhor suporte, instale também:
    # macOS: brew install pango
    # Ubuntu: apt install libpango-1.0-0 libpangocairo-1.0-0

Autor: Copilot Pentester
Versão: 1.0
"""

import argparse
import os
import sys
from datetime import datetime
from pathlib import Path

try:
    import markdown
    from markdown.extensions.codehilite import CodeHiliteExtension
    from markdown.extensions.tables import TableExtension
    from markdown.extensions.toc import TocExtension
except ImportError:
    print("❌ Módulo 'markdown' não encontrado. Instale com:")
    print("   pip install markdown")
    sys.exit(1)

try:
    from weasyprint import HTML, CSS
except ImportError:
    print("❌ Módulo 'weasyprint' não encontrado. Instale com:")
    print("   pip install weasyprint")
    print("\n   Se houver erro, instale dependências do sistema:")
    print("   macOS: brew install pango")
    print("   Ubuntu: apt install libpango-1.0-0 libpangocairo-1.0-0")
    sys.exit(1)

# CSS profissional para relatórios de pentest
CSS_STYLES = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --color-critical: #dc2626;
    --color-high: #ea580c;
    --color-medium: #ca8a04;
    --color-low: #16a34a;
    --color-info: #2563eb;
    --color-bg: #ffffff;
    --color-text: #1f2937;
    --color-muted: #6b7280;
    --color-border: #e5e7eb;
    --color-code-bg: #f3f4f6;
}

* {
    box-sizing: border-box;
}

@page {
    size: A4;
    margin: 2cm;
    @top-right {
        content: "Relatório de Pentest - Confidencial";
        font-size: 9pt;
        color: var(--color-muted);
    }
    @bottom-center {
        content: counter(page) " / " counter(pages);
        font-size: 9pt;
        color: var(--color-muted);
    }
}

@page :first {
    @top-right { content: none; }
}

body {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    font-size: 11pt;
    line-height: 1.6;
    color: var(--color-text);
    background: var(--color-bg);
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    font-weight: 600;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
    page-break-after: avoid;
}

h1 {
    font-size: 24pt;
    border-bottom: 3px solid var(--color-critical);
    padding-bottom: 0.5em;
    margin-top: 0;
}

h2 {
    font-size: 18pt;
    border-bottom: 1px solid var(--color-border);
    padding-bottom: 0.3em;
}

h3 { font-size: 14pt; }
h4 { font-size: 12pt; }

/* Links */
a {
    color: var(--color-info);
    text-decoration: none;
}

/* Paragraphs */
p {
    margin: 0.8em 0;
}

/* Lists */
ul, ol {
    margin: 0.5em 0;
    padding-left: 1.5em;
}

li {
    margin: 0.3em 0;
}

/* Code */
code {
    font-family: 'JetBrains Mono', 'Consolas', monospace;
    font-size: 9pt;
    background: var(--color-code-bg);
    padding: 0.2em 0.4em;
    border-radius: 3px;
}

pre {
    font-family: 'JetBrains Mono', 'Consolas', monospace;
    font-size: 9pt;
    background: #1e293b;
    color: #e2e8f0;
    padding: 1em;
    border-radius: 6px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
    page-break-inside: avoid;
}

pre code {
    background: none;
    padding: 0;
    color: inherit;
}

/* Tables */
table {
    width: 100%;
    border-collapse: collapse;
    margin: 1em 0;
    font-size: 10pt;
    page-break-inside: avoid;
}

th, td {
    border: 1px solid var(--color-border);
    padding: 0.5em 0.8em;
    text-align: left;
}

th {
    background: var(--color-code-bg);
    font-weight: 600;
}

tr:nth-child(even) {
    background: #fafafa;
}

/* Blockquotes */
blockquote {
    margin: 1em 0;
    padding: 0.5em 1em;
    border-left: 4px solid var(--color-info);
    background: #eff6ff;
    font-style: italic;
}

/* Severity badges */
.critical, strong:contains("CRÍTICO"), strong:contains("CRITICAL") {
    color: var(--color-critical);
}

.high, strong:contains("ALTO"), strong:contains("HIGH") {
    color: var(--color-high);
}

.medium, strong:contains("MÉDIO"), strong:contains("MEDIUM") {
    color: var(--color-medium);
}

.low, strong:contains("BAIXO"), strong:contains("LOW") {
    color: var(--color-low);
}

/* Horizontal rules */
hr {
    border: none;
    border-top: 1px solid var(--color-border);
    margin: 2em 0;
}

/* Images */
img {
    max-width: 100%;
    height: auto;
}

/* Cover page */
.cover {
    page-break-after: always;
    text-align: center;
    padding-top: 30%;
}

.cover h1 {
    border: none;
    font-size: 32pt;
}

/* TOC */
.toc {
    page-break-after: always;
}

.toc ul {
    list-style: none;
    padding-left: 0;
}

.toc li {
    padding: 0.3em 0;
    border-bottom: 1px dotted var(--color-border);
}

/* Vulnerability cards */
.vuln-card {
    border: 1px solid var(--color-border);
    border-radius: 8px;
    padding: 1em;
    margin: 1em 0;
    page-break-inside: avoid;
}

.vuln-card.critical {
    border-left: 4px solid var(--color-critical);
}

.vuln-card.high {
    border-left: 4px solid var(--color-high);
}

.vuln-card.medium {
    border-left: 4px solid var(--color-medium);
}

.vuln-card.low {
    border-left: 4px solid var(--color-low);
}

/* Print optimizations */
@media print {
    body {
        font-size: 10pt;
    }
    
    pre {
        font-size: 8pt;
    }
    
    h2, h3 {
        page-break-after: avoid;
    }
    
    table, figure, pre {
        page-break-inside: avoid;
    }
}

/* Confidential watermark */
.confidential::before {
    content: "CONFIDENCIAL";
    position: fixed;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%) rotate(-45deg);
    font-size: 100pt;
    color: rgba(220, 38, 38, 0.05);
    z-index: -1;
    pointer-events: none;
}
"""


def convert_md_to_html(md_content: str) -> str:
    """Converte Markdown para HTML com extensões."""
    md = markdown.Markdown(
        extensions=[
            'tables',
            'fenced_code',
            'codehilite',
            'toc',
            'nl2br',
            'sane_lists',
        ],
        extension_configs={
            'codehilite': {
                'css_class': 'highlight',
                'guess_lang': False,
            },
            'toc': {
                'title': 'Índice',
                'toc_depth': 3,
            }
        }
    )
    
    html_content = md.convert(md_content)
    
    # Adiciona classe confidential ao body
    html = f"""
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>Relatório de Pentest</title>
    </head>
    <body class="confidential">
        {html_content}
    </body>
    </html>
    """
    
    return html


def convert_md_to_pdf(input_path: str, output_path: str = None) -> str:
    """
    Converte arquivo Markdown para PDF.
    
    Args:
        input_path: Caminho do arquivo Markdown
        output_path: Caminho do PDF de saída (opcional)
        
    Returns:
        Caminho do PDF gerado
    """
    input_path = Path(input_path)
    
    if not input_path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {input_path}")
    
    if not input_path.suffix.lower() in ['.md', '.markdown']:
        raise ValueError(f"Arquivo deve ser Markdown (.md): {input_path}")
    
    # Define output path
    if output_path is None:
        output_path = input_path.with_suffix('.pdf')
    else:
        output_path = Path(output_path)
    
    # Lê o conteúdo Markdown
    md_content = input_path.read_text(encoding='utf-8')
    
    # Converte para HTML
    html_content = convert_md_to_html(md_content)
    
    # Gera o PDF
    HTML(string=html_content, base_url=str(input_path.parent)).write_pdf(
        str(output_path),
        stylesheets=[CSS(string=CSS_STYLES)]
    )
    
    return str(output_path)


def main():
    parser = argparse.ArgumentParser(
        description='Converte relatórios Markdown para PDF profissional',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
    python md-to-pdf.py relatorio.md
    python md-to-pdf.py relatorio.md --output relatorio_final.pdf
    python md-to-pdf.py findings/*.md --output-dir pdfs/
        """
    )
    
    parser.add_argument(
        'input',
        nargs='+',
        help='Arquivo(s) Markdown para converter'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Nome do arquivo PDF de saída (para um único arquivo)'
    )
    
    parser.add_argument(
        '-d', '--output-dir',
        help='Diretório para salvar PDFs (para múltiplos arquivos)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Mostra informações detalhadas'
    )
    
    args = parser.parse_args()
    
    # Processa arquivos
    for input_file in args.input:
        try:
            input_path = Path(input_file)
            
            # Define output
            if args.output and len(args.input) == 1:
                output = args.output
            elif args.output_dir:
                output_dir = Path(args.output_dir)
                output_dir.mkdir(parents=True, exist_ok=True)
                output = output_dir / f"{input_path.stem}.pdf"
            else:
                output = None
            
            if args.verbose:
                print(f"📄 Processando: {input_file}")
            
            result = convert_md_to_pdf(input_file, output)
            
            print(f"✅ PDF gerado: {result}")
            
        except Exception as e:
            print(f"❌ Erro em {input_file}: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()
            sys.exit(1)
    
    print(f"\n🎉 Conversão concluída!")


if __name__ == '__main__':
    main()
