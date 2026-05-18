# Buscador de Dotações Orçamentárias

Aplicação desktop para busca e consulta de dotações orçamentárias da Prefeitura Municipal de Inajá.

## Funcionalidades

- Busca por departamento, natureza de despesa, recurso, saldo mínimo e termo livre
- Visualização detalhada de cada dotação com todos os campos
- Exportação de resultados para CSV
- Impressão de relatório individual da dotação
- Busca de dotações semelhantes (mesma natureza ou departamento)
- Soma total dos saldos filtrados
- Interface responsiva e redimensionável

## Requisitos

- Python 3.10+
- Tkinter (incluído na instalação padrão do Python)

## Uso

### Via Python

```bash
python buscador_dotacoes.py
```

O arquivo `Relação de Despesas.csv` deve estar na mesma pasta.

### Via Executável

Execute `BuscadorDotacoes.exe` na pasta onde está o CSV.

## Build do Executável

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "BuscadorDotacoes" buscador_dotacoes.py
```

O executável será gerado em `dist/BuscadorDotacoes.exe`.

## Estrutura do CSV

| Coluna | Descrição |
|---|---|
| Número da despesa | ID único da dotação |
| Descrição do organograma | Departamento |
| Descrição da ação | Descrição da ação orçamentária |
| Natureza de Despesa | Código (ex: 3.3.90.30) |
| Descrição da natureza de despesa | Descrição (ex: Material de Consumo) |
| Descrição do recurso | Fonte (ex: Recursos Ordinários) |
| Saldo atual da despesa | Saldo disponível |

## Licença

Uso interno - Prefeitura Municipal de Inajá
