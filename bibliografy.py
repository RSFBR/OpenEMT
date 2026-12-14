"""
bibliografy.py
Referências usadas no desenvolvimento do OpenEMT.
"""

REFERENCES = [
    "DOMMEL, H. W. EMTP Theory Book. 2. ed. Vancouver: Microtran Power System Analysis "
    "Corporation, 1992.",
    "DOMMEL, H. W. Digital computer solution of electromagnetic transients in single- and "
    "multiphase networks. IEEE Transactions on Power Apparatus and Systems, v. PAS-88, n. 4, "
    "p. 388-399, 1969.",
    "ZANETTA JR., L. C. Transitórios Eletromagnéticos em Sistemas de Potência. São Paulo: "
    "Edusp, 2003. (Coleção Acadêmica, 52). (modelos de acompanhamento pela regra trapezoidal, "
    "linhas por ondas trafegantes e transformação modal, manobras e sobretensões)",
    "GOMES JR., S. Modelagem e Métodos Numéricos para Análise Linear de Estabilidade "
    "Eletromecânica, Ressonância Subsíncrona, Transitórios Eletromagnéticos e Desempenho "
    "Harmônico de Sistemas de Potência. 2002. x, 520 p. Tese (Doutorado em Engenharia "
    "Elétrica) - COPPE, Universidade Federal do Rio de Janeiro, Rio de Janeiro, 2002.",
    "AZEVEDO, R. G. de. Metodologia Fasorial para Simulação de Transitórios Eletromagnéticos "
    "de Manobra. 2024. 340 f. Tese (Doutorado em Engenharia Elétrica e de Telecomunicações) - "
    "Escola de Engenharia, Universidade Federal Fluminense, Niterói, 2024. Orientador: Sergio "
    "Gomes Junior. Coorientador: Thiago José Masseran Antunes Parreiras.",
    "CANADIAN/AMERICAN EMTP USER GROUP. ATP Rule Book. Alternative Transients Program.",
    "WATSON, N.; ARRILLAGA, J. Power Systems Electromagnetic Transients Simulation. "
    "London: IET, 2003.",
    "MARTINEZ-VELASCO, J. A. (Ed.). Power System Transients: Parameter Determination. "
    "Boca Raton: CRC Press, 2010.",
]


def print_bibliography():
    print("\nBIBLIOGRAFIA")
    print("─" * 60)
    for i, r in enumerate(REFERENCES, 1):
        print(f"[{i}] {r}\n")
