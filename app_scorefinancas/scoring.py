"""Motor simples de cálculo de Score de Saúde Financeira.

Calcula uma pontuação transparente de 0 a 100 (Rating A–E) em 3 critérios:
    1. Taxa de Poupança (0–50 pts)
    2. Equilíbrio Essencial vs. Não Essencial (0–30 pts)
    3. Reserva / Saldo disponível (0–20 pts)
"""

from decimal import Decimal, ROUND_HALF_UP


CATEGORIA_SALDO_INICIAL = "Saldo Inicial"
CATEGORIAS_ESSENCIAIS = {"Alimentação", "Casa", "Saúde", "Transportes"}


def _dec(valor):
    return Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _rating_e_classificacao(score):
    if score >= 85:
        return "A", "Excelente"
    if score >= 70:
        return "B", "Bom"
    if score >= 50:
        return "C", "Razoável"
    if score >= 30:
        return "D", "Atenção"
    return "E", "Crítico"


def calcular_avaliacao(dados):
    """Calcula os totais, a taxa de poupança, o score (0–100), o rating e a recomendação."""
    saldo_total = max(Decimal("0.00"), _dec(dados["saldo_total"]))
    transacoes = [
        t for t in dados.get("transacoes", [])
        if t.get("categoria") != CATEGORIA_SALDO_INICIAL
    ]

    total_receitas = Decimal("0.00")
    total_despesas = Decimal("0.00")
    despesas_nao_essenciais = Decimal("0.00")

    for t in transacoes:
        valor = _dec(t["valor"])
        if t["tipo"] == "receita":
            total_receitas += valor
        else:
            total_despesas += valor
            if t["categoria"] not in CATEGORIAS_ESSENCIAIS:
                despesas_nao_essenciais += valor

    if total_receitas > 0:
        taxa_poupanca = (
            ((total_receitas - total_despesas) / total_receitas) * Decimal("100")
        ).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    else:
        taxa_poupanca = Decimal("0.0")

    # 1. Poupança (0–50 pts)
    if total_receitas > 0:
        if taxa_poupanca >= Decimal("20.0"):
            pts_poupanca = 50
        elif taxa_poupanca >= Decimal("10.0"):
            pts_poupanca = 35
        elif taxa_poupanca >= Decimal("0.0"):
            pts_poupanca = 20
        elif taxa_poupanca > Decimal("-20.0"):
            pts_poupanca = 5
        else:
            pts_poupanca = 0
    elif total_despesas == 0:
        pts_poupanca = 30
    else:
        pts_poupanca = 0

    # 2. Equilíbrio Essencial vs. Não Essencial (0–30 pts)
    if total_despesas > 0:
        peso_nao_essencial = (despesas_nao_essenciais / total_despesas) * Decimal("100")
        if peso_nao_essencial <= Decimal("30.0"):
            pts_equilibrio = 30
        elif peso_nao_essencial <= Decimal("45.0"):
            pts_equilibrio = 20
        elif peso_nao_essencial <= Decimal("60.0"):
            pts_equilibrio = 10
        else:
            pts_equilibrio = 5
    else:
        peso_nao_essencial = Decimal("0.0")
        pts_equilibrio = 25

    # 3. Reserva / Saldo (0–20 pts)
    if total_despesas == 0:
        pts_reserva = 20 if saldo_total > 0 else 0
    elif saldo_total >= total_despesas:
        pts_reserva = 20
    elif saldo_total >= (total_despesas / Decimal("2")):
        pts_reserva = 12
    elif saldo_total > 0:
        pts_reserva = 6
    else:
        pts_reserva = 0

    score = pts_poupanca + pts_equilibrio + pts_reserva
    rating, classificacao = _rating_e_classificacao(score)

    # Recomendação simples focada no ponto mais fraco
    if pts_poupanca < 35:
        recomendacao = "Procure poupar pelo menos 20% das suas receitas mensais reduzindo gastos recorrentes."
    elif pts_equilibrio < 20:
        recomendacao = "Tente manter as despesas em Lazer e Outros abaixo de 30% do total de gastos."
    elif pts_reserva < 12:
        recomendacao = "Reforce o saldo das carteiras para criar uma reserva equivalente às despesas do período."
    else:
        recomendacao = "Excelente gestão financeira! Boa capacidade de poupança, reserva sólida e despesas equilibradas."

    return {
        "total_receitas": total_receitas,
        "total_despesas": total_despesas,
        "saldo_total": saldo_total,
        "taxa_poupanca": taxa_poupanca,
        "score": score,
        "rating": rating,
        "classificacao": classificacao,
        "recomendacao": recomendacao,
    }
