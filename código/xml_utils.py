"""Utilitários para geração, validação XSD e transformação XSLT dos documentos XML.

Trabalha exclusivamente com os dois esquemas simples do projeto:
    - ``schemas/transacoes_pessoais.xsd`` (XML exportado e enviado para avaliação)
    - ``schemas/avaliacao_financeira.xsd`` + ``schemas/avaliacao_financeira.xsl``
"""

from decimal import Decimal
import os
from lxml import etree


DIRETORIO_SCHEMAS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "schemas",
)
CAMINHO_XSD = os.path.join(DIRETORIO_SCHEMAS, "transacoes_pessoais.xsd")
CAMINHO_XSD_AVALIACAO = os.path.join(DIRETORIO_SCHEMAS, "avaliacao_financeira.xsd")
CAMINHO_XSL_AVALIACAO = os.path.join(DIRETORIO_SCHEMAS, "avaliacao_financeira.xsl")


class ErroValidacaoXML(Exception):
    """Erro levantado quando o XML não cumpre o esquema XSD."""


def carregar_esquema_xsd():
    """Carrega e compila o esquema XSD das transações pessoais."""
    documento_xsd = etree.parse(CAMINHO_XSD)
    return etree.XMLSchema(documento_xsd)


def carregar_esquema_avaliacao_xsd():
    """Carrega e compila o esquema XSD do relatório de avaliação financeira."""
    documento_xsd = etree.parse(CAMINHO_XSD_AVALIACAO)
    return etree.XMLSchema(documento_xsd)


def _formatar_valor(valor):
    """Formata um valor numérico com exatamente duas casas decimais."""
    return f"{Decimal(valor).quantize(Decimal('0.01')):.2f}"


def _formatar_data(valor):
    """Converte um objeto ``datetime`` ou ``date`` para texto YYYY-MM-DD."""
    if hasattr(valor, "date"):
        return valor.date().isoformat()
    return valor.isoformat()


def gerar_xml_transacoes(utilizador, saldo_total, transacoes, data_inicio, data_fim):
    """Gera o XML simples ``<Transacoes>`` do utilizador e valida-o contra o XSD.

    Parâmetros:
        utilizador: dicionário com ``Nome`` e ``Apelido``.
        saldo_total: soma dos saldos das carteiras do utilizador.
        transacoes: lista de transações do período (``Transacao``, ``Tipo``,
                    ``Categoria``, ``Valor``, ``Data``).
        data_inicio: objeto ``date`` correspondente ao início do período.
        data_fim: objeto ``date`` correspondente ao fim do período.

    Devolve os bytes UTF-8 do documento XML validado.
    Levanta ``ErroValidacaoXML`` caso o documento não respeite o XSD.
    """
    raiz = etree.Element("Transacoes")

    nome_completo = f"{utilizador['Nome'].strip()} {utilizador['Apelido'].strip()}".strip()
    etree.SubElement(raiz, "Utilizador").text = nome_completo
    etree.SubElement(raiz, "DataInicio").text = data_inicio.isoformat()
    etree.SubElement(raiz, "DataFim").text = data_fim.isoformat()
    etree.SubElement(raiz, "SaldoTotal").text = _formatar_valor(saldo_total)

    for transacao in transacoes:
        transacao_el = etree.SubElement(raiz, "Transacao")
        etree.SubElement(transacao_el, "Descricao").text = transacao["Transacao"].strip()
        etree.SubElement(transacao_el, "Tipo").text = transacao["Tipo"]
        etree.SubElement(transacao_el, "Categoria").text = transacao["Categoria"].strip()
        etree.SubElement(transacao_el, "Valor").text = _formatar_valor(transacao["Valor"])
        etree.SubElement(transacao_el, "Data").text = _formatar_data(transacao["Data"])

    esquema = carregar_esquema_xsd()
    try:
        esquema.assertValid(raiz)
    except etree.DocumentInvalid as erro:
        raise ErroValidacaoXML(str(erro)) from erro

    return etree.tostring(
        raiz,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
    )


def validar_xml_avaliacao(xml_bytes):
    """Faz parse e valida o XML de avaliação financeira contra ``avaliacao_financeira.xsd``.

    Devolve o elemento raiz ``lxml.etree._Element`` se for válido.
    Levanta ``ErroValidacaoXML`` se o XML estiver mal formado ou violar o XSD.
    """
    try:
        documento = etree.fromstring(xml_bytes)
    except etree.XMLSyntaxError as erro:
        raise ErroValidacaoXML(f"XML mal formado: {erro}") from erro

    esquema = carregar_esquema_avaliacao_xsd()
    try:
        esquema.assertValid(documento)
    except etree.DocumentInvalid as erro:
        raise ErroValidacaoXML(str(erro)) from erro

    return documento


def transformar_avaliacao_html(xml_bytes):
    """Valida o XML de avaliação financeira e transforma-o em HTML via XSLT."""
    documento = validar_xml_avaliacao(xml_bytes)
    folha_xsl = etree.parse(CAMINHO_XSL_AVALIACAO)
    transformacao = etree.XSLT(folha_xsl)
    resultado = transformacao(documento)
    return str(resultado)
