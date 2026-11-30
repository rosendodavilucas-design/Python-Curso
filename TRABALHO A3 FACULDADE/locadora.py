
"""
PROJETO INTEGRADOR A3 - LOCADORA DE VEÍCULOS
Sistema de gerenciamento de veículos, clientes, colaboradores e locações.
POO com encapsulamento, getters/setters e validação em regras de alteração.
"""

from datetime import date
from pathlib import Path
import json
import math
import re
import shutil

ARQUIVO_DADOS = Path(__file__).with_name("dados_locadora.json")

TAXA_SEGURO = 0.25
MAX_DIAS = 365
MAX_DIARIA = 100000
ANO_MINIMO = 1900
MAX_PASSAGEIROS = 60

DISPONIVEL = "Disponível"
ALUGADO = "Alugado"
ATIVA = "Ativa"
CONCLUIDA = "Concluída"

ALIAS_STATUS = {"Disponivel": DISPONIVEL, "Concluida": CONCLUIDA}

CATEGORIAS = ["Econômico", "Sedan", "SUV", "Picape"]
CAMBIOS = ["Manual", "Automático"]
COMBUSTIVEIS = ["Flex", "Gasolina", "Diesel", "Elétrico"]


# ============================================================
# FUNÇÕES DE VALIDAÇÃO
# ============================================================

def somente_digitos(texto):
    return "".join(c for c in str(texto) if c in "0123456789")


def normalizar_placa(placa):
    """Tolera um hífen ou espaço depois das três primeiras letras."""
    placa = str(placa).strip()

    if not placa.isascii():
        return ""

    placa = placa.upper()

    if len(placa) > 7 and placa[3] in "- ":
        placa = placa[:3] + placa[4:]

    return placa


def normalizar_status(status):
    return ALIAS_STATUS.get(status, status)


PLACA_ANTIGA = re.compile(r"[A-Z]{3}[0-9]{4}")
PLACA_MERCOSUL = re.compile(r"[A-Z]{3}[0-9][A-Z][0-9]{2}")


def placa_valida(placa):
    return bool(
        PLACA_ANTIGA.fullmatch(placa)
        or PLACA_MERCOSUL.fullmatch(placa)
    )


def cpf_valido(cpf):
    """Valida o formato e os dígitos verificadores do CPF."""
    if not isinstance(cpf, str):
        return False

    if not re.fullmatch(r"[0-9.\-\s]+", cpf):
        return False

    cpf = somente_digitos(cpf)

    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False

    for tamanho in (9, 10):
        soma = sum(
            int(cpf[i]) * (tamanho + 1 - i)
            for i in range(tamanho)
        )

        digito = (soma * 10) % 11 % 10

        if digito != int(cpf[tamanho]):
            return False

    return True


def telefone_valido(telefone):
    """Aceita telefone com DDD, com ou sem formatação."""
    if not isinstance(telefone, str):
        return False

    if not re.fullmatch(r"[0-9()+\-\s]+", telefone):
        return False

    quantidade = len(somente_digitos(telefone))

    return quantidade in (10, 11)


def texto_obrigatorio(valor, campo):
    if not isinstance(valor, str) or not valor.strip():
        raise ValueError(f"O campo {campo} não pode ficar vazio.")

    return valor.strip()


def inteiro_entre(valor, minimo, maximo, campo):
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise ValueError(f"O campo {campo} deve ser um número inteiro.")

    if not minimo <= valor <= maximo:
        raise ValueError(
            f"O campo {campo} deve estar entre {minimo} e {maximo}."
        )

    return valor


def numero_positivo(valor, campo):
    if (
        isinstance(valor, bool)
        or not isinstance(valor, (int, float))
        or not math.isfinite(valor)
        or valor <= 0
    ):
        raise ValueError(f"O campo {campo} deve ser maior que zero.")

    return float(valor)


def ler_data(valor, campo):
    """Aceita somente datas no formato exato AAAA-MM-DD."""
    texto = str(valor)

    try:
        data = date.fromisoformat(texto)

        if data.isoformat() != texto:
            raise ValueError

        return data

    except ValueError:
        raise ValueError(
            f"Data inválida em {campo}: {valor!r}. "
            "Use o formato AAAA-MM-DD."
        ) from None


def validar_diaria(valor):
    """Valida o limite e o arredondamento da diária."""
    valor = numero_positivo(valor, "valor da diária")

    if valor > MAX_DIARIA:
        raise ValueError(
            f"A diária não pode passar de R$ {MAX_DIARIA}."
        )

    valor = round(valor, 2)

    if valor <= 0:
        raise ValueError(
            "O valor da diária deve ser de pelo menos R$ 0,01."
        )

    return valor


# ============================================================
# FUNÇÕES DE ENTRADA (CONSOLE)
# ============================================================

def ler_texto(mensagem):
    while True:
        valor = input(mensagem).strip()

        if valor:
            return valor

        print("Campo obrigatório. Tente novamente.")


def ler_int(mensagem, minimo=0, maximo=None):
    while True:
        try:
            valor = int(input(mensagem))
        except ValueError:
            print("Digite um número inteiro válido.")
            continue

        if valor < minimo:
            print(f"O valor mínimo é {minimo}.")
        elif maximo is not None and valor > maximo:
            print(f"O valor máximo é {maximo}.")
        else:
            return valor


