# App Score Finanças (`app_scorefinancas`)

Serviço externo **stateless** (sem interface própria de gestão) responsável por calcular o **Score de Saúde Financeira** a partir de um documento XML `<Transacoes>`, pronto a ser descoberto e consumido por qualquer aplicação financeira através de **OpenAPI 3.0** + **XSD**.

## Endpoints disponíveis (porta `5001`)
- `GET /docs` — Documentação interativa **Swagger UI** (gerada a partir do `openapi.yaml`, com botão *Try it out*).
- `GET /openapi.yaml` — Especificação **OpenAPI 3.0.3** para importação em qualquer cliente (Postman, Insomnia, geradores de código).
- `GET /schemas/transacoes_pessoais.xsd` — Contrato XSD de entrada (`<Transacoes>`).
- `GET /schemas/avaliacao_financeira.xsd` — Contrato XSD de saída (`<AvaliacaoFinanceira>`).
- `GET /health` — Verificação de estado em XML.
- `POST /api/v1/avaliar` — Recebe `<Transacoes>` (XML), valida no XSD, calcula o Score (`0–100`, Rating `A–E`) e devolve `<AvaliacaoFinanceira>` validado no XSD (requer `X-API-Key`).

## Como executar (porta 5001)
```powershell
flask --app app run --port 5001 --debug
```
Depois abre `http://127.0.0.1:5001/docs` no browser para ver e testar a API.
