"""
Projeto 04 - Observatorio de Vacinacoes e Imunizacoes no Pais
Script de coleta de dados do SI-PNI (OpenDataSUS)

Este script realiza o download dos arquivos disponibilizados
pelo OpenDataSUS e extrai os arquivos CSV para a pasta
dados/originais/.

A pasta de destino e definida a partir da localizacao deste
arquivo, tornando o projeto independente do computador utilizado.

Requisitos:
    Python 3
"""


# Importa o modulo os, utilizado para trabalhar com caminhos
# de arquivos e diretorios de forma independente do sistema operacional.
import os

# Importa o modulo zipfile, utilizado para abrir e extrair
# os arquivos compactados no formato ZIP.
import zipfile

# Importa o modulo urllib.request, utilizado para realizar
# o download dos arquivos disponibilizados na internet.
import urllib.request


# ---------------------------------------------------------------------------
# Configuracao dos recursos
# ---------------------------------------------------------------------------

# Dicionario que armazena os arquivos que serao coletados.
#
# A chave representa o nome que sera utilizado para identificar
# o arquivo baixado.
#
# O valor representa o endereco (URL) onde o arquivo esta
# disponibilizado pelo OpenDataSUS.
RECURSOS = {
    "vacinacao_jan_2025":
        "https://s3.sa-east-1.amazonaws.com/ckan.saude.gov.br/PNI/csv/vacinacao_jan_2025_csv.zip",
}


# Obtem o caminho absoluto da pasta onde este script esta localizado.
#
# Isso evita utilizar um caminho fixo do computador, permitindo que
# outros integrantes do grupo executem o projeto em seus proprios
# computadores.
BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


# Define o caminho da pasta onde os arquivos originais serao armazenados.
#
# A pasta dados/originais/ faz parte da estrutura do projeto e deve
# conter os arquivos exatamente como foram disponibilizados pela fonte.
ORIGINAIS_DIR = os.path.join(
    BASE_DIR,
    "dados",
    "originais"
)


# ---------------------------------------------------------------------------
# Funcao de download e extracao
# ---------------------------------------------------------------------------

def baixar_e_extrair(nome, url):
    """
    Baixa um arquivo ZIP e extrai os arquivos CSV encontrados
    para a pasta dados/originais/.

    Parametros:
        nome: nome utilizado para identificar o arquivo.
        url: endereco do arquivo disponibilizado pelo OpenDataSUS.

    Retorno:
        Lista contendo os caminhos dos arquivos CSV extraidos.
    """

    # Cria a pasta dados/originais/ caso ela ainda nao exista.
    #
    # O argumento exist_ok=True evita que ocorra um erro caso
    # a pasta ja tenha sido criada anteriormente.
    os.makedirs(
        ORIGINAIS_DIR,
        exist_ok=True
    )


    # Monta o caminho completo onde o arquivo ZIP sera salvo.
    #
    # O nome recebido pela funcao e utilizado para criar o nome
    # do arquivo compactado.
    caminho_zip = os.path.join(
        ORIGINAIS_DIR,
        f"{nome}.zip"
    )


    # Informa ao usuario que o download do arquivo foi iniciado.
    print(f"\nBaixando {nome} ...")


    # Faz o download do arquivo a partir da URL informada
    # e salva o resultado no caminho definido anteriormente.
    urllib.request.urlretrieve(
        url,
        caminho_zip
    )


    # Informa ao usuario que o arquivo baixado sera extraido.
    print(f"Extraindo {nome} ...")


    # Abre o arquivo ZIP no modo de leitura ("r").
    #
    # O bloco with garante que o arquivo seja fechado
    # corretamente apos a extracao.
    with zipfile.ZipFile(
        caminho_zip,
        "r"
    ) as zf:

        # Extrai todos os arquivos contidos no ZIP para
        # a pasta destinada aos arquivos originais.
        #
        # Dessa forma, os dados permanecem separados dos
        # arquivos organizados que serao produzidos posteriormente.
        zf.extractall(
            ORIGINAIS_DIR
        )


        # Percorre os arquivos existentes dentro do ZIP e
        # seleciona somente aqueles que possuem extensao .csv.
        #
        # lower() permite reconhecer tanto ".csv" quanto ".CSV".
        arquivos_csv = [
            os.path.join(
                ORIGINAIS_DIR,
                nome_arquivo
            )
            for nome_arquivo in zf.namelist()
            if nome_arquivo.lower().endswith(".csv")
        ]


    # Retorna a lista com os caminhos completos dos CSVs extraidos.
    return arquivos_csv


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main():
    """
    Executa o processo de coleta dos dados.

    Verifica se existem recursos configurados, apresenta
    informacoes sobre as pastas utilizadas e realiza o
    download e a extracao dos arquivos.
    """


    # Verifica se existe pelo menos um recurso configurado
    # no dicionario RECURSOS.
    #
    # Caso nao exista nenhum, o programa informa o usuario
    # e encerra a execucao.
    if not RECURSOS:

        print(
            "Nenhum recurso foi configurado."
        )

        return


    # Exibe um cabecalho para identificar o inicio da coleta.
    print("=" * 60)
    print("COLETA DE DADOS - SI-PNI")
    print("=" * 60)


    # Exibe o caminho da pasta principal do projeto.
    #
    # Essa informacao ajuda a verificar em qual local
    # os arquivos serao armazenados.
    print("\nPasta do projeto:")
    print(BASE_DIR)


    # Exibe o caminho da pasta onde os arquivos originais
    # serao armazenados.
    print("\nPasta dos arquivos originais:")
    print(ORIGINAIS_DIR)


    # Percorre todos os recursos cadastrados no dicionario.
    #
    # items() permite obter simultaneamente o nome do recurso
    # e a URL correspondente.
    for nome, url in RECURSOS.items():

        # Realiza o download do arquivo e sua posterior
        # extracao para a pasta dados/originais/.
        arquivos_csv = baixar_e_extrair(
            nome,
            url
        )


        # Percorre os CSVs encontrados dentro do arquivo ZIP.
        for caminho_csv in arquivos_csv:

            # Informa o caminho completo de cada CSV encontrado.
            print(
                f"CSV encontrado: {caminho_csv}"
            )


    # Exibe uma linha para indicar o final do processo.
    print("\n" + "=" * 60)
    print("COLETA FINALIZADA")
    print("=" * 60)


# ---------------------------------------------------------------------------
# Ponto de entrada do programa
# ---------------------------------------------------------------------------

# Verifica se este arquivo esta sendo executado diretamente.
#
# Quando essa condicao e verdadeira, a funcao main() e chamada
# e o processo de coleta e iniciado.
#
# Essa estrutura tambem permite que as funcoes deste arquivo
# sejam importadas por outro programa sem executar a coleta
# automaticamente.
if __name__ == "__main__":
    main()