def ler_float(mensagem, minimo=0, maximo=None):
    while True:
        try:
            valor = float(input(mensagem).replace(",", "."))
        except ValueError:
            print("Digite um valor numérico válido.")
            continue

        if not math.isfinite(valor) or valor < minimo:
            print(f"Digite um valor maior ou igual a {minimo}.")
        elif maximo is not None and valor > maximo:
            print(f"O valor máximo é {maximo}.")
        else:
            return valor


def ler_cpf():
    while True:
        cpf = input("CPF: ")

        if cpf_valido(cpf):
            return somente_digitos(cpf)

        print("CPF inválido. Digite um CPF válido.")


def ler_placa():
    while True:
        placa = normalizar_placa(input("Placa: "))

        if placa_valida(placa):
            return placa

        print("Placa inválida. Use ABC1234 ou ABC1D23.")


def ler_telefone():
    while True:
        telefone = input("Telefone (com DDD): ")

        if telefone_valido(telefone):
            return somente_digitos(telefone)

        print(
            "Telefone inválido. Digite DDD + número "
            "(10 ou 11 dígitos)."
        )


def escolher_opcao(titulo, opcoes):
    print(f"\n{titulo}")

    for i, opcao in enumerate(opcoes, 1):
        print(f"{i} - {opcao}")

    escolha = ler_int("Escolha: ", 1, len(opcoes))

    return opcoes[escolha - 1]


def escolher_da_lista(titulo, itens, descricao):
    print(f"\n{titulo}")

    for i, item in enumerate(itens, 1):
        print(f"{i} - {descricao(item)}")

    return itens[ler_int("Número: ", 1, len(itens)) - 1]


def executar_menu(titulo, opcoes, rotulo_saida="Voltar"):
    """Mostra um menu numerado e repete até o usuário sair."""
    while True:
        print(f"\n========== {titulo} ==========")

        for i, (texto, _) in enumerate(opcoes, 1):
            print(f"{i} - {texto}")

        print(f"0 - {rotulo_saida}")

        escolha = input("Escolha uma opção: ").strip()

        if escolha == "0":
            return

        try:
            numero = int(escolha)
        except ValueError:
            numero = -1

        if 1 <= numero <= len(opcoes):
            opcoes[numero - 1][1]()
        else:
            print("Opção inválida.")


# ============================================================
# CLASSES DO DOMÍNIO
# ============================================================

class Veiculo:
    def __init__(
        self,
        placa,
        modelo,
        ano,
        valor_diaria,
        marca="Não informada",
        categoria="Não definida",
        passageiros=5,
        cambio="Não informado",
        combustivel="Não informado",
        status=DISPONIVEL
    ):

        placa = normalizar_placa(placa)

        if not placa_valida(placa):
            raise ValueError(
                "Placa inválida. Use ABC1234 ou ABC1D23."
            )

        status = normalizar_status(status)

        if status not in (DISPONIVEL, ALUGADO):
            raise ValueError("Situação do veículo inválida.")

        self.__placa = placa
        self.__modelo = texto_obrigatorio(modelo, "modelo")
        self.__marca = texto_obrigatorio(marca, "marca")
        self.__categoria = texto_obrigatorio(categoria, "categoria")
        self.__cambio = texto_obrigatorio(cambio, "câmbio")
        self.__combustivel = texto_obrigatorio(
            combustivel, "combustível"
        )

        self.__ano = inteiro_entre(
            ano, ANO_MINIMO, date.today().year + 1, "ano"
        )

        self.__passageiros = inteiro_entre(
            passageiros, 1, MAX_PASSAGEIROS, "passageiros"
        )

        self.__status = status
        self.__valor_diaria = 0.0
        self.valor_diaria = valor_diaria

    # ---- Getters ----

    @property
    def placa(self):
        return self.__placa

    @property
    def modelo(self):
        return self.__modelo

    @property
    def marca(self):
        return self.__marca

    @property
    def categoria(self):
        return self.__categoria

    @property
    def ano(self):
        return self.__ano

    @property
    def passageiros(self):
        return self.__passageiros

    @property
    def cambio(self):
        return self.__cambio

    @property
    def combustivel(self):
        return self.__combustivel

    @property
    def status(self):
        return self.__status

    @property
    def disponivel(self):
        return self.__status == DISPONIVEL

    # ---- Getter e Setter ----

    @property
    def valor_diaria(self):
        return self.__valor_diaria

    @valor_diaria.setter
    def valor_diaria(self, valor):
        self.__valor_diaria = validar_diaria(valor)

    # ---- Alteração de estado ----

    def alugar(self):
        if self.__status == ALUGADO:
            raise ValueError("Este veículo já está alugado.")

        self.__status = ALUGADO

    def devolver(self):
        if self.__status == DISPONIVEL:
            raise ValueError("Este veículo não está alugado.")

        self.__status = DISPONIVEL

    # ---- Apresentação e persistência ----

    def linha(self):
        return (
            f"{self.__placa} | {self.__marca} {self.__modelo} | "
            f"{self.__categoria} | {self.__passageiros} passageiros | "
            f"R$ {self.__valor_diaria:.2f}/dia"
        )

    def descricao(self):
        return (
            f"Placa: {self.__placa}"
            f"\nMarca: {self.__marca}"
            f"\nModelo: {self.__modelo}"
            f"\nAno: {self.__ano}"
            f"\nCategoria: {self.__categoria}"
            f"\nPassageiros: {self.__passageiros}"
            f"\nCâmbio: {self.__cambio}"
            f"\nCombustível: {self.__combustivel}"
            f"\nDiária: R$ {self.__valor_diaria:.2f}"
            f"\nStatus: {self.__status}"
        )

    def to_dict(self):
        return {
            "placa": self.__placa,
            "modelo": self.__modelo,
            "ano": self.__ano,
            "valor_diaria": self.__valor_diaria,
            "status": self.__status,
            "marca": self.__marca,
            "categoria": self.__categoria,
            "passageiros": self.__passageiros,
            "cambio": self.__cambio,
            "combustivel": self.__combustivel,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            placa=d["placa"],
            modelo=d["modelo"],
            ano=d["ano"],
            valor_diaria=d["valor_diaria"],
            marca=d.get("marca", "Não informada"),
            categoria=d.get("categoria", "Não definida"),
            passageiros=d.get("passageiros", 5),
            cambio=d.get("cambio", "Não informado"),
            combustivel=d.get("combustivel", "Não informado"),
            status=d.get("status", DISPONIVEL),
        )


