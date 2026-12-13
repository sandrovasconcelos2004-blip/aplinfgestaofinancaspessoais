<?xml version="1.0" encoding="UTF-8"?>
<xsl:stylesheet version="1.0" xmlns:xsl="http://www.w3.org/1999/XSL/Transform">

    <xsl:output method="html" encoding="UTF-8" indent="yes" omit-xml-declaration="yes"/>

    <xsl:template match="/AvaliacaoFinanceira">
        <div class="relatorio-score">
            <!-- Cartão principal de destaque do Score -->
            <section class="cartao-score-hero rating-{Rating}">
                <div class="score-hero-info">
                    <span class="score-etiqueta">Avaliação de Saúde Financeira</span>
                    <h1 class="score-titulo">
                        <xsl:value-of select="Classificacao"/>
                    </h1>
                    <p class="score-meta">
                        Utilizador: <strong><xsl:value-of select="Utilizador"/></strong>
                        <xsl:text> · Período: </xsl:text>
                        <strong><xsl:value-of select="DataInicio"/></strong>
                        <xsl:text> a </xsl:text>
                        <strong><xsl:value-of select="DataFim"/></strong>
                    </p>
                </div>

                <div class="score-hero-badge">
                    <div class="score-circulo">
                        <strong class="score-numero">
                            <xsl:value-of select="Score"/>
                        </strong>
                        <span class="score-de-100">/ 100</span>
                    </div>
                    <span class="badge-rating rating-{Rating}">
                        Rating <xsl:value-of select="Rating"/>
                    </span>
                </div>
            </section>

            <!-- Resumo financeiro do período -->
            <section class="quadro-resumo score-resumo-grid">
                <div class="bloco-resumo">
                    <span class="rotulo-resumo">Total de receitas</span>
                    <strong class="valor-resumo valor-receita">
                        +<xsl:value-of select="translate(TotalReceitas, '.', ',')"/> €
                    </strong>
                </div>
                <div class="bloco-resumo">
                    <span class="rotulo-resumo">Total de despesas</span>
                    <strong class="valor-resumo valor-despesa">
                        −<xsl:value-of select="translate(TotalDespesas, '.', ',')"/> €
                    </strong>
                </div>
                <div class="bloco-resumo">
                    <span class="rotulo-resumo">Saldo total</span>
                    <strong class="valor-resumo">
                        <xsl:value-of select="translate(SaldoTotal, '.', ',')"/> €
                    </strong>
                </div>
                <div class="bloco-resumo">
                    <span class="rotulo-resumo">Taxa de poupança</span>
                    <strong class="valor-resumo">
                        <xsl:value-of select="translate(TaxaPoupanca, '.', ',')"/>%
                    </strong>
                </div>
            </section>

            <!-- Recomendação -->
            <section class="quadro-relatorio">
                <h2>Recomendação</h2>
                <div class="item-recomendacao">
                    <p><xsl:value-of select="Recomendacao"/></p>
                </div>
            </section>
        </div>
    </xsl:template>

</xsl:stylesheet>
