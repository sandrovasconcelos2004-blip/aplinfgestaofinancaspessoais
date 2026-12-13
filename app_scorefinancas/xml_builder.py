"""Leitura, construção e validação XML para o serviço de avaliação financeira.

Utiliza exclusivamente os dois contratos simples:
    - ``schemas/transacoes_pessoais.xsd`` (entrada: ``<Transacoes>``)
    - ``schemas/avaliacao_financeira.xsd`` (saída: ``<AvaliacaoFinanceira>``)
"""

from decimal import Decimal
import os
from lxml import etree


DIRETORIO_SCHEMAS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "schemas",
)
CAMINHO_XSD_TRANSACOES = os.path.join(DIRETORIO_SCHEMAS, "transacoes_pessoais.xsd")
CAMINHO_XSD_AVALIACAO = os.path.join(DIRETORIO_SCHEMAS, "avaliacao_financeira.xsd")


class ErroValidacaoXML(Exception):
    """Erro levantado quando um documento XML não cumpre o esquema XSD."""


def carregar_esquema_transacoes_xsd():
    """Carrega e compila o esquema XSD das transações de entrada."""
    documento_xsd = etree.parse(CAMINHO_XSD_TRANSACOES)
    return etree.XMLSchema(documento_xsd)


def carregar_esquema_xsd():
    """Carrega e compila o esquema XSD da avaliação financeira de saída."""
    documento_xsd = etree.parse(CAMINHO_XSD_AVALIACAO)
    return etree.XMLSchema(documento_xsd)


def _fmt_valor(valor):
    return f"{Decimal(valor).quantize(Decimal('0.01')):.2f}"


def _fmt_pct(valor):
    return f"{Decimal(valor).quantize(Decimal('0.1')):.1f}"


def gerar_xml_erro(mensagem):
    """Gera uma resposta XML padronizada para mensagens de erro da API."""
    raiz = etree.Element("Erro")
    etree.SubElement(raiz, "Mensagem").text = str(mensagem)
    return etree.tostring(
        raiz,
        pretty_print=True,
        xml_declaration=True,
        encoding="UTF-8",
    )


def parse_xml_transacoes(xml_bytes):
    """Valida contra ``transacoes_pessoais.xsd`` e extrai os dados de ``<Transacoes>``."""
    try:
        raiz = etree.fromstring(xml_bytes)
    except etree.XMLSyntaxError as erro:
        raise ErroValidacaoXML(f"XML de transações mal formado: {erro}") from erro

    esquema = carregar_esquema_transacoes_xsd()
    try:
        esquema.assertValid(raiz)
    except etree.DocumentInvalid as erro:
        raise ErroValidacaoXML(str(erro)) from erro

    transacoes = []
    for t_el in raiz.findall("Transacao"):
        transacoes.append(
            {
                "descricao": (t_el.findtext("Descricao") or "").strip(),
                "tipo": (t_el.findtext("Tipo") or "").strip(),
                "categoria": (t_el.findtext("Categoria") or "").strip(),
                "valor": (t_el.findtext("Valor") or "0.00").strip(),
                "data": (t_el.findtext("Data") or "").strip(),
            }
        )

    return {
        "utilizador": (raiz.findtext("Utilizador") or "").strip(),
        "data_inicio": (raiz.findtext("DataInicio") or "").strip(),
        "data_fim": (raiz.findtext("DataFim") or "").strip(),
        "saldo_total": (raiz.findtext("SaldoTotal") or "0.00").strip(),
        "transacoes": transacoes,
    }


def gerar_xml_avaliacao(dados, avaliacao):
    """Constrói ``<AvaliacaoFinanceira>`` e valida contra ``avaliacao_financeira.xsd``."""
    raiz = etree.Element("AvaliacaoFinanceira")

    etree.SubElement(raiz, "Utilizador").text = dados["utilizador"]
    etree.SubElement(raiz, "DataInicio").text = dados["data_inicio"]
    etree.SubElement(raiz, "DataFim").text = dados["data_fim"]
    etree.SubElement(raiz, "TotalReceitas").text = _fmt_valor(avaliacao["total_receitas"])
    etree.SubElement(raiz, "TotalDespesas").text = _fmt_valor(avaliacao["total_despesas"])
    etree.SubElement(raiz, "SaldoTotal").text = _fmt_valor(avaliacao["saldo_total"])
    etree.SubElement(raiz, "TaxaPoupanca").text = _fmt_pct(avaliacao["taxa_poupanca"])
    etree.SubElement(raiz, "Score").text = str(avaliacao["score"])
    etree.SubElement(raiz, "Rating").text = avaliacao["rating"]
    etree.SubElement(raiz, "Classificacao").text = avaliacao["classificacao"]
    etree.SubElement(raiz, "Recomendacao").text = avaliacao["recomendacao"]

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