class Cliente:
    def __init__(self, cpf, nome, telefone):
        if not cpf_valido(cpf):
            raise ValueError("CPF inválido.")

        self.__cpf = somente_digitos(cpf)
        self.__nome = ""
        self.__telefone = ""

        self.nome = nome
        self.telefone = telefone

    @property
    def cpf(self):
        return self.__cpf

    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, valor):
        self.__nome = texto_obrigatorio(valor, "nome")

    @property
    def telefone(self):
        return self.__telefone

    @telefone.setter
    def telefone(self, valor):
        if not telefone_valido(valor):
            raise ValueError("Telefone inválido (use DDD + número).")

        self.__telefone = somente_digitos(valor)

    def to_dict(self):
        return {
            "cpf": self.__cpf,
            "nome": self.__nome,
            "telefone": self.__telefone
        }


class Colaborador:
    def __init__(self, matricula, nome, funcao):
        self.__matricula = texto_obrigatorio(
            matricula, "matrícula"
        )
        self.__nome = ""
        self.__funcao = ""

        self.nome = nome
        self.funcao = funcao

    @property
    def matricula(self):
        return self.__matricula

    @property
    def nome(self):
        return self.__nome

    @nome.setter
    def nome(self, valor):
        self.__nome = texto_obrigatorio(valor, "nome")

    @property
    def funcao(self):
        return self.__funcao

    @funcao.setter
    def funcao(self, valor):
        self.__funcao = texto_obrigatorio(valor, "função")

    def to_dict(self):
        return {
            "matricula": self.__matricula,
            "nome": self.__nome,
            "funcao": self.__funcao
        }


