# 🛡️ Copilot Pentester Agent

Agente de pentest interativo utilizando GitHub Copilot.

## 📁 Estrutura

```
copilot-pentester/
├── .github/prompts/PENTEST_AGENT.prompt.md
├── .gitignore
├── README.md
├── analises/
├── knowledge-base.yaml
└── scripts/md-to-pdf.py  # Pentests realizados
```

## 🚀 Como Usar

### 1. Abrir o projeto

```bash
cd ~/OffSec/copilot-pentester
code .
```

### 2. Executar o agente

1. `⌘ + P` (ou `Ctrl + P`)
2. Digite `>`
3. Digite `chat:run prompt`
4. Selecione `PENTEST_AGENT`

### 3. Informar o alvo

O agente perguntará:
- Domínio/URL alvo
- API Base URL
- Credenciais de teste
- Escopo do teste

O agente criará automaticamente `analises/[nome-do-dominio]/` com toda a estrutura.

## 🔧 Requisitos

### Ferramentas

```bash
# macOS
brew install subfinder httpx nmap jq

# Linux
apt install nmap jq
go install -v github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest
go install -v github.com/projectdiscovery/httpx/cmd/httpx@latest
```

### VS Code Extensions

- GitHub Copilot
- GitHub Copilot Chat

## 📝 Gerar PDF

```bash
cd analises/[cliente]
python3 ../../scripts/md-to-pdf.py RELATORIO_FINAL.md
```

## ⚠️ Aviso Legal

Use **apenas** em sistemas com **autorização explícita**.

---

**Versão:** 2.0  
**Autor:** Jonathan
