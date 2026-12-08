import sqlite3
import random
from datetime import datetime

# ============================================================
# ATÉ VOCÊ SE LEMBRAR
# Jogo narrativo de escolhas - Python + SQLite
# Execute: python ate_voce_se_lembrar.py
# ============================================================

BANCO = "ate_voce_se_lembrar.db"


# ------------------------- BANCO DE DADOS -------------------------

def conectar():
    conexao = sqlite3.connect(BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    cursor = conexao.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS partidas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_jogador TEXT NOT NULL,
            dia_atual INTEGER DEFAULT 1,
            confianca INTEGER DEFAULT 30,
            proximidade INTEGER DEFAULT 0,
            memorias INTEGER DEFAULT 0,
            final TEXT,
            status TEXT DEFAULT 'Em andamento',
            criada_em TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS escolhas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            partida_id INTEGER NOT NULL,
            dia INTEGER NOT NULL,
            situacao TEXT NOT NULL,
            escolha TEXT NOT NULL,
            FOREIGN KEY (partida_id) REFERENCES partidas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS itens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            partida_id INTEGER NOT NULL,
            nome TEXT NOT NULL,
            descricao TEXT NOT NULL,
            FOREIGN KEY (partida_id) REFERENCES partidas(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS diario (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            partida_id INTEGER NOT NULL,
            dia INTEGER NOT NULL,
            anotacao TEXT NOT NULL,
            FOREIGN KEY (partida_id) REFERENCES partidas(id)
        )
    """)

    conexao.commit()
    return conexao


# ------------------------- FUNÇÕES GERAIS -------------------------

def linha():
    print("\n" + "=" * 62)


def pausar():
    input("\nPressione ENTER para continuar...")


def escolher(pergunta, opcoes):
    print("\n" + pergunta)
    for numero, opcao in enumerate(opcoes, start=1):
        print(f"  {numero}. {opcao}")

    while True:
        resposta = input("\nDigite sua escolha: ").strip()
        if resposta.isdigit() and 1 <= int(resposta) <= len(opcoes):
            return int(resposta)
        print("Opção inválida. Escolha um dos números apresentados.")


def obter_partida(cursor, partida_id):
    cursor.execute("""
        SELECT nome_jogador, dia_atual, confianca, proximidade, memorias, status
        FROM partidas WHERE id = ?
    """, (partida_id,))
    return cursor.fetchone()


def atualizar_status(cursor, conexao, partida_id, confianca=0,
                     proximidade=0, memorias=0):
    cursor.execute("""
        UPDATE partidas
        SET confianca = MIN(100, MAX(0, confianca + ?)),
            proximidade = MIN(100, MAX(0, proximidade + ?)),
            memorias = MAX(0, memorias + ?)
        WHERE id = ?
    """, (confianca, proximidade, memorias, partida_id))
    conexao.commit()


def registrar_escolha(cursor, conexao, partida_id, dia, situacao, escolha):
    cursor.execute("""
        INSERT INTO escolhas (partida_id, dia, situacao, escolha)
        VALUES (?, ?, ?, ?)
    """, (partida_id, dia, situacao, escolha))
    conexao.commit()


def registrar_diario(cursor, conexao, partida_id, dia, anotacao):
    cursor.execute("""
        INSERT INTO diario (partida_id, dia, anotacao)
        VALUES (?, ?, ?)
    """, (partida_id, dia, anotacao))
    conexao.commit()


def adicionar_item(cursor, conexao, partida_id, nome, descricao):
    cursor.execute("""
        SELECT id FROM itens WHERE partida_id = ? AND nome = ?
    """, (partida_id, nome))
    if cursor.fetchone() is None:
        cursor.execute("""
            INSERT INTO itens (partida_id, nome, descricao)
            VALUES (?, ?, ?)
        """, (partida_id, nome, descricao))
        conexao.commit()
        print(f"\n[ITEM ADICIONADO AO INVENTÁRIO: {nome}]")


def mostrar_status(cursor, partida_id):
    dados = obter_partida(cursor, partida_id)
    nome, dia, confianca, proximidade, memorias, status = dados

    print("\n--------------- STATUS DA HISTÓRIA ---------------")
    print(f"Jogador: {nome}")
    print(f"Dia: {dia} de 5")
    print(f"Confiança de Helena: {confianca}/100")
    print(f"Proximidade: {proximidade}/100")
    print(f"Memórias recuperadas: {memorias}")
    print(f"Situação: {status}")
    print("---------------------------------------------------")


def mostrar_inventario(cursor, partida_id):
    cursor.execute("""
        SELECT nome, descricao FROM itens
        WHERE partida_id = ? ORDER BY id
    """, (partida_id,))
    itens_encontrados = cursor.fetchall()

    linha()
    print("                 INVENTÁRIO")
    linha()

    if not itens_encontrados:
        print("Você ainda não encontrou nenhum objeto.")
    else:
        for nome, descricao in itens_encontrados:
            print(f"\n{nome}")
            print(descricao)

    pausar()


def mostrar_diario(cursor, partida_id):
    cursor.execute("""
        SELECT dia, anotacao FROM diario
        WHERE partida_id = ? ORDER BY id
    """, (partida_id,))
    anotacoes = cursor.fetchall()

    linha()
    print("                  DIÁRIO")
    linha()

    if not anotacoes:
        print("Seu diário ainda está vazio.")
    else:
        for dia, anotacao in anotacoes:
            print(f"\nDIA {dia}: {anotacao}")

    pausar()


# ------------------------- CRIAÇÃO E CONTINUAÇÃO -------------------------

def nova_partida(cursor, conexao):
    linha()
    print("             ATÉ VOCÊ SE LEMBRAR")
    print("             Uma história de escolhas")
    linha()

    nome = input("Escolha o nome do protagonista: ").strip()
    if not nome:
        nome = "Alex"

    cursor.execute("""
        INSERT INTO partidas (nome_jogador, criada_em)
        VALUES (?, ?)
    """, (nome, datetime.now().isoformat(timespec="seconds")))

    partida_id = cursor.lastrowid
    conexao.commit()

    print(f"\nBem-vindo(a), {nome}. Sua história está prestes a começar.")
    return partida_id


def escolher_partida(cursor):
    cursor.execute("""
        SELECT id, nome_jogador, dia_atual, confianca
        FROM partidas
        WHERE status = 'Em andamento'
        ORDER BY id DESC
    """)
    partidas = cursor.fetchall()

    if not partidas:
        print("\nNão existem partidas salvas para continuar.")
        return None

    linha()
    print("              PARTIDAS SALVAS")
    linha()

    for numero, partida in enumerate(partidas, start=1):
        id_partida, nome, dia, confianca = partida
        print(f"{numero}. {nome} | Dia {dia}/5 | Confiança: {confianca}/100")

    print("0. Voltar")

    while True:
        resposta = input("\nEscolha uma partida: ").strip()
        if resposta == "0":
            return None
        if resposta.isdigit() and 1 <= int(resposta) <= len(partidas):
            return partidas[int(resposta) - 1][0]
        print("Escolha inválida.")


# ------------------------- CAPÍTULO 1 -------------------------

def capitulo_um(cursor, conexao, partida_id):
    linha()
    print("DIA 1 — A CASINHA DE WAFFLES")
    linha()

    print("""
A chuva cai devagar sobre Santa Aurora.
Enquanto espera o tempo melhorar, você entra em uma cafeteria
pequena e aconchegante, conhecida pelos waffles do café da manhã.

Perto da janela, Helena está sentada sozinha.
Em vez de comer seus waffles, ela corta alguns pedaços
e começa a montar uma pequena casinha no prato.

Ela ajeita as paredes, tenta montar o telhado e percebe
que a porta não para no lugar.

Você observa por alguns segundos, até que ela nota seu olhar.

HELENA: "O que foi? Nunca viu alguém construir uma casa com waffles?"
""")

    escolha = escolher("Como você reage?", [
        "Pergunta se ela quer ajuda para montar a porta.",
        "Pergunta quem mora naquela casinha.",
        "Diz que a construção ficou muito bonita."
    ])

    if escolha == 1:
        fala = ("Você oferece um palito de dente para ajudar a prender a porta. "
                "Helena aceita e consegue encaixá-la.")
        atualizar_status(cursor, conexao, partida_id, 12, 10)
        adicionar_item(cursor, conexao, partida_id, "Casinha de waffles",
                       "A primeira lembrança do encontro: uma pequena casa feita de waffles. "
                       "Helena conseguiu montar a porta com a ajuda de um palito.")
    elif escolha == 2:
        fala = ("Helena sorri e diz que imaginou uma família pequenininha "
                "morando ali. Ela chama os moradores de Waffleanos.")
        atualizar_status(cursor, conexao, partida_id, 10, 12)
        adicionar_item(cursor, conexao, partida_id, "Casinha de waffles",
                       "Uma casa feita de waffles que, segundo Helena, é habitada pelos Waffleanos.")
    else:
        fala = ("Helena agradece e explica que gosta de transformar o café da manhã "
                "em pequenas construções.")
        atualizar_status(cursor, conexao, partida_id, 8, 9)
        adicionar_item(cursor, conexao, partida_id, "Casinha de waffles",
                       "Uma pequena construção de waffles feita por Helena na cafeteria.")

    print("\n" + fala)
    registrar_escolha(cursor, conexao, partida_id, 1,
                      "A casinha de waffles", fala)
    registrar_diario(cursor, conexao, partida_id, 1,
                     "Na cafeteria, Helena estava construindo uma casinha com waffles. "
                     "Esse detalhe curioso marcou o primeiro encontro.")

    print("""
HELENA: "Eu gosto de inventar coisas com o café da manhã.
Cada dia posso construir uma casa diferente."

Ela olha para você e dá uma risada.

HELENA: "Acho que essa precisa de um nome. O que você acha?"
""")

    segunda = escolher("Que nome você sugere?", [
        "Casa do Primeiro Encontro.",
        "Vila dos Waffleanos.",
        "Casa da Chuva."
    ])

    nomes = {
        1: "Casa do Primeiro Encontro",
        2: "Vila dos Waffleanos",
        3: "Casa da Chuva"
    }
    nome_casa = nomes[segunda]

    if segunda == 1:
        atualizar_status(cursor, conexao, partida_id, 12, 12)
        fala2 = "Helena gosta do nome e diz que vai tentar lembrar dele."
    elif segunda == 2:
        atualizar_status(cursor, conexao, partida_id, 10, 14)
        fala2 = "Helena acha o nome engraçado e começa a inventar histórias sobre os moradores."
    else:
        atualizar_status(cursor, conexao, partida_id, 8, 10)
        fala2 = "Helena olha pela janela e diz que a chuva combina com aquela casinha."

    print("\n" + fala2)
    registrar_escolha(cursor, conexao, partida_id, 1,
                      "Nome da casinha", nome_casa)
    registrar_diario(cursor, conexao, partida_id, 1,
                     f"Helena e o protagonista deram à construção o nome: {nome_casa}.")

    print("""
Antes de ir embora, você se despede.
Helena volta a organizar os pedaços de waffle no prato,
como se já estivesse planejando sua próxima construção.

Você sai da cafeteria pensando que talvez aquele encontro
mereça uma segunda visita.
""")

    cursor.execute("UPDATE partidas SET dia_atual = 2 WHERE id = ?", (partida_id,))
    conexao.commit()
    pausar()

# ------------------------- CAPÍTULO 2 -------------------------

def capitulo_dois(cursor, conexao, partida_id):
    linha()
    print("DIA 2 — UM ROSTO DESCONHECIDO")
    linha()

    print("""
Você volta à cafeteria no dia seguinte.
Helena está no mesmo lugar, com o mesmo caderno.

JOGADOR: "Oi, Helena."
HELENA: "Desculpa... a gente se conhece?"
""")

    escolha = escolher("Como você reage?", [
        "Explica com calma que vocês conversaram ontem.",
        "Mostra o desenho que ela fez.",
        "Diz que não tem problema e começa uma nova conversa."
    ])

    if escolha == 1:
        fala = "Helena escuta sua explicação e tenta entender."
        atualizar_status(cursor, conexao, partida_id, 10, 5)
    elif escolha == 2:
        fala = "Ela reconhece o próprio desenho e fica curiosa."
        atualizar_status(cursor, conexao, partida_id, 14, 10, 1)
        adicionar_item(cursor, conexao, partida_id, "Fotografia da cafeteria",
                       "Uma fotografia que Helena guardava entre as páginas do caderno.")
    else:
        fala = "Helena agradece por você não pressioná-la."
        atualizar_status(cursor, conexao, partida_id, 8, 12)

    print("\n" + fala)
    registrar_escolha(cursor, conexao, partida_id, 2,
                      "Reação ao esquecimento", fala)

    print("""
Você percebe que há waffles na mesa novamente.
Helena está tentando montar outra casinha, mas parece não lembrar
que vocês conversaram sobre isso no dia anterior.

HELENA: "Acho que gosto de fazer essas casinhas. Não sei explicar, só gosto."
""")

    cursor.execute("""
        SELECT nome FROM itens
        WHERE partida_id = ? AND nome = 'Casinha de waffles'
    """, (partida_id,))
    if cursor.fetchone():
        print("Você reconhece a pequena construção e lembra do primeiro encontro.")
        atualizar_status(cursor, conexao, partida_id, 3, 4)

    print("""
HELENA: "Às vezes, as pessoas me contam coisas que eu não lembro.
É estranho, mas estou tentando lidar com isso."
""")

    escolha2 = escolher("O que você diz?", [
        "Você não precisa se lembrar de tudo agora.",
        "Posso te contar novamente sobre ontem, se quiser.",
        "Talvez seja melhor deixar esse assunto para outro dia."
    ])

    if escolha2 == 1:
        atualizar_status(cursor, conexao, partida_id, 12, 8)
        fala2 = "Helena parece aliviada com sua resposta."
    elif escolha2 == 2:
        atualizar_status(cursor, conexao, partida_id, 9, 12)
        fala2 = "Ela pede que você conte como foi o encontro."
    else:
        atualizar_status(cursor, conexao, partida_id, 3, 2)
        fala2 = "Ela muda de assunto e vocês conversam sobre a cidade."

    print("\n" + fala2)
    registrar_escolha(cursor, conexao, partida_id, 2,
                      "Resposta sobre as memórias", fala2)
    registrar_diario(cursor, conexao, partida_id, 2,
                     "Helena não se lembrava do encontro anterior, mas aceitou conversar novamente.")

    cursor.execute("UPDATE partidas SET dia_atual = 3 WHERE id = ?", (partida_id,))
    conexao.commit()
    mostrar_status(cursor, partida_id)
    pausar()


# ------------------------- CAPÍTULO 3 -------------------------

def capitulo_tres(cursor, conexao, partida_id):
    linha()
    print("DIA 3 — O CADERNO")
    linha()

    print("""
Helena chega à cafeteria carregando uma caixa com fotografias antigas.
Ela parece preocupada.

HELENA: "Encontrei isso em casa. Tem coisas aqui que parecem importantes,
mas não consigo lembrar de onde vieram."
""")

    escolha = escolher("Como você decide ajudar?", [
        "Olha as fotografias com ela, uma por uma.",
        "Pergunta se existe algum lugar que ela gostaria de visitar.",
        "Sugere organizar as fotos em ordem de data."
    ])

    if escolha == 1:
        fala = "Entre as fotos, vocês encontram uma imagem do farol."
        atualizar_status(cursor, conexao, partida_id, 12, 10, 1)
        adicionar_item(cursor, conexao, partida_id, "Fotografia do farol",
                       "Uma foto antiga de Helena perto do farol, com uma anotação no verso.")
    elif escolha == 2:
        fala = "Helena menciona que sente vontade de conhecer novamente o farol."
        atualizar_status(cursor, conexao, partida_id, 10, 14)
    else:
        fala = "Vocês organizam as fotos e percebem que várias são do mesmo lugar."
        atualizar_status(cursor, conexao, partida_id, 8, 8, 1)
        adicionar_item(cursor, conexao, partida_id, "Coleção de fotografias",
                       "Fotografias antigas organizadas por data.")

    print("\n" + fala)
    registrar_escolha(cursor, conexao, partida_id, 3,
                      "Investigação das fotografias", fala)

    print("""
HELENA: "Talvez o farol ajude a entender algumas coisas.
Você iria comigo?"
""")

    resposta = escolher("O que você responde?", [
        "Claro. Podemos ir no seu tempo.",
        "Sim, acho que podemos encontrar alguma resposta.",
        "Acho melhor você decidir quando estiver pronta."
    ])

    if resposta == 1:
        atualizar_status(cursor, conexao, partida_id, 12, 12)
        fala2 = "Helena sorri e combina de encontrar você no dia seguinte."
    elif resposta == 2:
        atualizar_status(cursor, conexao, partida_id, 8, 10)
        fala2 = "Ela concorda, curiosa para descobrir o que existe no farol."
    else:
        atualizar_status(cursor, conexao, partida_id, 15, 5)
        fala2 = "Helena agradece por você respeitar o tempo dela."

    print("\n" + fala2)
    registrar_escolha(cursor, conexao, partida_id, 3,
                      "Convite para o farol", fala2)
    registrar_diario(cursor, conexao, partida_id, 3,
                     "As fotografias indicaram uma ligação entre Helena e o antigo farol.")

    cursor.execute("UPDATE partidas SET dia_atual = 4 WHERE id = ?", (partida_id,))
    conexao.commit()
    mostrar_inventario(cursor, partida_id)


# ------------------------- CAPÍTULO 4 -------------------------

def capitulo_quatro(cursor, conexao, partida_id):
    linha()
    print("DIA 4 — O ANTIGO FAROL")
    linha()

    print("""
O vento está forte quando vocês chegam ao farol.
Helena observa o lugar em silêncio.

HELENA: "Tenho a sensação de que já estive aqui muitas vezes."
""")

    escolha = escolher("O que vocês fazem primeiro?", [
        "Procuram alguma inscrição nas paredes.",
        "Observam as fotografias perto da entrada.",
        "Sentam e conversam sobre o que aquele lugar significa."
    ])

    if escolha == 1:
        fala = "Você encontra uma pequena inscrição com uma data."
        atualizar_status(cursor, conexao, partida_id, 8, 8, 1)
        adicionar_item(cursor, conexao, partida_id, "Anotação do farol",
                       "Um papel antigo com uma data e a frase: 'não esqueça de olhar o mar'.")
    elif escolha == 2:
        fala = "Uma fotografia mostra Helena ainda criança no mesmo lugar."
        atualizar_status(cursor, conexao, partida_id, 10, 12, 1)
        adicionar_item(cursor, conexao, partida_id, "Foto antiga",
                       "Helena aparece criança ao lado de uma pessoa que parece ser da família.")
    else:
        fala = "Helena conta que vinha ao farol para desenhar com sua família."
        atualizar_status(cursor, conexao, partida_id, 14, 10)

    print("\n" + fala)
    registrar_escolha(cursor, conexao, partida_id, 4,
                      "Descoberta no farol", fala)

    dados = obter_partida(cursor, partida_id)
    confianca = dados[2]
    proximidade = dados[3]

    if confianca >= 60:
        print("""
HELENA: "Eu não sei explicar, mas conversar com você me deixa tranquila.
Mesmo quando não lembro de tudo, gosto de poder começar de novo."
""")
        atualizar_status(cursor, conexao, partida_id, 5, 10)
    else:
        print("""
HELENA: "É muita coisa para entender. Acho que preciso pensar um pouco."
""")

    registrar_diario(cursor, conexao, partida_id, 4,
                     "A visita ao farol revelou novas pistas sobre o passado de Helena.")

    cursor.execute("UPDATE partidas SET dia_atual = 5 WHERE id = ?", (partida_id,))
    conexao.commit()
    mostrar_status(cursor, partida_id)
    pausar()


# ------------------------- CAPÍTULO 5 E FINAIS -------------------------

def capitulo_cinco(cursor, conexao, partida_id):
    linha()
    print("DIA 5 — UMA NOVA LEMBRANÇA")
    linha()

    print("""
É o último dia desta parte da história.
Você encontra Helena na praia, observando o nascer do sol.

HELENA: "Eu pensei bastante nos últimos dias.
Não sei o que vou lembrar amanhã, mas sei como me sinto agora."
""")

    escolha = escolher("O que você diz a ela?", [
        "O importante é que você possa escolher o que quer viver agora.",
        "Eu gostaria de continuar conhecendo você, sem pressa.",
        "Não quero que você se sinta obrigada a lembrar de mim."
    ])

    if escolha == 1:
        atualizar_status(cursor, conexao, partida_id, 15, 12)
        fala = "Helena segura o caderno e diz que quer escrever uma nova página."
    elif escolha == 2:
        atualizar_status(cursor, conexao, partida_id, 10, 18)
        fala = "Helena sorri e diz que também gostaria de continuar."
    else:
        atualizar_status(cursor, conexao, partida_id, 18, 8)
        fala = "Helena agradece por você respeitar seus sentimentos."

    print("\n" + fala)
    registrar_escolha(cursor, conexao, partida_id, 5,
                      "Conversa final", fala)
    registrar_diario(cursor, conexao, partida_id, 5,
                     "O protagonista conversou com Helena sobre o futuro dos dois.")

    dados = obter_partida(cursor, partida_id)
    confianca = dados[2]
    proximidade = dados[3]
    memorias = dados[4]

    linha()
    print("                   DESFECHO")
    linha()

    if confianca >= 75 and proximidade >= 65 and memorias >= 2:
        final = "Um novo começo"
        print("""
FINAL: UM NOVO COMEÇO

Helena talvez não consiga guardar todos os dias que vocês viveram,
mas decide continuar conhecendo você.

Ela abre o caderno e escreve:
"Algumas histórias merecem ser vividas mais de uma vez."
""")
    elif confianca >= 50 and proximidade >= 40:
        final = "Uma história em aberto"
        print("""
FINAL: UMA HISTÓRIA EM ABERTO

Helena ainda tem dúvidas sobre o que sente e sobre o que consegue lembrar.
Mesmo assim, guarda as fotografias e aceita encontrar você novamente.

Talvez essa história ainda tenha muitas páginas.
""")
    else:
        final = "Caminhos diferentes"
        print("""
FINAL: CAMINHOS DIFERENTES

Helena decide que precisa de um tempo para si mesma.
Você entende que respeitar o espaço dela também faz parte dessa história.

Nem toda história termina como imaginamos, mas todas deixam lembranças.
""")

    cursor.execute("""
        UPDATE partidas
        SET final = ?, status = 'Concluída'
        WHERE id = ?
    """, (final, partida_id))
    conexao.commit()

    print(f"\nFinal alcançado: {final}")
    mostrar_status(cursor, partida_id)
    pausar()


# ------------------------- MENU PRINCIPAL DO JOGO -------------------------

def executar_historia(cursor, conexao, partida_id):
    while True:
        dados = obter_partida(cursor, partida_id)
        dia = dados[1]
        status = dados[5]

        if status == "Concluída":
            print("\nEsta partida já foi concluída.")
            return

        if dia == 1:
            capitulo_um(cursor, conexao, partida_id)
        elif dia == 2:
            capitulo_dois(cursor, conexao, partida_id)
        elif dia == 3:
            capitulo_tres(cursor, conexao, partida_id)
        elif dia == 4:
            capitulo_quatro(cursor, conexao, partida_id)
        elif dia == 5:
            capitulo_cinco(cursor, conexao, partida_id)
            return
        else:
            print("Não foi possível identificar o capítulo.")
            return


def menu_jogo(cursor, conexao, partida_id):
    while True:
        linha()
        print("                 MENU DA PARTIDA")
        linha()
        print("1. Continuar história")
        print("2. Ver status")
        print("3. Ver inventário")
        print("4. Ler diário")
        print("5. Voltar ao menu inicial")

        opcao = input("\nEscolha: ").strip()

        if opcao == "1":
            executar_historia(cursor, conexao, partida_id)
        elif opcao == "2":
            mostrar_status(cursor, partida_id)
            pausar()
        elif opcao == "3":
            mostrar_inventario(cursor, partida_id)
        elif opcao == "4":
            mostrar_diario(cursor, partida_id)
        elif opcao == "5":
            return
        else:
            print("Opção inválida.")


def mostrar_historico(cursor):
    cursor.execute("""
        SELECT nome_jogador, confianca, proximidade, memorias, final, criada_em
        FROM partidas
        WHERE status = 'Concluída'
        ORDER BY id DESC
    """)
    resultados = cursor.fetchall()

    linha()
    print("             HISTÓRICO DE PARTIDAS")
    linha()

    if not resultados:
        print("Ainda não existem partidas concluídas.")
    else:
        for nome, confianca, proximidade, memorias, final, data in resultados:
            print(f"\nJogador: {nome}")
            print(f"Final: {final}")
            print(f"Confiança: {confianca} | Proximidade: {proximidade}")
            print(f"Memórias: {memorias} | Data: {data}")

    pausar()


def menu_principal():
    conexao = conectar()
    cursor = conexao.cursor()

    while True:
        linha()
        print("              ATÉ VOCÊ SE LEMBRAR")
        print("             Uma história de escolhas")
        linha()
        print("1. Nova partida")
        print("2. Continuar partida salva")
        print("3. Ver histórico de finais")
        print("4. Sair")

        opcao = input("\nEscolha uma opção: ").strip()

        if opcao == "1":
            partida_id = nova_partida(cursor, conexao)
            menu_jogo(cursor, conexao, partida_id)

        elif opcao == "2":
            partida_id = escolher_partida(cursor)
            if partida_id is not None:
                menu_jogo(cursor, conexao, partida_id)

        elif opcao == "3":
            mostrar_historico(cursor)

        elif opcao == "4":
            print("\nObrigado por jogar Até Você Se Lembrar!")
            break

        else:
            print("Opção inválida. Tente novamente.")

    conexao.close()


if __name__ == "__main__":
    menu_principal()