class Locacao:
    def __init__(
        self,
        codigo,
        veiculo,
        cliente,
        colaborador,
        dias,
        valor_diaria=None,
        data_inicio=None,
        status=ATIVA,
        data_devolucao=""
    ):

        inteiro_entre(codigo, 1, 10 ** 9, "código")

        if not isinstance(veiculo, Veiculo):
            raise ValueError("Veículo inválido.")

        if not isinstance(cliente, Cliente):
            raise ValueError("Cliente inválido.")

        if not isinstance(colaborador, Colaborador):
            raise ValueError("Colaborador inválido.")

        status = normalizar_status(status)

        if status not in (ATIVA, CONCLUIDA):
            raise ValueError("Situação da locação inválida.")

        if valor_diaria is None:
            valor_diaria = veiculo.valor_diaria

        valor_diaria = validar_diaria(valor_diaria)

        valores = self.calcular_valores(valor_diaria, dias)

        subtotal = valores["subtotal"]
        desconto = valores["desconto"]
        seguro = valores["seguro"]
        total = valores["total"]

        data_inicio = data_inicio or date.today().isoformat()
        inicio = ler_data(data_inicio, "data de início")

        if inicio > date.today():
            raise ValueError(
                "A data de início não pode ser futura."
            )

        if status == ATIVA and data_devolucao:
            raise ValueError(
                "Locação ativa não pode ter data de devolução."
            )

        if status == CONCLUIDA:
            if not data_devolucao:
                raise ValueError(
                    "Locação concluída sem data de devolução."
                )

            devolucao = ler_data(
                data_devolucao, "data de devolução"
            )

            if devolucao < inicio:
                raise ValueError(
                    "Data de devolução anterior à data de início."
                )

            if devolucao > date.today():
                raise ValueError(
                    "A data de devolução não pode ser futura."
                )

        self.__codigo = codigo
        self.__veiculo = veiculo
        self.__cliente = cliente
        self.__colaborador = colaborador
        self.__dias = dias
        self.__valor_diaria = float(valor_diaria)
        self.__subtotal = subtotal
        self.__desconto = desconto
        self.__seguro = seguro
        self.__total = total
        self.__data_inicio = str(data_inicio)
        self.__status = status
        self.__data_devolucao = data_devolucao

    # ---- Regras de negócio ----

    @staticmethod
    def percentual_desconto(dias):
        if dias >= 10:
            return 0.20

        if dias >= 6:
            return 0.10

        if dias >= 3:
            return 0.05

        return 0.0

    @staticmethod
    def calcular_valores(valor_diaria, dias):
        """Calcula subtotal, desconto, seguro e total."""
        valor_diaria = validar_diaria(valor_diaria)
        inteiro_entre(dias, 1, MAX_DIAS, "dias")

        percentual = Locacao.percentual_desconto(dias)

        subtotal = round(valor_diaria * dias, 2)
        desconto = round(subtotal * percentual, 2)
        seguro = round(
            (subtotal - desconto) * TAXA_SEGURO, 2
        )
        total = round(
            subtotal - desconto + seguro, 2
        )

        return {
            "subtotal": subtotal,
            "percentual": percentual,
            "desconto": desconto,
            "seguro": seguro,
            "total": total
        }

    # ---- Getters ----

    @property
    def codigo(self):
        return self.__codigo

    @property
    def veiculo(self):
        return self.__veiculo

    @property
    def cliente(self):
        return self.__cliente

    @property
    def colaborador(self):
        return self.__colaborador

    @property
    def dias(self):
        return self.__dias

    @property
    def valor_diaria(self):
        return self.__valor_diaria

    @property
    def subtotal(self):
        return self.__subtotal

    @property
    def desconto(self):
        return self.__desconto

    @property
    def seguro(self):
        return self.__seguro

    @property
    def total(self):
        return self.__total

    @property
    def data_inicio(self):
        return self.__data_inicio

    @property
    def data_devolucao(self):
        return self.__data_devolucao

    @property
    def status(self):
        return self.__status

    @property
    def ativa(self):
        return self.__status == ATIVA

    # ---- Alteração de estado ----

    def encerrar(self):
        """Registra a devolução sem permitir encerramento duplicado."""
        if not self.ativa:
            raise ValueError("Esta locação já foi encerrada.")

        hoje = date.today()
        inicio = ler_data(
            self.__data_inicio, "data de início"
        )

        if hoje < inicio:
            raise ValueError(
                "Não é possível devolver antes da data de início."
            )

        self.__veiculo.devolver()
        self.__status = CONCLUIDA
        self.__data_devolucao = hoje.isoformat()

        return self.__total

    # ---- Apresentação e persistência ----

    def resumo(self):
        percentual = self.percentual_desconto(self.__dias)

        return (
            f"Veículo: {self.__veiculo.marca} "
            f"{self.__veiculo.modelo}"
            f"\nDiária: R$ {self.__valor_diaria:.2f}"
            f"\nQuantidade de dias: {self.__dias}"
            f"\nSubtotal: R$ {self.__subtotal:.2f}"
            f"\nDesconto ({percentual:.0%}): "
            f"R$ {self.__desconto:.2f}"
            f"\nSeguro ({TAXA_SEGURO:.0%}): "
            f"R$ {self.__seguro:.2f}"
            f"\nTOTAL: R$ {self.__total:.2f}"
        )

    def to_dict(self):
        return {
            "codigo": self.__codigo,
            "placa": self.__veiculo.placa,
            "cpf_cliente": self.__cliente.cpf,
            "matricula_colaborador": self.__colaborador.matricula,
            "data_inicio": self.__data_inicio,
            "dias": self.__dias,
            "valor_diaria": self.__valor_diaria,
            "desconto": self.__desconto,
            "seguro": self.__seguro,
            "total": self.__total,
            "status": self.__status,
            "data_devolucao": self.__data_devolucao,
        }


# ============================================================
# SISTEMA PRINCIPAL
# ============================================================

