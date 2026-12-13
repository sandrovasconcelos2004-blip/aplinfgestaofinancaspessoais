"""Web Service externo e independente de Avaliação de Saúde Financeira (porta 5001).

Modelo stateless (Push): qualquer aplicação cliente pode descobrir a API via
``GET /openapi.yaml`` (ou visualmente em ``GET /docs`` com Swagger UI), obter os
contratos XSD em ``GET /schemas/<ficheiro>`` e enviar um documento XML
``<Transacoes>`` para ``POST /api/v1/avaliar``.
"""

import os
from dotenv import load_dotenv
from flask import Flask, Response, request

from scoring import calcular_avaliacao
from xml_builder import (
    ErroValidacaoXML,
    gerar_xml_avaliacao,
    gerar_xml_erro,
    parse_xml_transacoes,
)


load_dotenv()

app = Flask(__name__)

API_KEY_INTEROP = os.environ.get("API_KEY_INTEROP", "")
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))
DIRETORIO_SCHEMAS = os.path.join(DIRETORIO_BASE, "schemas")
CAMINHO_OPENAPI = os.path.join(DIRETORIO_BASE, "openapi.yaml")
SCHEMAS_PERMITIDOS = {"transacoes_pessoais.xsd", "avaliacao_financeira.xsd"}

HTML_SWAGGER_UI = """<!DOCTYPE html>
<html lang="pt-pt">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>app_scorefinancas — Documentação OpenAPI</title>
    <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">
    <style>
        body { margin: 0; background: #fafafa; }
    </style>
</head>
<body>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
    <script>
        window.onload = function () {
            SwaggerUIBundle({
                url: "/openapi.yaml",
                dom_id: "#swagger-ui",
                deepLinking: true
            });
        };
    </script>
</body>
</html>
"""


def _resposta_xml_erro(mensagem, status):
    return Response(
        gerar_xml_erro(mensagem),
        status=status,
        mimetype="application/xml; charset=utf-8",
    )


@app.after_request
def adicionar_headers_cors(resposta):
    """Permite que aplicações web externas e o Swagger UI invoquem a API sem bloqueios CORS."""
    resposta.headers["Access-Control-Allow-Origin"] = "*"
    resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    resposta.headers["Access-Control-Allow-Headers"] = "Content-Type, X-API-Key, Accept"
    return resposta


@app.route("/docs", methods=["GET"])
def swagger_ui():
    """Serve a interface interativa Swagger UI alimentada pelo ``openapi.yaml`` local."""
    return Response(HTML_SWAGGER_UI, status=200, mimetype="text/html; charset=utf-8")


@app.route("/openapi.yaml", methods=["GET"])
def openapi_yaml():
    """Disponibiliza publicamente a especificação OpenAPI 3.0.3 do serviço."""
    with open(CAMINHO_OPENAPI, "rb") as ficheiro:
        return Response(
            ficheiro.read(),
            status=200,
            mimetype="application/yaml; charset=utf-8",
        )


@app.route("/schemas/<ficheiro>", methods=["GET"])
def obter_schema_xsd(ficheiro):
    """Disponibiliza publicamente os esquemas XSD de entrada e saída."""
    if ficheiro not in SCHEMAS_PERMITIDOS:
        return _resposta_xml_erro("Esquema XSD não encontrado.", 404)

    caminho = os.path.join(DIRETORIO_SCHEMAS, ficheiro)
    with open(caminho, "rb") as f:
        return Response(
            f.read(),
            status=200,
            mimetype="application/xml; charset=utf-8",
        )


@app.route("/health", methods=["GET"])
def health():
    """Verificação rápida de estado do serviço em XML."""
    return Response(
        b'<?xml version="1.0" encoding="UTF-8"?>\n<Estado servico="app_scorefinancas">ok</Estado>\n',
        status=200,
        mimetype="application/xml; charset=utf-8",
    )


@app.route("/api/v1/avaliar", methods=["POST", "OPTIONS"])
def avaliar():
    """Recebe XML ``<Transacoes>``, valida pelo XSD, calcula o score e devolve XML ``<AvaliacaoFinanceira>``."""
    if request.method == "OPTIONS":
        return Response("", status=204)

    chave_recebida = request.headers.get("X-API-Key", "")
    if not API_KEY_INTEROP or chave_recebida != API_KEY_INTEROP:
        return _resposta_xml_erro("Chave de API inválida ou em falta.", 401)

    try:
        dados = parse_xml_transacoes(request.data)
    except ErroValidacaoXML as erro:
        return _resposta_xml_erro(f"XML de entrada inválido: {erro}", 400)

    avaliacao = calcular_avaliacao(dados)

    try:
        xml_bytes = gerar_xml_avaliacao(dados, avaliacao)
    except ErroValidacaoXML:
        app.logger.exception("O XML de avaliação gerado falhou a validação XSD.")
        return _resposta_xml_erro("Falha interna ao validar o XML de avaliação.", 500)

    return Response(
        xml_bytes,
        status=200,
        mimetype="application/xml; charset=utf-8",
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)