class Locadora:
    def __init__(self):
        self.__veiculos = {}
        self.__clientes = {}
        self.__colaboradores = {}
        self.__locacoes = []
        self.__proximo_codigo = 1
        self.__nao_salvo = False

        self.__carregar_dados()

        if not self.__veiculos:
            self.__criar_veiculos_iniciais()

    # -------------------------
    # DADOS E ARMAZENAMENTO
    # -------------------------

    def salvar_dados(self):
        dados = {
            "veiculos": [
                v.to_dict() for v in self.__veiculos.values()
            ],
            "clientes": [
                c.to_dict() for c in self.__clientes.values()
            ],
            "colaboradores": [
                c.to_dict() for c in self.__colaboradores.values()
            ],
            "locacoes": [
                l.to_dict() for l in self.__locacoes
            ],
            "proximo_codigo": self.__proximo_codigo,
        }

        temporario = ARQUIVO_DADOS.with_name(
            ARQUIVO_DADOS.name + ".tmp"
        )

        try:
            temporario.write_text(
                json.dumps(
                    dados,
                    ensure_ascii=False,
                    indent=4
                ),
                encoding="utf-8"
            )

            temporario.replace(ARQUIVO_DADOS)
            self.__nao_salvo = False

            return True

        except (OSError, TypeError, ValueError) as erro:
            self.__nao_salvo = True

            print(
                f"ATENÇÃO: não foi possível gravar o arquivo ({erro})."
            )

            try:
                if temporario.exists():
                    temporario.unlink()
            except OSError:
                pass

            return False

    def __carregar_dados(self):
        if not ARQUIVO_DADOS.exists():
            return

        try:
            dados = json.loads(
                ARQUIVO_DADOS.read_text(encoding="utf-8")
            )

            if not isinstance(dados, dict):
                raise ValueError(
                    "estrutura principal do arquivo inválida"
                )

            # Montagem em estruturas temporárias.
            veiculos = {}

            for item in dados.get("veiculos", []):
                v = Veiculo.from_dict(item)

                self.__sem_duplicata(
                    veiculos, v.placa, "Veículo"
                )

                veiculos[v.placa] = v

            clientes = {}

            for item in dados.get("clientes", []):
                c = Cliente(
                    item["cpf"],
                    item["nome"],
                    item["telefone"]
                )

                self.__sem_duplicata(
                    clientes, c.cpf, "Cliente"
                )

                clientes[c.cpf] = c

            colaboradores = {}

            for item in dados.get("colaboradores", []):
                c = Colaborador(
                    item["matricula"],
                    item["nome"],
                    item["funcao"]
                )

                self.__sem_duplicata(
                    colaboradores,
                    c.matricula,
                    "Colaborador"
                )

                colaboradores[c.matricula] = c

            locacoes = []

            for item in dados.get("locacoes", []):
                locacoes.append(
                    Locacao(
                        codigo=item["codigo"],
                        veiculo=veiculos[
                            normalizar_placa(item["placa"])
                        ],
                        cliente=clientes[
                            somente_digitos(item["cpf_cliente"])
                        ],
                        colaborador=colaboradores[
                            str(
                                item["matricula_colaborador"]
                            ).strip()
                        ],
                        dias=item["dias"],
                        valor_diaria=item["valor_diaria"],
                        data_inicio=item["data_inicio"],
                        status=item.get("status", ATIVA),
                        data_devolucao=item.get(
                            "data_devolucao", ""
                        ),
                    )
                )

            codigos = [l.codigo for l in locacoes]

            if len(codigos) != len(set(codigos)):
                raise ValueError(
                    "há códigos de locação repetidos no arquivo"
                )

            self.__verificar_consistencia(
                veiculos, locacoes
            )

            proximo = dados.get("proximo_codigo", 1)

            if (
                isinstance(proximo, bool)
                or not isinstance(proximo, int)
                or proximo < 1
            ):
                raise ValueError(
                    "próximo código de locação inválido"
                )

            maior = max(
                (l.codigo for l in locacoes),
                default=0
            )

            self.__proximo_codigo = max(
                proximo, maior + 1
            )

            # Só substitui os dados atuais depois de validar tudo.
            self.__veiculos = veiculos
            self.__clientes = clientes
            self.__colaboradores = colaboradores
            self.__locacoes = locacoes

        except (
            OSError,
            ValueError,
            TypeError,
            KeyError,
            AttributeError
        ) as erro:

            motivo = (
                f"campo ou registro ausente ({erro})"
                if isinstance(erro, KeyError)
                else str(erro) or type(erro).__name__
            )

            print(
                "Aviso: não foi possível carregar os dados anteriores."
            )
            print(f"Motivo: {motivo}")

            try:
                copia = ARQUIVO_DADOS.with_name(
                    ARQUIVO_DADOS.name + ".bak"
                )

                shutil.copy(ARQUIVO_DADOS, copia)

                print(
                    "Uma cópia do arquivo original foi guardada em: "
                    f"{copia.name}"
                )

            except OSError:
                print(
                    "Não foi possível criar a cópia de segurança."
                )

    @staticmethod
    def __sem_duplicata(destino, chave, rotulo):
        if chave in destino:
            raise ValueError(
                f"{rotulo} duplicado no arquivo: {chave}"
            )

    @staticmethod
    def __verificar_consistencia(veiculos, locacoes):
        """Verifica se o estado dos veículos concorda com as locações."""
        ativas = {}

        for l in locacoes:
            if l.ativa:
                placa = l.veiculo.placa

                if placa in ativas:
                    raise ValueError(
                        f"o veículo {placa} tem mais de uma locação ativa"
                    )

                ativas[placa] = l

        for placa, v in veiculos.items():
            if v.disponivel and placa in ativas:
                raise ValueError(
                    f"o veículo {placa} está disponível, "
                    "mas tem locação ativa"
                )

            if not v.disponivel and placa not in ativas:
                raise ValueError(
                    f"o veículo {placa} está alugado, "
                    "mas não tem locação ativa"
                )

    def __persistir(self, sucesso):
        """Confirma a operação somente quando o arquivo foi gravado."""
        if self.salvar_dados():
            print(sucesso)
        else:
            print(
                "ATENÇÃO: a operação foi feita apenas na memória "
                "e NÃO foi salva no arquivo.\n"
                "Se o programa fechar agora, ela será perdida. "
                "Uma nova tentativa de gravação ocorrerá "
                "na próxima operação."
            )

    def __encerrar(self):
        while self.__nao_salvo and not self.salvar_dados():
            escolha = escolher_opcao(
                "Há alterações NÃO salvas. O que deseja fazer?",
                [
                    "Tentar salvar de novo",
                    "Sair sem salvar (perde as alterações)"
                ]
            )

            if escolha != "Tentar salvar de novo":
                print(
                    "Saindo SEM salvar. "
                    "As alterações recentes foram perdidas."
                )
                return

        print("Dados salvos. Até mais!")

    def __criar_veiculos_iniciais(self):
        exemplos = [
            Veiculo(
                "ABC1D23", "Onix", 2022, 100.00,
                marca="Chevrolet",
                categoria="Econômico",
                passageiros=5,
                cambio="Manual",
                combustivel="Flex"
            ),
            Veiculo(
                "DEF4G56", "Corolla", 2023, 180.00,
                marca="Toyota",
                categoria="Sedan",
                passageiros=5,
                cambio="Automático",
                combustivel="Flex"
            ),
            Veiculo(
                "HIJ7K89", "Creta", 2024, 220.00,
                marca="Hyundai",
                categoria="SUV",
                passageiros=5,
                cambio="Automático",
                combustivel="Flex"
            ),
            Veiculo(
                "LMN1O23", "Strada", 2023, 200.00,
                marca="Fiat",
                categoria="Picape",
                passageiros=5,
                cambio="Manual",
                combustivel="Flex"
            ),
        ]

        for veiculo in exemplos:
            self.__veiculos[veiculo.placa] = veiculo

        self.salvar_dados()

    def __veiculos_disponiveis(self):
        return [
            v for v in self.__veiculos.values()
            if v.disponivel
        ]

    # -------------------------
    # VEÍCULOS
    # -------------------------

    def cadastrar_veiculo(self):
        print("\n--- CADASTRO DE VEÍCULO ---")

        placa = ler_placa()

        if placa in self.__veiculos:
            print("Já existe um veículo com essa placa.")
            return

        marca = ler_texto("Marca: ")
        modelo = ler_texto("Modelo: ")

        ano = ler_int(
            "Ano: ",
            ANO_MINIMO,
            date.today().year + 1
        )

        diaria = ler_float(
            "Valor da diária: R$ ",
            0.01,
            MAX_DIARIA
        )

        categoria = escolher_opcao(
            "Categoria:",
            CATEGORIAS
        )

        passageiros = ler_int(
            "Quantidade de passageiros: ",
            1,
            MAX_PASSAGEIROS
        )

        cambio = escolher_opcao(
            "Câmbio:",
            CAMBIOS
        )

        combustivel = escolher_opcao(
            "Combustível:",
            COMBUSTIVEIS
        )

        try:
            veiculo = Veiculo(
                placa,
                modelo,
                ano,
                diaria,
                marca=marca,
                categoria=categoria,
                passageiros=passageiros,
                cambio=cambio,
                combustivel=combustivel
            )

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__veiculos[veiculo.placa] = veiculo

        self.__persistir(
            "Veículo cadastrado com sucesso!"
        )

    def listar_veiculos(self):
        print("\n--- FROTA DE VEÍCULOS ---")

        if not self.__veiculos:
            print("Nenhum veículo cadastrado.")
            return

        for v in self.__veiculos.values():
            print()
            print(v.descricao())

    def listar_disponiveis(self):
        disponiveis = self.__veiculos_disponiveis()

        if not disponiveis:
            print("Não existem veículos disponíveis.")
            return

        print("\n--- VEÍCULOS DISPONÍVEIS ---")

        for v in disponiveis:
            print(v.linha())

    def filtrar_veiculos(self):
        print("\n--- FILTRAR VEÍCULOS ---")

        if not self.__veiculos_disponiveis():
            print("Não existem veículos disponíveis.")
            return

        categoria = escolher_opcao(
            "Escolha uma categoria:",
            ["Todas"] + CATEGORIAS
        )

        preco_maximo = ler_float(
            "Preço máximo da diária (0 para ignorar): R$ ",
            0
        )

        passageiros = ler_int(
            "Mínimo de passageiros (0 para ignorar): ",
            0
        )

        encontrados = [
            v for v in self.__veiculos_disponiveis()
            if (
                categoria == "Todas"
                or v.categoria == categoria
            )
            and (
                preco_maximo == 0
                or v.valor_diaria <= preco_maximo
            )
            and (
                passageiros == 0
                or v.passageiros >= passageiros
            )
        ]

        if not encontrados:
            print(
                "Nenhum veículo encontrado com esses filtros."
            )
            return

        print("\n--- RESULTADO ---")

        for v in encontrados:
            print(v.linha())

    def alterar_diaria(self):
        print("\n--- ALTERAR VALOR DA DIÁRIA ---")

        if not self.__veiculos:
            print("Nenhum veículo cadastrado.")
            return

        veiculo = escolher_da_lista(
            "Veículo:",
            list(self.__veiculos.values()),
            lambda v: v.linha()
        )

        novo_valor = ler_float(
            "Novo valor da diária: R$ ",
            0.01,
            MAX_DIARIA
        )

        try:
            veiculo.valor_diaria = novo_valor

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__persistir(
            "Valor atualizado com sucesso."
        )

        print(
            "(Locações já registradas mantêm o valor antigo.)"
        )

    def excluir_veiculo(self):
        print("\n--- EXCLUIR VEÍCULO ---")

        if not self.__veiculos:
            print("Nenhum veículo cadastrado.")
            return

        veiculo = escolher_da_lista(
            "Veículo:",
            list(self.__veiculos.values()),
            lambda v: v.linha()
        )

        if not veiculo.disponivel:
            print(
                "Não é possível excluir um veículo alugado."
            )
            return

        if any(
            l.veiculo is veiculo
            for l in self.__locacoes
        ):
            print(
                "Não é possível excluir um veículo "
                "com histórico de locações."
            )
            return

        del self.__veiculos[veiculo.placa]

        self.__persistir(
            "Veículo excluído com sucesso."
        )

    # -------------------------
    # CLIENTES
    # -------------------------

    def cadastrar_cliente(self):
        print("\n--- CADASTRO DE CLIENTE ---")

        cpf = ler_cpf()

        if cpf in self.__clientes:
            print(
                "Já existe um cliente cadastrado com esse CPF."
            )
            return

        nome = ler_texto("Nome completo: ")
        telefone = ler_telefone()

        try:
            cliente = Cliente(
                cpf,
                nome,
                telefone
            )

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__clientes[cliente.cpf] = cliente

        self.__persistir(
            "Cliente cadastrado com sucesso!"
        )

    def listar_clientes(self):
        print("\n--- CLIENTES CADASTRADOS ---")

        if not self.__clientes:
            print("Nenhum cliente cadastrado.")
            return

        for c in self.__clientes.values():
            print(
                f"CPF: {c.cpf} | "
                f"Nome: {c.nome} | "
                f"Telefone: {c.telefone}"
            )

    # -------------------------
    # COLABORADORES
    # -------------------------

    def cadastrar_colaborador(self):
        print("\n--- CADASTRO DE COLABORADOR ---")

        matricula = ler_texto("Matrícula: ")

        if matricula in self.__colaboradores:
            print("Matrícula já cadastrada.")
            return

        nome = ler_texto("Nome: ")
        funcao = ler_texto("Função: ")

        try:
            colaborador = Colaborador(
                matricula,
                nome,
                funcao
            )

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__colaboradores[
            colaborador.matricula
        ] = colaborador

        self.__persistir(
            "Colaborador cadastrado com sucesso!"
        )

    def listar_colaboradores(self):
        print("\n--- COLABORADORES ---")

        if not self.__colaboradores:
            print("Nenhum colaborador cadastrado.")
            return

        for c in self.__colaboradores.values():
            print(
                f"Matrícula: {c.matricula} | "
                f"Nome: {c.nome} | "
                f"Função: {c.funcao}"
            )

    # -------------------------
    # ÁREA DE CONSULTA DO CLIENTE
    # -------------------------

    def simular_locacao(self):
        print("\n--- SIMULAÇÃO DE LOCAÇÃO ---")

        disponiveis = self.__veiculos_disponiveis()

        if not disponiveis:
            print("Não existem veículos disponíveis.")
            return

        veiculo = escolher_da_lista(
            "Veículos disponíveis:",
            disponiveis,
            lambda v: v.linha()
        )

        dias = ler_int(
            "Quantidade de dias: ",
            1,
            MAX_DIAS
        )

        valores = Locacao.calcular_valores(
            veiculo.valor_diaria,
            dias
        )

        print("\n--- RESUMO DA SIMULAÇÃO ---")
        print(
            f"Veículo: {veiculo.marca} {veiculo.modelo}"
        )
        print(
            f"Diária: R$ {veiculo.valor_diaria:.2f}"
        )
        print(f"Período: {dias} dias")
        print(
            f"Subtotal: R$ {valores['subtotal']:.2f}"
        )
        print(
            f"Desconto ({valores['percentual']:.0%}): "
            f"R$ {valores['desconto']:.2f}"
        )
        print(
            f"Seguro ({TAXA_SEGURO:.0%}): "
            f"R$ {valores['seguro']:.2f}"
        )
        print(
            f"TOTAL: R$ {valores['total']:.2f}"
        )

        print(
            "\nEsta é apenas uma simulação. "
            "Nenhuma reserva foi realizada."
        )

    def area_cliente(self):
        executar_menu(
            "ÁREA DO CLIENTE",
            [
                (
                    "Ver veículos disponíveis",
                    self.listar_disponiveis
                ),
                (
                    "Filtrar veículos",
                    self.filtrar_veiculos
                ),
                (
                    "Simular valor de locação",
                    self.simular_locacao
                ),
            ]
        )

    # -------------------------
    # LOCAÇÕES E DEVOLUÇÕES
    # -------------------------

    def realizar_locacao(self):
        print("\n--- NOVA LOCAÇÃO ---")

        if not self.__clientes:
            print("Cadastre um cliente primeiro.")
            return

        if not self.__colaboradores:
            print("Cadastre um colaborador primeiro.")
            return

        disponiveis = self.__veiculos_disponiveis()

        if not disponiveis:
            print("Não existem veículos disponíveis.")
            return

        veiculo = escolher_da_lista(
            "Veículos disponíveis:",
            disponiveis,
            lambda v: v.linha()
        )

        cliente = escolher_da_lista(
            "Cliente:",
            list(self.__clientes.values()),
            lambda c: f"{c.nome} (CPF {c.cpf})"
        )

        colaborador = escolher_da_lista(
            "Colaborador responsável:",
            list(self.__colaboradores.values()),
            lambda c: f"{c.nome} ({c.funcao})"
        )

        dias = ler_int(
            "Quantidade de dias: ",
            1,
            MAX_DIAS
        )

        try:
            locacao = Locacao(
                self.__proximo_codigo,
                veiculo,
                cliente,
                colaborador,
                dias
            )

            veiculo.alugar()

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__locacoes.append(locacao)
        self.__proximo_codigo += 1

        self.__persistir(
            "Locação registrada com sucesso!"
        )

        print("\n========== DADOS DA LOCAÇÃO ==========")
        print(f"Código: {locacao.codigo}")
        print(f"Cliente: {cliente.nome}")
        print(locacao.resumo())
        print("========================================")

    def devolver_veiculo(self):
        print("\n--- DEVOLUÇÃO DE VEÍCULO ---")

        ativas = [
            l for l in self.__locacoes
            if l.ativa
        ]

        if not ativas:
            print("Não existem locações ativas.")
            return

        for l in ativas:
            print(
                f"Código: {l.codigo} | "
                f"Placa: {l.veiculo.placa} | "
                f"Cliente: {l.cliente.nome} | "
                f"Total: R$ {l.total:.2f}"
            )

        codigo = ler_int(
            "Código da locação: ",
            1
        )

        locacao = next(
            (l for l in ativas if l.codigo == codigo),
            None
        )

        if locacao is None:
            print(
                "Locação não encontrada entre as ativas."
            )
            return

        try:
            locacao.encerrar()

        except ValueError as erro:
            print("Erro:", erro)
            return

        self.__persistir(
            "Devolução registrada com sucesso."
        )

        print(
            "O veículo está disponível novamente."
        )

    # -------------------------
    # RELATÓRIOS
    # -------------------------

    def relatorio_locacoes(self):
        print("\n--- RELATÓRIO DE LOCAÇÕES ---")

        if not self.__locacoes:
            print("Nenhuma locação registrada.")
            return

        for l in self.__locacoes:
            if l.ativa:
                pagamento = "a receber (previsão)"
                devolucao = "ainda não devolvido"
            else:
                pagamento = "recebido"
                devolucao = l.data_devolucao

            print(
                f"\nCódigo: {l.codigo}"
                f"\nCliente: {l.cliente.nome}"
                f"\nColaborador: {l.colaborador.nome}"
                f"\nPlaca: {l.veiculo.placa}"
                f"\nRetirada: {l.data_inicio}"
                f"\nDevolução: {devolucao}"
                f"\nDias: {l.dias}"
                f"\nDesconto: R$ {l.desconto:.2f}"
                f"\nSeguro: R$ {l.seguro:.2f}"
                f"\nTotal: R$ {l.total:.2f} ({pagamento})"
                f"\nStatus: {l.status}"
            )

    def relatorio_faturamento(self):
        concluidas = [
            l for l in self.__locacoes
            if not l.ativa
        ]

        ativas = [
            l for l in self.__locacoes
            if l.ativa
        ]

        recebido = sum(
            l.total for l in concluidas
        )

        a_receber = sum(
            l.total for l in ativas
        )

        disponiveis = len(
            self.__veiculos_disponiveis()
        )

        print("\n--- RELATÓRIO FINANCEIRO ---")

        print(
            "Regra: o valor só é considerado recebido "
            "quando o veículo é devolvido."
        )

        print(
            f"Faturamento recebido ({len(concluidas)} "
            f"locação(ões) concluída(s)): R$ {recebido:.2f}"
        )

        print(
            f"A receber, previsão ({len(ativas)} "
            f"locação(ões) ativa(s)): R$ {a_receber:.2f}"
        )

        print(
            f"Total previsto (recebido + a receber): "
            f"R$ {recebido + a_receber:.2f}"
        )

        print(
            f"Veículos cadastrados: {len(self.__veiculos)}"
        )

        print(
            f"Veículos disponíveis: {disponiveis}"
        )

        print(
            f"Veículos alugados: "
            f"{len(self.__veiculos) - disponiveis}"
        )

        print(
            "\nObservação: o sistema não registra pagamentos "
            "reais. A classificação como recebido é uma regra "
            "adotada para o relatório do projeto."
        )

    # -------------------------
    # MENUS
    # -------------------------

    def menu_veiculos(self):
        executar_menu(
            "GERENCIAR FROTA",
            [
                (
                    "Cadastrar veículo",
                    self.cadastrar_veiculo
                ),
                (
                    "Listar veículos",
                    self.listar_veiculos
                ),
                (
                    "Filtrar veículos disponíveis",
                    self.filtrar_veiculos
                ),
                (
                    "Alterar valor da diária",
                    self.alterar_diaria
                ),
                (
                    "Excluir veículo",
                    self.excluir_veiculo
                ),
            ]
        )

    def menu_cadastros(self):
        executar_menu(
            "CADASTROS",
            [
                (
                    "Cadastrar cliente",
                    self.cadastrar_cliente
                ),
                (
                    "Listar clientes",
                    self.listar_clientes
                ),
                (
                    "Cadastrar colaborador",
                    self.cadastrar_colaborador
                ),
                (
                    "Listar colaboradores",
                    self.listar_colaboradores
                ),
            ]
        )

    def menu_relatorios(self):
        executar_menu(
            "RELATÓRIOS",
            [
                (
                    "Histórico de locações",
                    self.relatorio_locacoes
                ),
                (
                    "Relatório financeiro",
                    self.relatorio_faturamento
                ),
            ]
        )

    def menu(self):
        executar_menu(
            "SISTEMA DE LOCADORA A3",
            [
                (
                    "Gerenciar frota",
                    self.menu_veiculos
                ),
                (
                    "Cadastros",
                    self.menu_cadastros
                ),
                (
                    "Realizar locação",
                    self.realizar_locacao
                ),
                (
                    "Registrar devolução",
                    self.devolver_veiculo
                ),
                (
                    "Relatórios",
                    self.menu_relatorios
                ),
                (
                    "Área do cliente",
                    self.area_cliente
                ),
            ],
            rotulo_saida="Sair"
        )

        self.__encerrar()


# ============================================================
# INICIALIZAÇÃO DO PROGRAMA
# ============================================================

if __name__ == "__main__":
    sistema = Locadora()

    try:
        sistema.menu()

    except (KeyboardInterrupt, EOFError):
        if sistema.salvar_dados():
            print("\nEncerrado. Dados salvos.")
        else:
            print(
                "\nEncerrado. ATENÇÃO: as alterações recentes "
                "NÃO foram salvas."
            )
